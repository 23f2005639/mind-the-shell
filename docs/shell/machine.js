// The practice machine inside the browser. just-bash (bash.js) understands the lines; this file adds what a student expects around it:
// the same files as the real machine, rights, running programs, a word of help after a typical mistake, and a memory between visits.
// Nothing here can leave the page. worker.js runs it, src/shell/test.mjs tests it (against the real machine, too).
import { Bash, InMemoryFs, defineCommand, getCommandNames } from "./bash.js";

const HOME = "/home/student", MINE = /^\/(home\/student|tmp)(\/|$)/;
const PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games";
const ROOM = 4e6;  // bytes the student may fill on top of the machine's own files
const LINES = 4000;  // the longest answer that is drawn
// not in this small machine. On the real one some of them are
const REAL = "python3 python curl wget exiftool cowsay sl figlet unzip gzip tar", NOWHERE = "sudo su apt apt-get vim vi emacs git gcc node npm docker systemctl top htop ssh scp ping passwd useradd mount";
const DROP = ["rg", "jq", "yq", "xan", "sqlite3", "html-to-markdown", "js-exec", "python3", "python", "curl", "tar", "gzip", "help"];

// spellings that just-bash doesn't know
const LONGER = [[/\bxargs -n(\d+)/g, "xargs -n $1"], [/\$\(\((\d+)#([0-9a-zA-Z]+)\)\)/g, (_, base, n) => parseInt(n, base)]];
// sort in the order of Linux: capitals first. just-bash sorts the way the browser's language does (we are alone in a worker here)
String.prototype.localeCompare = function (other) { return this < other ? -1 : this > other ? 1 : 0; };

const say = (stdout = "", stderr = "", exitCode = stderr ? 1 : 0) => ({ stdout, stderr, exitCode });
const latin = u8 => { let s = ""; for (let i = 0; i < u8.length; i += 8192) s += String.fromCharCode(...u8.subarray(i, i + 8192)); return s; };
const bytes = s => Uint8Array.from(s, c => c.charCodeAt(0));
const utf8 = s => { try { return new TextDecoder().decode(bytes(s)); } catch { return s; } };
const hex = (n, w = 2) => n.toString(16).padStart(w, "0");

/** The disk, with rights: r, w and x mean something, and only the home folder and /tmp are the student's. */
class Disk extends InMemoryFs {
  constructor(files) { super(files, { maxTotalBytes: 3e6 + ROOM }); this.root = true; }  // root: while we set things up ourselves, everything is allowed
  asRoot(work) { const was = this.root; this.root = true; return Promise.resolve(work()).finally(() => { this.root = was; }); }
  real(p) { let q = p; for (let i = 0; i < 20; i++) { const e = this.data.get(q); if (e?.type !== "symlink") return q; q = this.resolvePath(q.replace(/\/[^/]*$/, "") || "/", e.target); } return q; }
  need(path, bit, word) {
    if (this.root) return;
    const p = this.real(this.resolvePath("/", path)), up = p.split("/").slice(1, -1).map((_, i, a) => "/" + a.slice(0, i + 1).join("/"));
    const lacks = (q, b) => { const e = this.data.get(q); return e && !((MINE.test(q) ? e.mode >> 6 : e.mode) & b); };
    if (up.some(q => lacks(q, 1)) || lacks(p, bit)) { this.refused.add(this.resolvePath("/", path)); throw new Error(`EACCES: permission denied, ${word} '${path}'`); }
  }
  refused = new Set();  // just-bash calls some of these "No such file": Machine.words() puts it right
  kindOf(p) { return this.data.get(this.resolvePath("/", p))?.type; }
  may(p, bit) { const was = this.root; this.root = false; try { this.need(p, bit, ""); return true; } catch { return false; } finally { this.root = was; } }
  above(path, word) { this.need(this.resolvePath("/", path).replace(/\/[^/]*$/, "") || "/", 3 & 2, word); }  // making and deleting is writing into the folder
  async readFile(p, o) { this.need(p, 4, "open"); return super.readFile(p, o); }
  async readFileBytes(p) { this.need(p, 4, "open"); return super.readFileBytes(p); }
  async readFileBuffer(p) { this.need(p, 4, "open"); return super.readFileBuffer(p); }
  async readdir(p) { this.need(p, 4, "scandir"); return super.readdir(p); }
  async readdirWithFileTypes(p) { this.need(p, 4, "scandir"); return super.readdirWithFileTypes(p); }
  write(p) {
    const at = this.real(this.resolvePath("/", p)), e = this.data.get(at);
    if (e?.type === "directory") throw new Error(`EISDIR: illegal operation on a directory, open '${p}'`);
    if (e) return this.need(p, 2, "open");
    if (!this.root && !this.data.has(this.real(at.replace(/\/[^/]*$/, "") || "/"))) throw new Error(`ENOENT: no such file or directory, open '${p}'`);  // InMemoryFs would make it
    this.above(p, "open");
  }
  async writeFile(p, c, o) { this.write(p); return super.writeFile(p, c, o); }
  async appendFile(p, c, o) { this.write(p); return super.appendFile(p, c, o); }
  async createExclusive(p, o) { this.above(p, "open"); return super.createExclusive(p, o); }
  async mkdir(p, o) { if (!(o?.recursive && this.data.has(this.resolvePath("/", p)))) this.above(p, "mkdir"); return super.mkdir(p, o); }
  async rm(p, o) {
    if (o?.recursive && !this.root && !this.may(this.resolvePath("/", p).replace(/\/[^/]*$/, "") || "/", 2) && this.kindOf(p) === "directory") for (const k of await this.readdir(p)) await this.rm(p + "/" + k, o);  // rm -r ~ empties the folder, even if the folder itself has to stay
    this.above(p, "rm"); return super.rm(p, o); }
  async mv(a, b) { this.above(a, "rename"); this.above(b, "rename"); return super.mv(a, b); }
  async cp(a, b, o) { this.need(a, 4, "open"); this.write(b); return super.cp(a, b, o); }
  async symlink(to, p) { this.above(p, "symlink"); return super.symlink(to, p); }
  async link(a, b) { this.above(b, "link"); return super.link(a, b); }
  async chmod(p, m) { if (!this.root && !MINE.test(this.real(this.resolvePath("/", p)))) throw new Error(`EPERM: operation not permitted, chmod '${p}'`); return super.chmod(p, m); }
}

const pack = c => typeof c === "string" ? c : c.length && c.every(b => !b) ? c.length : [btoa(latin(c))];
const unpack = c => typeof c === "number" ? new Uint8Array(c) : Array.isArray(c) ? bytes(atob(c[0])) : c;

export class Machine {
  /** home: home.json. saved: what save() gave last time, or nothing */
  static async start(home, saved) {
    const m = new Machine();
    m.home = home; m.history = saved?.history || [];
    await m.build();
    if (saved?.files) await m.restore(saved.files);
    m.cwd = saved?.cwd && m.disk.data.get(saved.cwd)?.type === "directory" ? saved.cwd : HOME;
    await m.login();
    return m;
  }

  async build() {
    const files = { "/etc/hostname": "practice\n", "/etc/passwd": "root:x:0:0:root:/root:/bin/bash\nstudent:x:3000:3000::/home/student:/bin/bash\n" }, links = [];
    for (const [p, [mode, time, c]] of Object.entries(this.home)) {
      if (c?.to) links.push([p, c.to]); else if (c !== null) files[p] = { content: unpack(c), mode, mtime: new Date(time * 1000) };
    }
    const d = this.disk = new Disk(files);
    for (const dir of ["/tmp", "/root", "/var", "/dev", "/usr/games", "/usr/local/bin"]) await d.mkdir(dir, { recursive: true });
    await d.chmod("/root", 0o700); await d.chmod("/tmp", 0o777);
    for (const [p, to] of links) await d.symlink(to, p);
    for (const [p, [mode, time, c]] of Object.entries(this.home)) if (c === null) { await d.mkdir(p, { recursive: true }); const e = d.data.get(p); e.mode = mode; e.mtime = new Date(time * 1000); }
    for (const [name, c] of [["null", ""], ["zero", new Uint8Array(65536)], ["urandom", crypto.getRandomValues(new Uint8Array(65536))]]) { await d.writeFile("/dev/" + name, c); await d.chmod("/dev/" + name, 0o666); }
    await d.mkdir("/usr/share", { recursive: true }); await d.writeFile("/usr/share/help.txt", HELP);
    this.base = new Map([...d.data].filter(([p]) => p.startsWith(HOME)).map(([p, e]) => [p, { ...e }]));
    this.startPrograms();
    this.next = 40 + Math.floor(Math.random() * 60);
    d.root = false;
  }
  startPrograms() {
    this.programs = [
      { pid: 22, name: "session-radio", args: "session-radio /opt/session/radio.sh", hears: n => this.radio(n) },
      { pid: 27, name: "session-stubborn", args: "session-stubborn infinity", hears: n => n === 9 || n > 2 && n < 15 },
      { pid: 31, name: "session-courier", args: "session-courier infinity", env: "HOME=/home/student\0GOING_TO=the-hill-station\0CARRIES=two-kilos-of-cheese\0DRIVER=Pavel\0" },
      { pid: 35, name: "session-keeper", args: "session-keeper infinity", held: "A deleted file, still open. Whoever holds a file can read it, deleted or not.\n" }];
  }

  /** A fresh shell on the same files: variables, functions and a broken PATH are gone. */
  login() {
    this.pid = this.next++;
    const names = getCommandNames().filter(n => !DROP.includes(n)), mine = this.commands();
    this.bash = new Bash({
      fs: this.disk, cwd: this.cwd, commands: names, customCommands: mine,
      env: { HOME, USER: "student", LOGNAME: "student", HOSTNAME: "practice", SHELL: "/bin/bash", TERM: "xterm-256color", LANG: "C.UTF-8", PATH, PWD: this.cwd },
      processInfo: { pid: this.pid, ppid: 1, uid: 3000, gid: 3000 },
      sleep: ms => new Promise(done => setTimeout(done, Math.min(ms, 6e5))),
      executionLimits: { maxCommandCount: 20000, maxLoopIterations: 20000, maxCallDepth: 60, maxOutputSize: 8e6, maxStringLength: 8e6, maxExecutionTimeMs: 20000, maxBraceExpansionResults: 5000 },
    });
    this.bash.state.shoptOptions.expand_aliases = true;
    for (const n of [...names, ...mine.map(c => c.name)]) for (const dir of ["/usr/bin/", "/bin/"]) if (!this.disk.data.has(dir + n)) this.disk.asRoot(() => this.disk.writeFileSync(dir + n, "", undefined, { mode: 0o755 }));
    return this.showPrograms();
  }

  async manual(name) { const { last } = this.bash, r = await this.bash.exec(`command ${name} --help < /dev/null`); this.bash.last = last; return r.stdout.trim(); }

  /** Programs show up in /proc, as on the real machine. */
  showPrograms() {
    const d = this.disk;
    return d.asRoot(async () => {
      await d.rm("/proc", { recursive: true, force: true });
      await d.mkdir("/proc", { recursive: true });
      for (const p of [...this.programs, { pid: this.pid, name: "bash", args: "-bash" }]) {
        await d.mkdir(`/proc/${p.pid}/fd`, { recursive: true });
        await d.writeFile(`/proc/${p.pid}/cmdline`, p.args.replaceAll(" ", "\0") + "\0");
        await d.writeFile(`/proc/${p.pid}/comm`, p.name + "\n");
        await d.writeFile(`/proc/${p.pid}/environ`, p.env || "");
        for (const n of [0, 1, 2]) await d.symlink(p.name === "bash" ? "/dev/pts/0" : "/dev/null", `/proc/${p.pid}/fd/${n}`);
        if (p.held) await d.writeFile(`/proc/${p.pid}/fd/5`, p.held);
      }
    });
  }

  async radio(n) {
    const d = HOME + "/session/13-programs/a/", put = (f, s) => this.disk.asRoot(() => this.disk.appendFile(d + f, s)).catch(() => {});
    if (n === 10) await put("heard.txt", "Signal 10 heard. The message: the old mill, at noon. Bring chai.\n");
    else if ([1, 2, 15].includes(n)) await put("radio.log", "That was not signal 10. The radio ignores it and keeps listening.\n");
    return n === 9;
  }

  /** One line from the keyboard. Gives {out, more, ask, ...}: more = the line isn't finished (a quote or a loop is open). */
  async run(line, { signal, cols } = {}) {
    this.ask = null;
    const ended = line.match(/(?<!<)<<-?\s*(['"]?)(\w+)\1/);  // cat <<EOF goes on until a line says EOF
    if (/[^\\](\\|\||&&)\s*$/.test(line) || ended && !line.split("\n").slice(1).some(l => l.trim() === ended[2])) return { more: true };
    const now = Date.now(); this.programs = this.programs.filter(p => !(p.ends < now));
    if (line.trim() && this.history.at(-1) !== line) { this.history.push(line); this.history.splice(0, this.history.length - 300); }
    // just-bash gives the answers first and the errors after them. Simple lines like "ls nope; echo $?" run piece by piece, so both stand in order
    const alone = line.trim(), behind = alone.match(/^(sleep\s+(\d+))\s*&$/);
    if (/^(exit|logout)(\s+\d+)?$/.test(alone)) this.ask = { what: "exit" };
    if (behind) this.programs.push({ pid: this.next++, name: "sleep", args: behind[1], job: 1 + Math.max(0, ...this.programs.map(p => p.job || 0)), ends: now + behind[2] * 1000 });
    const pieces = this.ask ? [":"] : behind ? [`echo "[${this.programs.at(-1).job}] ${this.programs.at(-1).pid}"`] : alone === "help" ? [`cat /usr/share/help.txt`] : /^[^'"`(){}\\#&|<>]*;[^'"`(){}\\#&|<>]*$/.test(line) && !/;;|\b(for|while|until|if|case|do|function|select)\b/.test(line) ? line.split(";").filter(p => p.trim()) : [line];
    if (!pieces.length) pieces.push(line);
    if (behind) await this.showPrograms();
    let r, stopped, seen = "", errors = "", all = "";
    for (const piece of pieces) {
      this.bash.last = null; this.disk.refused.clear();
      try { r = await this.bash.exec(LONGER.reduce((l, [from, to]) => l.replace(from, to), piece), { signal, rawScript: true }); }
      catch (e) { r = say("", `bash: ${e.message}\n`); }
      if (r.exitCode === 2 && /got EOF|unexpected EOF|here-document/.test(r.stderr)) { this.history.pop(); return { more: true }; }
      stopped = /executionLimits|limit exceeded|exceeded its|timed out|time limit|aborted|cancel/i.test(r.stderr) || signal?.aborted;
      const last = this.bash.last, was = this.cwd;
      if (last && !stopped) {  // the next line starts where this one ended
        const { groupStdin, signal: _, extraArgs, ...state } = last;
        this.bash.state = { ...state, callDepth: 0, sourceDepth: 0, commandCount: 0, loopDepth: 0, inCondition: false, localScopes: [], hashTable: new Map(), lastExitCode: r.exitCode, options: { ...state.options, errexit: false } };
        this.cwd = state.cwd;
        if (this.cwd !== was && !this.disk.may(this.cwd, 1)) {  // no x on the folder: nobody walks in
          r.stderr += `bash: cd: ${piece.match(/\bcd\s+(\S+)/)?.[1] || this.cwd}: Permission denied\n`; r.exitCode = 1;
          this.cwd = this.bash.state.cwd = was; this.bash.state.env.set("PWD", was); this.bash.state.lastExitCode = 1;
        }
      }
      const err = stopped ? "" : this.words(r.stderr);
      errors += err; all += r.stdout; seen += await this.paint(piece, utf8(r.stdout), cols) + err;
      if (stopped) break;
    }
    r.stdout = all;
    if (this.ask?.what === "exit") { this.ask = null; this.cwd = HOME; await this.login(); seen += "logout\n"; r.note = "This terminal lives in your browser, so there is nowhere to go. Here is a fresh shell. Your files are still there."; }
    const note = r.note || (signal?.aborted ? "Stopped." : stopped ? "Stopped: that never ends, or it is far too much for this small machine." : await this.advice(line, errors, r));
    if (stopped) seen = seen.split("\n").slice(0, 20).join("\n") + (seen ? "\n" : "");
    const drawn = this.trim(seen);
    return { out: drawn.text, stdout: r.stdout, code: r.exitCode, line, note: drawn.cut || note, ask: this.ask, cwd: this.cwd };
  }

  /** Error messages the way Ubuntu writes them. */
  words(err) {
    return err.replaceAll("<path>", [...this.disk.refused].at(-1) || "file").replace(/(syntax error: )?Parse error at \d+:\d+: /g, "").replace(/^bash: (\S+): command not available in .*$/gm, "bash: $1: command not found").replace(/: E(ACCES|PERM|NOENT|ISDIR|XIST|NOTDIR|NOTEMPTY|NOSPC): [^\n]*/g, (_, k) => ": " + { ACCES: "Permission denied", PERM: "Operation not permitted", NOENT: "No such file or directory", ISDIR: "Is a directory", XIST: "File exists", NOTDIR: "Not a directory", NOTEMPTY: "Directory not empty", NOSPC: "No space left on device" }[k])
      .replace(/^(\S+: (?:.* )?'?)([^':\n]+)('?: )No such file or directory$/gm, (all, a, name, b) => this.disk.refused.has(this.at(name)) ? `${a}${name}${b}Permission denied` : all)
      .replace(/^bash: (\S+): Permission denied$/gm, (all, p) => this.kind(p) === "directory" ? `bash: ${p}: Is a directory` : all).replace(/^sort: (?=\S+: No such)/gm, "sort: cannot read: ").replace(/^find: ([^':\n]+): No such/gm, "find: '$1': No such");
  }

  /** What is drawn: at most LINES lines, colours but no other commands to the screen, so that no file can upset the terminal. */
  trim(s) {
    s = s.replace(/\x1b(?!\[[\d;]*m)(\[[\d;?]*[ -/]*[@-~]|\][^\x07]*\x07?|.)?|[\x00-\x06\x0b\x0c\x0e-\x1a\x1c-\x1f\x7f\x80-\x9f]/g, "");
    const n = s.length > 4e5 ? 4e5 : s.length, all = s.slice(0, n).split("\n");
    if (n === s.length && all.length <= LINES + 1) return { text: s };
    return { text: all.slice(0, LINES).join("\n") + "\n", cut: `Only the first ${Math.min(LINES, all.length)} lines are shown. For long files there are head, tail and less.` };
  }

  /** ls in colour and in columns (cols letters wide). Only when nothing else reads the answer. */
  async paint(line, out, cols) {
    const m = line.match(/^\s*ls((?:\s+-\w+)*)(?:\s+([\w.~/-]+))?\s*$/);
    if (!m || out.length > 2e5) return out;
    const at = this.disk.resolvePath(this.cwd, (m[2] || ".").replace(/^~/, HOME)), long = /l/.test(m[1]);
    const row = out.trimEnd().split("\n"), wide = Math.max(...row.map(r => r.length)) + 2, high = Math.ceil(row.length / Math.max(1, Math.floor(cols / wide)));
    const inked = out.split("\n").map(row => {
      const name = long ? row.match(/^[-dl]\S+ .*?\d\d:?\d\d (.+?)(?: -> .*)?$/)?.[1] : row, e = name && this.disk.data.get(this.disk.resolvePath(at, name));
      const ink = e && (e.type === "directory" ? "1;34" : e.type === "symlink" ? "36" : e.mode & 0o111 ? "32" : 0);
      return ink ? row.slice(0, row.lastIndexOf(name)) + row.slice(row.lastIndexOf(name)).replace(name, `\x1b[${ink}m${name}\x1b[0m`) : row;
    });
    if (!cols || long || /[1R]/.test(m[1]) || high >= row.length || /[^\x20-\x7e]/.test(row.join(""))) return inked.join("\n");
    return Array.from({ length: high }, (_, y) => row.map((r, i) => i % high === y ? inked[i] + (i + high < row.length ? " ".repeat(wide - r.length) : "") : "").join("") + "\n").join("");
  }

  /** One sentence after a mistake that every beginner makes. */
  async advice(line, err, r) {
    const word = err.match(/bash: (?:line \d+: )?([^:\n]+): command not found/)?.[1], here = this.cwd.replace(HOME, "~");
    if (word !== undefined) {
      if (!this.bash.state.env.get("PATH")?.includes("/usr/bin")) return "PATH has lost /usr/bin, so nothing is found any more. Type exit for a fresh shell.";
      if (/^cd\W/.test(word)) return `One space is missing: cd ${word.slice(2)}`;
      if (REAL.split(" ").includes(word)) return `${word} is not in this small terminal. Your own practice machine has it: see "Get the machine".`;
      if (NOWHERE.split(" ").includes(word)) return `${word} exists on many Linux computers, but this small terminal does without it.`;
      if (word !== word.toLowerCase() && this.names().includes(word.toLowerCase())) return `Capitals count. Try: ${word.toLowerCase()}`;
      const near = this.names().map(n => [far(n, word), n]).sort((a, b) => a[0] - b[0])[0];
      if (near && near[0] <= (word.length > 4 ? 2 : 1) && word.length > 1) return `Did you mean ${near[1]}?`;
      if (this.disk.data.has(this.disk.resolvePath(this.cwd, word))) return `${word} is a file here. cat ${word} reads it, ./${word} runs it.`;
      return "";
    }
    if (!this.disk.data.has(this.cwd)) return "The folder you stand in is gone. cd takes you home, reset-files brings everything back.";
    if (/s a directory/.test(err)) return /^\s*(rm|cp)\b/.test(line) ? "That is a folder. -r means: with everything inside." : "That is a folder. ls shows what is inside, cd goes in.";
    if (/ermission denied/.test(err)) return /^\s*\.?\//.test(line) ? "You may not run it yet. ls -l shows the rights, chmod +x gives the right to run." : "ls -l shows who may do what.";
    if (/No such file or directory/.test(err)) return `You are in ${here}. ls shows what is here.`;
    if (/^\s*(cat|grep|sort|wc|head|tail|uniq|tr|sed|cut|base64|rev|nl|tac)\b[^|<>;&]*$/.test(line) && !r.stdout && !err && !line.includes("--") && await this.waits(line)) return "This one waits for text from the keyboard. Give it a file, or something in front of a |.";
    return "";
  }
  async waits(line) {  // a program that reads a file when it gets one, and got none
    const [cmd, ...rest] = line.trim().split(/\s+/), words = rest.filter(w => w[0] !== "-");
    return words.length <= { grep: 1, tr: 2, sed: 1 }[cmd] || words.length === 0;
  }
  names() { return [...new Set([...this.disk.data.keys()].filter(p => p.startsWith("/usr/bin/")).map(p => p.slice(9)).concat("cd", "exit", "type", "export", "alias"))]; }

  /** The Tab key: {line, list}. The line as far as it is clear, and what it could be. */
  complete(line) {
    const word = line.match(/(?:[^\s\\]|\\.)*$/)[0], first = !line.slice(0, line.length - word.length).replace(/^.*[|;&]\s*/, "").trim();
    const cut = word.lastIndexOf("/") + 1, dir = word.slice(0, cut), start = word.slice(cut).replace(/\\(.)/g, "$1");
    let from;
    if (first && !cut) from = this.names().filter(n => n.startsWith(start) && start);
    else {
      const at = this.disk.resolvePath(this.cwd, dir.replace(/\\(.)/g, "$1").replace(/^~/, HOME) || "."), under = at === "/" ? "/" : at + "/";
      from = [...this.disk.data.keys()].filter(p => p.startsWith(under + start) && p !== at && !p.slice(under.length).includes("/") && (start || p[under.length] !== "."))
        .map(p => p.slice(under.length) + (this.disk.data.get(this.disk.real(p))?.type === "directory" ? "/" : ""));
      if (/(^|[|;&]\s*)cd\s+$/.test(line.slice(0, line.length - word.length))) from = from.filter(n => n.endsWith("/"));
    }
    from.sort();
    if (!from.length) return { line, list: [] };
    let all = from[0];
    for (const n of from) while (!n.startsWith(all)) all = all.slice(0, -1);
    const typed = all.replace(/[\s'"()&;|<>$\\*?]/g, "\\$&");
    return { line: line.slice(0, line.length - word.length) + dir + typed + (from.length === 1 && !all.endsWith("/") ? " " : ""), list: from.length > 1 ? from.slice(0, 60) : [] };
  }

  /** What the student changed, small enough for the browser's memory. */
  save() {
    const files = {}, now = this.disk.data;
    for (const [p, e] of now) if (p.startsWith(HOME)) {
      const b = this.base.get(p);
      if (b && b.type === e.type && b.content === e.content && b.target === e.target && b.mode === e.mode && +b.mtime === +e.mtime) continue;
      files[p] = [e.mode, Math.floor(e.mtime / 1000), e.type === "directory" ? null : e.type === "symlink" ? { to: e.target } : b && b.content === e.content ? 0 : [pack(e.content)]];
    }
    const gone = [...this.base.keys()].filter(p => !now.has(p));
    return { files: { files, gone }, cwd: this.cwd, history: this.history };
  }
  restore({ files, gone }) {
    const d = this.disk;
    return d.asRoot(async () => {
      for (const p of gone) await d.rm(p, { recursive: true, force: true });
      for (const [p, [mode, time, c]] of Object.entries(files)) {
        if (c === null) { if (d.data.get(p)?.type !== "directory") await d.rm(p, { force: true }); await d.mkdir(p, { recursive: true }); }
        else if (c?.to !== undefined) { await d.rm(p, { recursive: true, force: true }); await d.symlink(c.to, p); }
        else if (c) { if (d.data.get(p) && d.data.get(p).type !== "file") await d.rm(p, { recursive: true }); await d.writeFile(p, unpack(c[0])); }
      }
      for (const [p, [mode, time]] of Object.entries(files)) { const e = d.data.get(p); if (e) { e.mode = mode; e.mtime = new Date(time * 1000); } }
    });
  }
  /** Everything as on the first day, or only one folder of it (an exercise starts clean). */
  async fresh(folder) {
    if (!folder) { await this.build(); this.cwd = HOME; return this.login(); }
    const d = this.disk, inside = p => p === folder || p.startsWith(folder + "/");
    await d.asRoot(async () => {
      for (const p of [...d.data.keys()].filter(p => inside(p)).reverse()) d.data.delete(p);
      for (const [p, e] of this.base) if (inside(p) || folder.startsWith(p + "/") && !d.data.has(p)) d.data.set(p, { ...e });
    });
    this.startPrograms();
  }
  /** An exercise begins: its folder is new, the shell is fresh, and you stand where it says. */
  async begin(e) {
    if (e.at) await this.fresh(HOME + "/" + e.at);
    const at = e.from ?? e.at;
    this.cwd = at[0] === "/" ? at : (HOME + "/" + at).replace(/\/$/, "");
    if (!this.disk.data.has(this.cwd)) this.cwd = HOME;
    await this.login();
    const typed = [...this.history];
    for (const l of e.first || []) await this.run(l);
    this.history = typed;
  }
  done(e, r) { try { return !!e.done(this, r); } catch { return false; } }

  // ---- for the exercises
  text(p) { const e = this.disk.data.get(this.at(p)); return e?.type === "file" ? typeof e.content === "string" ? e.content : utf8(latin(e.content)) : null; }
  kind(p) { return this.disk.data.get(this.at(p))?.type; }
  mode(p) { return (this.disk.data.get(this.at(p))?.mode ?? 0).toString(8); }
  target(p) { return this.disk.real(this.at(p)); }
  at(p) { return this.disk.resolvePath(this.cwd, p.replace(/^~/, HOME)); }

  // ---- the programs that just-bash doesn't have, or that must know this machine
  commands() {
    const m = this, d = this.disk, command = (name, run) => defineCommand(name, async (a, c) => { try { return await run(a, c); } catch (e) { return say("", `${name}: ${/ENOENT/.test(e.message) ? "No such file or directory" : /EACCES/.test(e.message) ? "Permission denied" : /EISDIR/.test(e.message) ? "Is a directory" : e.message}\n`); } });
    const read = async (a, c, name) => name === undefined || name === "-" ? String(c.stdin ?? "") : latin(await d.readFileBuffer(d.resolvePath(c.cwd, name)));
    const raw = s => ({ ...say(s), stdoutKind: "bytes" });
    const list = f => m.programs.concat({ pid: m.pid, name: "bash", args: "-bash" }).filter(f).sort((x, y) => x.pid - y.pid);
    const ask = (what, more) => { m.ask = { what, ...more }; return say(); };
    const send = async (p, n) => { if (p.name === "bash" && n === 9) ask("exit"); const dies = p.name === "bash" ? false : p.hears ? await p.hears(n) : ![0, 17, 18, 23, 28].includes(n); if (dies) m.programs = m.programs.filter(q => q !== p); await m.showPrograms(); };
    const SIGNALS = "HUP INT QUIT ILL TRAP ABRT BUS FPE KILL USR1 SEGV USR2 PIPE ALRM TERM STKFLT CHLD CONT STOP".split(" ");
    const signal = s => /^\d+$/.test(s) ? +s : SIGNALS.indexOf(s.toUpperCase().replace(/^SIG/, "")) + 1 || null;
    const match = (a, me) => {  // pgrep and pkill
      const flags = a.filter(x => /^-[a-z]+$/.test(x)).join(""), word = a.filter(x => x[0] !== "-" && x !== "student").pop();
      if (word === undefined) return null;
      const re = new RegExp(/x/.test(flags) ? `^(?:${word})$` : word), long = /[fa]/.test(flags);
      return { flags, all: list(p => re.test(long ? p.args : p.name) && (long || p.name !== "bash" || word === "bash")) };
    };
    const pager = async (a, c, title) => { const f = a.filter(x => !/^[-+]/.test(x))[0]; if (f === undefined && !c.stdinProvided && !String(c.stdin || "")) return say("", 'Missing filename ("less --help" for help)\n'); return ask("page", { title: f || title, text: m.trim(utf8(await read(a, c, f))).text }); };
    const edit = async (a, c) => { const f = a.filter(x => x[0] !== "-")[0]; if (!f) return say("", "", 0), ask("edit", { path: d.resolvePath(c.cwd, "new.txt"), text: "" }); const p = d.resolvePath(c.cwd, f); if (d.data.get(d.real(p))?.type === "directory") return say("", `nano: ${f} is a directory\n`); return ask("edit", { path: p, text: d.data.has(d.real(p)) ? utf8(await read(a, c, f)) : "" }); };
    const exact = { u: "UTC" };
    return [
      command("ls", async (a, c) => {
        const flags = a.filter(x => /^-[^-]/.test(x)).join("").replaceAll("-", ""), odd = [...flags].find(f => !"aAltrShRd1FsinpkXG".includes(f)), has = f => flags.includes(f);
        if (odd) return say("", `ls: invalid option -- '${odd}'\nTry 'ls --help' for more information.\n`, 2);
        let err = "", code = 0; const names = a.filter(x => x[0] !== "-"), files = [], folders = [], out = [];
        const at = n => d.resolvePath(c.cwd, n), look = p => d.data.get(p), size = e => e.type === "symlink" ? e.target.length : e.type === "directory" ? 4096 : typeof e.content === "string" ? new TextEncoder().encode(e.content).length : e.content.length;
        const short = n => { if (!has("h") || n < 1024) return String(n); let u = 0; while (n >= 1024) { n /= 1024; u++; } return (n < 10 ? (Math.ceil(n * 10) / 10).toFixed(1) : Math.ceil(n)) + " KMG"[u]; };
        for (const n of names.length ? names : ["."]) {
          const p = at(n), e = look(p) || look(d.real(p)), to = look(d.real(p));
          if (!e || n.endsWith("/") && to?.type !== "directory") { err += `ls: cannot access '${n}': No such file or directory\n`; code = 2; }
          else if (to?.type === "directory" && !has("d") && !(e.type === "symlink" && has("l") && !n.endsWith("/"))) folders.push([n, d.real(p)]); else files.push([n, e]);
        }
        const rows = list => {
          list.sort((x, y) => has("t") ? y[1].mtime - x[1].mtime || (x[0] < y[0] ? -1 : 1) : has("S") ? size(y[1]) - size(x[1]) || (x[0] < y[0] ? -1 : 1) : x[0] < y[0] ? -1 : 1);
          if (has("r")) list.reverse();
          const wide = Math.max(1, ...list.map(([, e]) => short(size(e)).length)), end = e => has("F") ? { directory: "/", symlink: "@" }[e.type] || (e.mode & 0o111 ? "*" : "") : "";
          return list.map(([n, e]) => {
            if (!has("l")) return n + end(e) + "\n";
            const old = Math.abs(Date.now() - e.mtime) > 15778476e3, t = e.type === "symlink" ? "lrwxrwxrwx" : { directory: "d", file: "-" }[e.type] + [...(e.mode & 0o777).toString(2).padStart(9, "0")].map((b, i) => +b ? "rwx"[i % 3] : "-").join("");
            const own = MINE.test(at(n)) || MINE.test(c.cwd) && n[0] !== "/" ? "student student" : "root root";
            return `${t} ${e.type === "directory" ? 2 : 1} ${own} ${short(size(e)).padStart(wide)} ${clock(e.mtime, "UTC", old ? "%b %e  %Y" : "%b %e %H:%M")} ${n}${e.type === "symlink" ? " -> " + e.target : end(e)}\n`;
          }).join("");
        };
        if (files.length) out.push(rows(files));
        const walk = async (n, p) => {
          let kids;
          try { kids = await d.readdir(p); } catch { err += `ls: cannot open directory '${n}': Permission denied\n`; code = 2; return; }
          const all = kids.filter(k => k[0] !== "." || has("a") || has("A")).map(k => [k, look(p === "/" ? "/" + k : p + "/" + k)]);
          const list = has("a") ? [[".", look(p)], ["..", look(p.replace(/\/[^/]*$/, "") || "/")], ...all] : all;
          out.push((folders.length + files.length + !!err > 1 || has("R") ? n + ":\n" : "") + (has("l") ? `total ${all.reduce((s, [, e]) => s + (e.type === "symlink" || !size(e) ? 0 : Math.ceil(size(e) / 4096) * 4), has("a") ? 8 : 0)}\n` : "") + rows(list));
          if (has("R")) for (const [k, e] of all) if (e.type === "directory") await walk(n.replace(/\/$/, "") + "/" + k, p + "/" + k);
        };
        for (const [n, p] of folders.sort((x, y) => x[0] < y[0] ? -1 : 1)) await walk(n, p);
        return say(out.join("\n"), err, code);
      }),
      command("cat", async (a, c) => {
        const flags = a.filter(x => /^-./.test(x) && x !== "--").map(x => ({ "--number": "n", "--show-all": "vET" })[x] || x.slice(1)).join("").replace(/A/g, "vET").replace(/e/g, "vE").replace(/t/g, "vT"), odd = [...flags].find(f => !"nbsvETu".includes(f)), has = f => flags.includes(f);
        if (odd) return say("", `cat: invalid option -- '${odd}'\nTry 'cat --help' for more information.\n`);
        let s = "", err = ""; const names = a.filter(x => x === "-" || x[0] !== "-");
        for (const n of names.length ? names : ["-"]) {
          const p = d.resolvePath(c.cwd, n), e = n === "-" || d.data.get(d.real(p));
          if (!e || n.endsWith("/") && e.type === "file") err += `cat: ${n}: ${e ? "Not a directory" : "No such file or directory"}\n`; else if (e.type === "directory") err += `cat: ${n}: Is a directory\n`;
          else try { s += await read(a, c, n); } catch { err += `cat: ${n}: Permission denied\n`; }
        }
        if (has("s")) s = s.replace(/\n{3,}/g, "\n\n");
        if (has("v")) s = s.replace(/[\x00-\x08\x0b-\x1f]/g, x => "^" + String.fromCharCode(x.charCodeAt(0) + 64)).replace(/\x7f/g, "^?").replace(/[\x80-\xff]/g, x => { const k = x.charCodeAt(0) - 128; return "M-" + (k < 32 ? "^" + String.fromCharCode(k + 64) : k === 127 ? "^?" : String.fromCharCode(k)); });
        if (has("T")) s = s.replace(/\t/g, "^I");
        if (has("E")) s = s.replace(/\n/g, "$\n");
        let k = 0;
        if (has("n") || has("b")) s = s.replace(/^.*(\n|$)/gm, l => !l || has("b") && l === "\n" ? l : `${String(++k).padStart(6)}\t${l}`);
        return { ...raw(s), stderr: err, exitCode: err ? 1 : 0 };
      }),
      command("tr", async (a, c) => {
        const flags = a.filter(x => /^-[a-zA-Z]+$/.test(x)).join(""), [from, to] = a.filter(x => !/^-[a-zA-Z]+$/.test(x)), has = f => flags.includes(f);
        if (from === undefined) return say("", "tr: missing operand\nTry 'tr --help' for more information.\n");
        if (to === undefined && !has("d") && !has("s")) return say("", `tr: missing operand after '${from}'\nTwo strings must be given when translating.\nTry 'tr --help' for more information.\n`);
        const CLASS = { lower: "a-z", upper: "A-Z", digit: "0-9", alpha: "A-Za-z", alnum: "0-9A-Za-z", space: " \t-\r", blank: " \t", punct: "!-/:-@[-`{-~", xdigit: "0-9A-Fa-f", cntrl: "\0-\x1f\x7f", print: " -~" };
        const set = x => latin(new TextEncoder().encode(x)).replace(/\[:(\w+):\]/g, (all, k) => CLASS[k] ?? all).replace(/\\([0-7]{1,3}|.)/g, (_, k) => /^[0-7]/.test(k) ? String.fromCharCode(parseInt(k, 8) & 255) : { n: "\n", t: "\t", r: "\r" }[k] ?? k).replace(/([^])-([^])/g, (_, x, y) => { let r = ""; for (let i = x.charCodeAt(0); i <= y.charCodeAt(0); i++) r += String.fromCharCode(i); return r; });
        let one = set(from), two = to === undefined ? "" : set(to), s = await read(a, c);
        if (/[cC]/.test(flags)) one = Array.from({ length: 256 }, (_, i) => String.fromCharCode(i)).filter(x => !one.includes(x)).join("");
        if (has("d")) s = s.replace(/[^]/g, x => one.includes(x) ? "" : x);
        else if (two) { const map = {}; [...one].forEach((x, i) => { map[x] ??= two[Math.min(i, two.length - 1)]; }); map.__proto__ = null; s = s.replace(/[^]/g, x => map[x] ?? x); }
        if (has("s")) { const again = two || one; s = s.replace(/([^])\1+/g, (all, x) => again.includes(x) ? x : all); }
        return raw(s);
      }),
      command("cut", async (a, c) => {
        let by, want, tab = "\t", only = false; const names = [];
        for (let i = 0; i < a.length; i++) {
          const k = a[i].match(/^-([bcfds])(.*)$/s);
          if (!k) names.push(a[i]); else if (k[1] === "s") only = true;
          else { const v = k[2] || a[++i] || ""; if (k[1] === "d") { tab = v; if (v.length !== 1) return say("", "cut: the delimiter must be a single character\nTry 'cut --help' for more information.\n"); } else { by = k[1]; want = v; } }
        }
        if (!by) return say("", "cut: you must specify a list of bytes, characters, or fields\nTry 'cut --help' for more information.\n");
        const spans = want.split(",").map(x => x.match(/^(\d*)(-?)(\d*)$/)).map(k => k && (k[1] || k[3]) ? [+(k[1] || 1), k[2] ? +(k[3] || 1e9) : +k[1]] : null);
        if (spans.some(x => !x || x[0] < 1)) return say("", by === "f" ? `cut: invalid field value '${want}'\nTry 'cut --help' for more information.\n` : `cut: invalid byte or character range\nTry 'cut --help' for more information.\n`);
        const keep = (_, i) => spans.some(([x, y]) => i + 1 >= x && i + 1 <= y);
        let s = "", err = "";
        for (const n of names.length ? names : ["-"]) try { s += await read(a, c, n); } catch (e) { err += `cut: ${n}: ${e.message}\n`; }
        const rows = s.split("\n"); if (rows.at(-1) === "") rows.pop();
        return { ...raw(rows.map(r => by !== "f" ? [...r].filter(keep).join("") : r.includes(tab) ? r.split(tab).filter(keep).join(tab) : only ? null : r).filter(r => r !== null).map(r => r + "\n").join("")), stderr: err, exitCode: err ? 1 : 0 };
      }),
      command("paste", async (a, c) => {
        let line = false, by = "\t"; const names = [];
        for (let i = 0; i < a.length; i++) { const k = a[i].match(/^-(s?)(d?)(.*)$/s); if (!k || a[i] === "-") names.push(a[i]); else { if (k[1]) line = true; if (k[2]) by = k[3] || a[++i] || ""; } }
        by = by.replace(/\\n/g, "\n").replace(/\\t/g, "\t") || "\0";
        const files = []; for (const n of names.length ? names : ["-"]) files.push((await read(a, c, n)).replace(/\n$/, "").split("\n"));
        const glue = parts => parts.map((p, i) => (i ? by[(i - 1) % by.length].replace("\0", "") : "") + p).join("") + "\n";
        return raw(line ? files.map(glue).join("") : Array.from({ length: Math.max(...files.map(f => f.length)) }, (_, i) => glue(files.map(f => f[i] ?? ""))).join(""));
      }),
      command("whoami", () => say("student\n")), command("groups", () => say("student\n")),
      command("id", a => say(a.includes("-u") ? "3000\n" : a.includes("-un") ? "student\n" : "uid=3000(student) gid=3000(student) groups=3000(student)\n")),
      command("hostname", () => say("practice\n")),
      command("uname", a => say(a.includes("-a") ? "Linux practice 6.8.0-browser #1 SMP x86_64 GNU/Linux\n" : a.includes("-r") ? "6.8.0-browser\n" : a.includes("-n") ? "practice\n" : "Linux\n")),
      command("clear", () => ask("clear")), command("reset", () => ask("clear")), 
      command("reset-files", async () => ask("fresh")),
      command("history", () => say(m.history.map((h, i) => `${String(i + 1).padStart(5)}  ${h}\n`).join(""))),
      command("less", (a, c) => pager(a, c, "less")), command("more", (a, c) => pager(a, c, "more")),
      command("nano", edit),
      command("man", async a => {
        const name = a.filter(x => x[0] !== "-").pop();
        if (!name) return say("", "What manual page do you want?\nFor example, try 'man man'.\n");
        const page = MAN[name] || (m.names().includes(name) && await m.manual(name));
        return page ? ask("page", { title: name, text: MAN[name] ? `${name}\n\n${page}` : page }) : say("", `No manual entry for ${name}\n`, 16);
      }),
      command("ps", a => {
        const long = a.some(x => /[ef]/.test(x)), all = list(p => long || a.join("").includes("a") || p.name === "bash");
        return say((long ? "UID          PID    PPID  C STIME TTY          TIME CMD\n" : "    PID TTY          TIME CMD\n") + all.map(p => { const tty = p.name === "bash" ? "pts/0" : "?    "; return long ? `student  ${String(p.pid).padStart(7)}       1  0 08:00 ${tty.padEnd(8)} 00:00:00 ${p.args}\n` : `${String(p.pid).padStart(7)} ${tty.padEnd(8)} 00:00:00 ${p.name}\n`; }).join(""));
      }),
      command("pgrep", a => { const g = match(a); return g ? { ...say(g.all.map(p => p.pid + (/a/.test(g.flags) || /l/.test(g.flags) && /f/.test(g.flags) ? " " + p.args : /l/.test(g.flags) ? " " + p.name : "") + "\n").join("")), exitCode: g.all.length ? 0 : 1 } : say("", "pgrep: no matching criteria specified\nTry `pgrep --help' for more information.\n", 2); }),
      command("pkill", async a => { const n = signal((a.find(x => /^-([0-9]+|[A-Z][A-Z0-9]+)$/.test(x)) || "-15").slice(1)), g = match(a.filter(x => !/^-([0-9]+|[A-Z][A-Z0-9]+)$/.test(x))); if (!g) return say("", "pkill: no matching criteria specified\n", 2); for (const p of g.all) await send(p, n); return { ...say(), exitCode: g.all.length ? 0 : 1 }; }),
      command("kill", async a => {
        if (a[0] === "-l") return say(SIGNALS.map((s, i) => `${String(i + 1).padStart(2)}) SIG${s}`.padEnd(16) + (i % 5 === 4 ? "\n" : "")).join("") + "\n");
        let n = 15;
        if (/^-./.test(a[0] || "")) { const s = a[0] === "-s" || a[0] === "-n" ? a.splice(0, 1)[1 - 1] && a[0] : a[0].slice(1); n = signal(s); a = a.slice(1); if (!n) return say("", `bash: kill: ${s}: invalid signal specification\n`); }
        if (!a.length) return say("", "kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ... or kill -l [sigspec]\n", 2);
        let err = "";
        for (const x of a) {
          const p = x[0] === "%" ? m.programs.find(q => q.job === +(x.slice(1) || 1)) : list(q => q.pid === +x)[0];
          if (p) await send(p, n); else err += x[0] === "%" ? `bash: kill: ${x}: no such job\n` : /^\d+$/.test(x) ? `bash: kill: (${x}) - ${x === "1" || x === "7" ? "Operation not permitted" : "No such process"}\n` : `bash: kill: ${x}: arguments must be process or job IDs\n`;
        }
        return say("", err);
      }),
      command("jobs", () => say(m.programs.filter(p => p.job).map(p => `[${p.job}]+  Running                 ${p.args} &\n`).join(""))),
      command("xxd", async (a, c) => {
        const flag = k => a.includes("-" + k), num = k => { const i = a.findIndex(x => x.startsWith("-" + k)); if (i < 0) return null; const v = a[i].slice(2) || a.splice(i + 1, 1)[0]; return +v; };
        const cols = num("c"), len = num("l"), skip = num("s") || 0, file = a.filter(x => x[0] !== "-" || x === "-")[0];
        let s = await read(a, c, file);
        if (flag("r")) return raw((flag("p") || a.includes("-ps") ? s : s.replace(/^[0-9a-f]+: ?((?:[0-9a-f]{2,4} ?)+).*$/gim, "$1")).replace(/[^0-9a-f]/gi, "").replace(/../g, h => String.fromCharCode(parseInt(h, 16))).replace(/^[0-9a-f]$/i, ""));
        s = s.slice(skip, len === null ? undefined : skip + len);
        const b = [...s].map(x => x.charCodeAt(0));
        if (flag("p") || flag("ps")) return say((b.map(x => hex(x)).join("").match(new RegExp(`.{1,${(cols || 30) * 2}}`, "g")) || []).map(l => l + "\n").join(""));
        const bin = flag("b"), w = cols || (bin ? 6 : 16), group = bin ? 1 : 2, rows = [];
        for (let i = 0; i < b.length; i += w) {
          const part = b.slice(i, i + w), each = part.map(x => bin ? x.toString(2).padStart(8, "0") : hex(x));
          let text = ""; for (let k = 0; k < w; k++) text += (each[k] ?? (bin ? "        " : "  ")) + ((k + 1) % group ? "" : " ");
          rows.push(`${hex(skip + i, 8)}: ${text}${w % group ? " " : ""} ${part.map(x => x > 31 && x < 127 ? String.fromCharCode(x) : ".").join("")}\n`);
        }
        return say(rows.join(""));
      }),
      command("cmp", async (a, c) => { const [x, y] = a.filter(f => f[0] !== "-"), p = await read(a, c, x), q = await read(a, c, y); let i = 0; while (i < p.length && i < q.length && p[i] === q[i]) i++; if (i === p.length && i === q.length) return say(); return i < Math.min(p.length, q.length) ? { ...say(`${x} ${y} differ: byte ${i + 1}, line ${p.slice(0, i).split("\n").length}\n`), exitCode: 1 } : say("", `cmp: EOF on ${p.length < q.length ? x : y} after byte ${i}, ${p[i - 1] === "\n" ? `line ${p.slice(0, i).split("\n").length - 1}` : `in line ${p.slice(0, i).split("\n").length}`}\n`); }),
      ...["zcat", "gunzip"].map(n => command(n, async (a, c) => {
        const f = a.filter(x => x[0] !== "-")[0], s = await read(a, c, f);
        if (n === "gunzip" && f && !a.includes("-c")) return say("", "gunzip: this small terminal only reads such files. Use: zcat FILE\n");
        if (!s.startsWith("\x1f\x8b")) return say("", `\ngzip: ${f || "stdin"}: not in gzip format\n`);
        return raw(latin(new Uint8Array(await new Response(new Blob([bytes(s)]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer())));
      })),
      command("file", async (a, c) => {
        const names = a.filter(x => x[0] !== "-"), wide = Math.max(...names.map(n => n.length)), rows = [];
        if (!names.length) return say("", "Usage: file [-bcCdEhikLlNnprsSvzZ0] [--apple] [--extension] ...\n");
        for (const n of names) {
          const e = d.data.get(d.resolvePath(c.cwd, n));
          rows.push((a.includes("-b") ? "" : `${n}: `.padEnd(wide + 2)) + (!e ? `cannot open \`${n}' (No such file or directory)` : e.type === "directory" ? "directory" : e.type === "symlink" ? (d.data.has(d.real(d.resolvePath(c.cwd, n))) ? "" : "broken ") + `symbolic link to ${e.target}` : kindOf(latin(await d.readFileBuffer(d.resolvePath(c.cwd, n))))) + "\n");
        }
        return say(rows.join(""));
      }),
      command("date", (a, c) => {
        const u = a.includes("-u") || a.includes("--utc"), i = a.findIndex(x => x === "-d" || x === "--date"), form = a.find(x => x[0] === "+");
        const zone = u ? "UTC" : c.env.get("TZ") || "UTC", when = i < 0 ? new Date() : moment(a[i + 1] ?? "", zone);
        if (!when) return say("", `date: invalid date '${a[i + 1]}'\n`);
        return say(clock(when, zone, form ? form.slice(1) : "%a %b %e %H:%M:%S %Z %Y") + "\n");
      }),
    ];
  }
}

/** Letters to change until one word is the other: "gerp" is close to "grep" */
function far(a, b) {
  const row = Array.from({ length: b.length + 1 }, (_, j) => j); let old = [];
  for (let i = 1; i <= a.length; i++) {
    let left = i, corner = i - 1; const before = [...row]; row[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const up = row[j]; left = Math.min(up + 1, left + 1, corner + (a[i - 1] !== b[j - 1]));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) left = Math.min(left, old[j - 2] + 1);
      corner = up; row[j] = left;
    }
    old = before;
  }
  return row[b.length];
}

function kindOf(s) {
  const n = i => s.charCodeAt(i) * 2 ** 24 + (s.charCodeAt(i + 1) << 16) + (s.charCodeAt(i + 2) << 8) + s.charCodeAt(i + 3);
  if (!s) return "empty";
  if (s.startsWith("\x89PNG")) return `PNG image data, ${n(16)} x ${n(20)}, ${s.charCodeAt(24)}-bit${{ 0: " grayscale", 2: "/color RGB", 3: " colormap", 4: " gray+alpha", 6: "/color RGBA" }[s.charCodeAt(25)]}, ${s.charCodeAt(28) ? "" : "non-"}interlaced`;
  if (s.startsWith("\xff\xd8\xff")) return "JPEG image data";
  if (s.startsWith("%PDF-")) return `PDF document, version ${s.slice(5, 8)}`;
  if (s.startsWith("\x1f\x8b")) return "gzip compressed data";
  if (s.startsWith("\x7fELF")) return "ELF 64-bit LSB pie executable, x86-64";
  if (s.startsWith("PK\x03\x04")) return "Zip archive data";
  if (/[\x00-\x06\x0e-\x1a\x1c-\x1f]/.test(s)) return "data";
  const how = (/[\x80-\xff]/.test(s) ? "Unicode text, UTF-8 text" : "ASCII text") + (s.startsWith("#!") ? " executable" : "") + (/\r\n/.test(s) ? ", with CRLF line terminators" : s.includes("\n") ? "" : ", with no line terminators") + (s.includes("\b") ? ", with overstriking" : "");
  return (/^#!.*bash/.test(s) ? "Bourne-Again shell script, " : /^#!.*\bsh/.test(s) ? "POSIX shell script, " : /^#!.*python/.test(s) ? "Python script, " : "") + how;
}

// ---- date: the few ways of saying a moment that the notes use
const parts = (t, zone) => Object.fromEntries(new Intl.DateTimeFormat("en-GB", { timeZone: zone, hourCycle: "h23", weekday: "long", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit" }).formatToParts(t).map(p => [p.type, p.value]));
const known = zone => { try { new Intl.DateTimeFormat("en", { timeZone: zone }); return zone; } catch { return "UTC"; } };
const ahead = (t, zone) => { const p = parts(t, zone); return Date.UTC(p.year, p.month - 1, p.day, p.hour, p.minute, p.second) - Math.floor(t / 1000) * 1000; };
function moment(s, zone) {
  let t = new Date(), rest = s.trim(), day = null, hour = null;
  const eat = re => { const m = rest.match(re); if (m) rest = (rest.slice(0, m.index) + " " + rest.slice(m.index + m[0].length)).trim(); return m; };
  const tz = eat(/^TZ="([^"]+)"/); zone = known(tz ? tz[1] : zone);
  const at = eat(/^@(-?\d+)/); if (at) return new Date(at[1] * 1000);
  const ymd = eat(/(\d{4})-(\d\d?)-(\d\d?)T?/), hms = eat(/(\d\d?):(\d\d)(?::(\d\d))?/), utc = eat(/\b(UTC|Z)\b/), name = eat(/\b(now|today|yesterday|tomorrow)\b/);
  if (utc) zone = "UTC";
  const p = parts(t, zone);
  if (ymd) day = [ymd[1], ymd[2] - 1, ymd[3]]; if (hms) hour = [hms[1], hms[2], hms[3] || 0];
  if (day || hour) { const guess = Date.UTC(...(day || [p.year, p.month - 1, p.day]), ...(hour || [0, 0, 0])); t = new Date(guess - ahead(new Date(guess - ahead(new Date(guess), zone)), zone)); }
  let move = { yesterday: -864e5, tomorrow: 864e5 }[name?.[1]] || 0, step;
  while ((step = eat(/([+-]?)\s*(\d+)\s*(second|sec|minute|min|hour|day|week)s?( ago)?/))) move += (step[1] === "-" ? -1 : 1) * (step[4] ? -1 : 1) * step[2] * { second: 1e3, sec: 1e3, minute: 6e4, min: 6e4, hour: 36e5, day: 864e5, week: 6048e5 }[step[3]];
  return rest || Number.isNaN(+t) ? null : new Date(+t + move);
}
function clock(t, zone, form) {
  zone = known(zone);
  const p = parts(t, zone), off = ahead(t, zone) / 6e4, two = n => String(n).padStart(2, "0"), month = new Date(Date.UTC(2000, p.month - 1, 1)).toLocaleString("en", { month: "long", timeZone: "UTC" });
  const short = zone === "UTC" ? "UTC" : { "Asia/Kolkata": "IST", "Asia/Tokyo": "JST" }[zone] || new Intl.DateTimeFormat("en", { timeZone: zone, timeZoneName: "short" }).formatToParts(t).find(x => x.type === "timeZoneName").value;
  const signs = { Y: p.year, m: p.month, d: p.day, e: String(+p.day).padStart(2), H: p.hour, M: p.minute, S: p.second, y: p.year.slice(2), A: p.weekday, a: p.weekday.slice(0, 3), B: month, b: month.slice(0, 3), Z: short, s: Math.floor(t / 1000), n: "\n", t: "\t", "%": "%",
    F: `${p.year}-${p.month}-${p.day}`, T: `${p.hour}:${p.minute}:${p.second}`, R: `${p.hour}:${p.minute}`, D: `${p.month}/${p.day}/${p.year.slice(2)}`, I: two(p.hour % 12 || 12), p: p.hour < 12 ? "AM" : "PM", z: `${off < 0 ? "-" : "+"}${two(Math.floor(Math.abs(off) / 60))}${two(Math.abs(off) % 60)}`, N: "000000000" };
  return form.replace(/%(.)/g, (all, k) => signs[k] ?? all);
}

const HELP = `The commands of the notes work here. The most useful ones:

  look       pwd  ls  cd  cat  head  tail  less  wc  tree  file
  make       mkdir  touch  echo hi > file  cp  mv  rm  nano
  search     find  grep  diff  strings
  join       |  sort  uniq  cut  tr  sed  xargs  $( )
  rights     ls -l  chmod  stat
  programs   ps  pgrep  kill  jobs
  codes      base64  xxd  md5sum  sha256sum

man grep explains one of them.   clear wipes the screen.   reset-files brings all files back.
`;
const MAN = {
  ls: "List what is in a folder.\n\n  ls            here\n  ls college    in another folder\n  ls -l         the long way: rights, size, date\n  ls -a         hidden names, too\n  ls -t         newest first\n  ls -S         biggest first\n  ls -r         turns any order around\n  ls -h         sizes in K and M, together with -l",
  cat: "Print a file, all of it.\n\n  cat file        read it\n  cat a b         one after the other\n  cat -n file     with line numbers\n  cat -v file     invisible characters become visible",
  cut: "Keep only a part of every line.\n\n  cut -d, -f2 file      the second column, commas divide them\n  cut -c 1-10 file      the first ten characters",
  tr: "Swap or delete characters. It reads only what comes in through | or <\n\n  tr a-z A-Z            small letters become capitals\n  tr -d ' '             delete every space\n  tr -s ' '             many spaces become one",
  paste: "Put files side by side.\n\n  paste a b             line by line next to each other\n  paste -s -d, a        all lines of one file in one line",
  cd: "Change directory: go into another folder.\n\n  cd photos     into photos\n  cd ..         one folder up\n  cd ../..      two up\n  cd            home\n  cd -          back to where you just were",
  pwd: "Print working directory: where am I?",
  less: "Read a long text page by page.\n\n  Space, arrows   move\n  /word, Enter    search, n finds the next one\n  g   G           to the start, to the end\n  q               leave",
  man: "Show the manual page of a command:  man ls\n\nThe pages here are short. On a real Linux machine they are long and complete.",
  ps: "List the programs that are running.\n\n  ps         yours, in this window\n  ps -ef     all of them, with the whole command\n\nThe number under PID is the name you use for kill.",
  pgrep: "Find a program's number by its name.\n\n  pgrep -f radio     search in the whole command\n  pgrep -lf radio    show the command, too",
  pkill: "Send a signal to a program by its name:  pkill -f radio",
  kill: "Send a signal to a program.\n\n  kill 345       signal 15: please stop\n  kill -9 345    cannot be ignored\n  kill -10 345   signal 10: the program decides what it means\n  kill -l        all signals",
  jobs: "List the programs that you started in the background with &.   kill %1 stops the first.",
  nano: "Write or change a text file.   nano notes.txt\n\nSave and close with the buttons, or Ctrl+S and Escape.",
  xxd: "Show the bytes of a file.\n\n  xxd file          numbers and letters side by side\n  xxd -p file       only the numbers (hex)\n  xxd -r -p file    turn hex back into bytes\n  xxd -b file       zeros and ones\n  xxd -l 16 file    only the first 16 bytes",
  file: "Say what a file really is. It reads the first bytes, not the name.   file *",
  date: "Show the time, or calculate with it.\n\n  date +%H:%M                      only hours and minutes\n  date -d '14:19 5 minutes' +%H:%M  five minutes later\n  TZ=Asia/Tokyo date               the clock in Tokyo",
  zcat: "Read a file that was squeezed with gzip:  zcat notes.gz",
  cmp: "Compare two files byte by byte. No answer means: they are the same.",
  "reset-files": "Put all files back to how they started. Everything you made is gone after that.",
  exit: "Leave the shell. Here you get a fresh one at once.",
};
