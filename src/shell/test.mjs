#!/usr/bin/env node
// Is the terminal in the browser right?    node src/shell/test.mjs [NAME]
// 1. every command of the notes prints what the notes say   2. every exercise can be solved, and isn't solved before it starts
// 3. nothing breaks it   4. with the NAME of a running practice machine: the same answers as real Ubuntu, for the lines in same.txt
import { readFileSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { Machine } from "../../docs/shell/machine.js";
import { EXERCISES } from "../../docs/shell/exercises.js";

const here = new URL("../../", import.meta.url), home = JSON.parse(readFileSync(new URL("docs/shell/home.json", here)));
const HOME = "/home/student", text = r => (r.out + "").replace(/\x1b\[[\d;]*m/g, "").trimEnd();
let bad = 0, count = 0;
const check = (ok, what) => { count++; if (!ok) { bad++; console.log("FAIL", what); } };

for (const page of ["linux", "codes", "files", "detective"]) {
  for (const [, where, body] of readFileSync(new URL(`src/pages/${page}.md`, here), "utf8").matchAll(/^```run ?(.*)\n([\s\S]*?)^```$/gm)) {
    if (/exiftool|python3|curl/.test(body)) continue;  // these stay on the real machine, and their blocks have no "Try it" (build.py)
    const m = await Machine.start(home);
    await m.run(`cd ~/${where && where !== "." ? "session/" + where : ""}`);
    const steps = [];
    for (const l of body.trimEnd().split("\n")) l.startsWith("$ ") ? steps.push([l.slice(2), []]) : steps.at(-1)[1].push(l);
    for (const [cmd, want] of steps) {
      const got = text(await m.run(cmd)), like = want.map(w => w === "…" ? "[\\s\\S]*" : w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("\n");
      check(new RegExp(`^${like}$`).test(got), `${page} [${where}] $ ${cmd}\n  notes: ${want.join("\\n").slice(0, 300)}\n  here:  ${got.slice(0, 300)}`);
    }
  }
}
console.log(`notes: ${count} commands, ${bad} wrong`);

const one = await Machine.start(home);  // all in the same machine, one after the other, as a student does
for (const e of EXERCISES) {
  const where = readFileSync(new URL(`src/pages/${e.page}.md`, here), "utf8");
  check(where.includes(`\n# ${e.station} | `), `${e.id}: no station ${e.station} on ${e.page}`);
  check(e.hints.length === 2 && e.text && e.title && e.well, `${e.id}: something is missing`);
  await one.begin(e);
  check(!one.done(e, await one.run("ls")) && !one.done(e, await one.run("echo " + e.way.at(-1).replace(/[^\w ]/g, ""))), `${e.id} is solved before it is solved`);
  await one.begin(e);
  let ok = false;
  for (const [i, l] of e.way.entries()) { ok = one.done(e, await one.run(l)); if (ok && i < e.way.length - 1) check(false, `${e.id} is solved too early, by ${l}`); }
  check(ok, `${e.id}: its own way doesn't solve it`);
}
console.log(`exercises: ${EXERCISES.length}`);

// typing nonsense: it always answers, soon, and a fresh shell on the same files still works. The same seed every time
let seed = 7; const pick = a => a[(seed = seed * 48271 % 2147483647) % a.length];
const BITS = ["ls", "cat", "cd", "rm -rf", "mv", "cp -r", "echo", "find", "grep -r", "sort", "xargs", "sed", "awk", "tr", "cut", "chmod", "kill", "less", "nano", "man", "exit", "eval", "exec", "source", "bash -c", "trap", "set -e", "export PATH=", "unset", "function f()", "while true; do", "for i in *", "do", "done", "if", "then", "fi", "case", "esac",
  "|", "||", "&&", ";", "&", ">", ">>", "<", "<<EOF", "<<<", "2>&1", "(", ")", "((", "{", "}", "[", "[[", "]]", "$(", "`", "'", '"', "\\", "$", "${", "$$", "$?", "!", "#", "*", "?", "~", "/", "..", ".", "-", "--", "-rf", "-9", "-1", "999999999", "/dev/null", "/proc", "/etc/passwd", "session", "college", "welcome.txt", "\n", "\t", "\0", "ü", "漢", "🫖", "a".repeat(3000)];
const wild = await Machine.start(home); let slowest = 0;
for (let i = 0; i < 1500; i++) {
  const line = Array.from({ length: 1 + pick([0, 1, 2, 3, 4, 5, 6]) }, () => pick(BITS)).join(pick([" ", " ", ""])), t = Date.now();
  try { const r = await wild.run(line); if (!r.more && typeof r.out !== "string") throw new Error("no answer"); wild.complete(line); } catch (e) { check(false, `${JSON.stringify(line.slice(0, 200))} broke it: ${e.stack.split("\n").slice(0, 3)}`); }
  const ms = Date.now() - t; if (ms > slowest) { slowest = ms; if (ms > 3000) check(false, `${ms} ms: ${JSON.stringify(line.slice(0, 200))}`); }
}
await wild.run("exit"); check(text(await wild.run("echo ok")) === "ok", "after nonsense, the shell doesn't answer any more");
const again = await Machine.start(home, JSON.parse(JSON.stringify(wild.save())));
check(JSON.stringify(again.save().files) === JSON.stringify(wild.save().files), "a saved machine comes back different");
await again.fresh(); check(!Object.keys(again.save().files.files).length && !again.save().files.gone.length, "reset-files leaves something behind");
console.log(`nonsense: 1500 lines, the slowest took ${slowest} ms`);

if (process.argv[2]) {
  const lines = readFileSync(new URL("same.txt", import.meta.url), "utf8").split("\n").filter(l => l && !l.startsWith("#")).concat(EXERCISES.filter(e => !e.first).map(e => `[${(e.from ?? e.at).replace(/^$/, ".")}] ${e.way.join("; ")}`));
  const as = ["exec", "-i", "-u", "student", "-e", `HOME=${HOME}`, "-e", "USER=student", process.argv[2], "bash", "-l"];
  const script = "reset-files > /dev/null\n" + lines.map(l => { const [, at, cmd] = l.match(/^\[(.*?)\] (.*)$/); return `cd ~; cd ${at || "."}\n${cmd}\necho "@$?@"`; }).join("\n") + "\n";
  spawnSync("docker", [...as, "-c", "cat > /tmp/same.sh"], { input: script });
  const want = spawnSync("docker", [...as, "-c", "shopt -s expand_aliases; . /tmp/same.sh < /dev/null 2>&1"], { encoding: "utf8", maxBuffer: 1e8 }).stdout.split(/@(\d+)@\n/);
  // curly quotes, the width of number columns and "Try --help" lines may differ
  const plain = s => s.replace(/\/tmp\/same.sh: |(bash: )line \d+: /g, "bash: ").replace(/^bash: line \d+: /gm, "bash: ").replace(/[‘’`]/g, "'").replace(/^ +/gm, "").replace(/\nTry '.*/g, "").trimEnd();
  const m = await Machine.start(home); let same = 0;
  for (const [i, l] of lines.entries()) {
    const [, at, cmd] = l.match(/^\[(.*?)\] (.*)$/);
    await m.run("cd ~; cd " + (at || "."));
    const r = await m.run(cmd), a = plain(want[i * 2] || ""), b = plain(text(r));
    if (a === b && +want[i * 2 + 1] === r.code) same++; else console.log(`--- [${at}] $ ${cmd}\n  real (${want[i * 2 + 1]}): ${JSON.stringify(a.slice(0, 260))}\n  here (${r.code}): ${JSON.stringify(b.slice(0, 260))}`);
  }
  console.log(`like the real machine: ${same} of ${lines.length}`);
}
process.exit(bad ? 1 : 0);
