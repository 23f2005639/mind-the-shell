// The terminal you see: a drawer at the foot of every lesson, and the whole of terminal.html. The shell itself lives in worker.js.
const HOME = "/home/student", MEMORY = "shell", SOLVED = "shell-solved";
const el = (html, box = document.createElement("template")) => { box.innerHTML = html; return box.content.firstElementChild; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const recall = key => { try { return JSON.parse(localStorage[key]); } catch { return null; } };
const remember = (key, text) => { try { localStorage[key] = text; return true; } catch { return false; } };  // private window, or full

// ---------------------------------------------------------------- the worker, and how it is brought back when a line hangs
let worker, calls = new Map(), count = 0, memory = recall(MEMORY), warned = false;
function hire() {
  worker = new Worker(new URL("worker.js", import.meta.url), { type: "module" });
  worker.onmessage = ({ data: [id, answer, state] }) => {
    if (state) { memory = JSON.parse(state); if (!remember(MEMORY, state) && !warned) { warned = true; print("These files are too big for the browser to remember. They will be gone when you leave the page.", "note"); } }
    calls.get(id)?.(answer); calls.delete(id);
  };
  worker.onerror = e => { e.preventDefault(); for (const [id, done] of calls) { calls.delete(id); done({ error: "The terminal could not start in this browser.", out: "" }); } };
}
const ask = (what, ...args) => new Promise(done => { calls.set(++count, done); worker.postMessage([count, what, ...args]); });
const soon = (promise, ms) => Promise.race([promise, new Promise(done => setTimeout(done, ms, null))]);

/** Runs a line. The worker is asked every second if it still listens. If not, a new one takes over with the files of the line before. */
async function run(line) {
  const letter = Object.assign(document.createElement("span"), { textContent: "0".repeat(20) }); out.append(letter);
  const cols = Math.floor(out.clientWidth / (letter.offsetWidth / 20)); letter.remove();
  const answer = ask("run", line, cols);
  for (;;) {
    const r = await soon(answer, 1000);
    if (r) return r;
    if (!await soon(ask("ping"), wanted ? 700 : 5000)) return again();
  }
}
let wanted = false;  // Ctrl+C was pressed
async function again() {
  worker.terminate(); calls.clear(); hire();
  const r = await ask("start", memory);
  if (task) await ask("begin", task.id || task);
  return { out: "", cwd: r.cwd, note: "Stopped: that never ends. Here is a fresh shell, and your files are still there." };
}

// ---------------------------------------------------------------- the window
const box = el(`<section class="sh" aria-label="Terminal">
  <div class="sh-top"><b>Terminal</b><span class="panes" role="img"></span><button type="button" data-do="reset">Reset files</button><button type="button" data-do="close">Close</button></div>
  <div class="sh-task"></div>
  <div class="sh-screen"><div class="sh-out" role="log" aria-live="polite"></div>
    <form class="sh-in"><span class="prompt"></span><textarea rows="1" aria-label="Type a command, then press Enter" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" enterkeyhint="go"></textarea></form></div>
  <div class="sh-keys" role="group" aria-label="Keys that phones don't have">${["Tab", "↑", "|", ">", "~", "/", "-", "*", "$", "Ctrl+C"].map(k => `<button type="button" tabindex="-1" data-key="${k}"${k === "↑" ? ' aria-label="The line before"' : ""}>${k}</button>`).join("")}</div>
</section>`);
const $ = s => box.querySelector(s), out = $(".sh-out"), form = $(".sh-in"), input = $("textarea"), screen = $(".sh-screen"), panel = $(".sh-task");
let cwd = HOME, history = [], at = 0, draft = "", open = "", busy = true, list = [], task = null, ready;
const solved = new Set(recall(SOLVED) || []);

const place = () => cwd.startsWith(HOME) ? "~" + cwd.slice(HOME.length) : cwd;
const prompt = () => open ? "&gt; " : `<b>student@practice:</b><i>${esc(place())}</i>$ `;
function measure() { input.style.textIndent = $(".prompt").offsetWidth + "px"; input.style.height = "0"; input.style.height = input.scrollHeight + "px"; }
function fresh() { $(".prompt").innerHTML = busy ? "" : prompt(); measure(); screen.scrollTop = screen.scrollHeight; }
/** Colours, and what a screen does with "one step back" and "to the start of the line" */
function draw(text) {
  const over = l => { if (!/[\b\r]/.test(l)) return l; const cells = []; let x = 0; for (const c of l.replace(/\x1b\[[\d;]*m/g, "")) c === "\b" ? x = Math.max(0, x - 1) : c === "\r" ? x = 0 : cells[x++] = c; return cells.join(""); };
  let inside = false;
  return esc(text.split("\n").map(over).join("\n")).replace(/\x1b\[([\d;]*)m/g, (_, n) => { const end = inside ? "</span>" : ""; inside = !!n && n !== "0"; return end + (inside ? `<span class="c${n.split(";").pop()}">` : ""); }) + (inside ? "</span>" : "");
}
function print(text, kind = "", html = false) {
  if (!text) return;
  const p = document.createElement("div"); p.className = kind; p.innerHTML = html ? text : draw(text.replace(/\n$/, "")); out.append(p);
  while (out.childElementCount > 300) out.firstElementChild.remove();
  screen.scrollTop = screen.scrollHeight;
}

async function enter(text) {
  if (busy) return;
  if (!text.trim() && !open && task?.over) return lessonDone() ? close() : next();
  const lines = text.replace(/\n+$/, "").split("\n");  // several lines, pasted: one after the other
  busy = true; input.value = "";
  for (const l of lines) {
    print(prompt() + esc(l), "line", true); fresh();
    const line = open ? open + "\n" + l : l;
    if (!line.trim()) continue;
    if (open) history.pop();
    if (history.at(-1) !== line) history.push(line);
    wanted = false;
    const r = await run(line);
    if (r.more) { open = line; continue; }
    open = ""; cwd = r.cwd || cwd;
    print(r.out); if (r.error) print(r.error, "note"); print(r.note, "note");
    if (r.ask?.what === "clear") out.replaceChildren();
    if (r.ask?.what === "fresh") print("All files are back as they were on the first day.", "note");
    if (r.ask?.what === "page") await page(r.ask);
    if (r.ask?.what === "edit") await edit(r.ask);
    if (r.solved) win(r.solved);
  }
  busy = false; at = history.length; draft = ""; fresh();
}

const type = text => { input.setRangeText(text, input.selectionStart, input.selectionEnd, "end"); measure(); };
const put = text => { input.value = text; input.setSelectionRange(text.length, text.length); measure(); };
const older = step => { if (at === history.length) draft = input.value; at = Math.min(history.length, Math.max(0, at + step)); put(at === history.length ? draft : history[at]); };
async function tab() {
  if (busy) return;
  const typed = input.value, cut = input.selectionStart, r = await ask("complete", typed.slice(0, cut));
  if (input.value !== typed) return;
  if (r.line && r.line !== typed.slice(0, cut)) { put(r.line + typed.slice(cut)); input.setSelectionRange(r.line.length, r.line.length); }
  else if (r.list?.length) { print(prompt() + esc(typed), "line", true); print(r.list.join("   ")); fresh(); }
}
function cancel() {
  if (busy) { wanted = true; return worker.postMessage([0, "stop"]); }
  print(prompt() + esc(input.value) + "^C", "line", true); if (open) history.pop(); open = ""; put(""); at = history.length; fresh();
}

form.onsubmit = e => { e.preventDefault(); enter(input.value); };
input.oninput = measure;
input.onkeydown = e => {
  if (e.isComposing) return;
  const ctrl = e.ctrlKey && !e.altKey && !e.metaKey && e.key.toLowerCase(), k = e.key;
  if (k === "Enter") enter(input.value);
  else if (k === "Tab" && !e.shiftKey && input.value) tab();  // with nothing typed, Tab walks on through the page as everywhere
  else if (k === "ArrowUp") older(-1);
  else if (k === "ArrowDown") older(1);
  else if (k === "Escape") return void ($('[data-do="close"]').hidden ? panel.querySelector("button,summary,a") : $('[data-do="close"]'))?.focus();
  else if (ctrl === "c" && input.selectionStart === input.selectionEnd && !String(getSelection())) cancel();
  else if (ctrl === "l") { out.replaceChildren(); fresh(); }
  else if (ctrl === "u") { input.setRangeText("", 0, input.selectionStart, "start"); measure(); }
  else if (ctrl === "a") input.setSelectionRange(0, 0);
  else if (ctrl === "e") input.setSelectionRange(input.value.length, input.value.length);
  else return;
  e.preventDefault();
};
screen.onclick = e => { if (!String(getSelection()) && !e.target.closest("button,textarea,a,.sh-page")) input.focus({ preventScroll: true }); };
$(".sh-keys").onpointerdown = e => e.preventDefault();  // the phone's keyboard stays open
$(".sh-keys").onclick = e => { const k = e.target.dataset.key; if (!k) return; k === "Tab" ? tab() : k === "↑" ? older(-1) : k === "Ctrl+C" ? cancel() : type(k); };
new ResizeObserver(measure).observe(screen);

// ---------------------------------------------------------------- less and nano
const over = (html, wire) => new Promise(done => {
  const p = el(html), end = v => { p.remove(); screen.classList.remove("covered"); input.focus({ preventScroll: true }); done(v); };
  screen.classList.add("covered"); screen.append(p); wire(p, end);
});
const page = ({ title, text }) => over(`<div class="sh-page"><pre tabindex="0" aria-label="${esc(title)}"></pre><form><span>${esc(title)}</span><input aria-label="Search" placeholder="/ to search" spellcheck="false" autocapitalize="off" autocomplete="off"><button type="button">Leave (q)</button></form></div>`, (p, end) => {
  const pre = p.querySelector("pre"), find = p.querySelector("input"), rows = text.replace(/\n$/, "").split("\n"); let row = -1, word = "";
  pre.innerHTML = rows.map(r => `<span>${draw(r) || " "}</span>`).join("\n");
  const go = step => {
    if (!word) return;
    for (let i = 1; i <= rows.length; i++) { const n = (row + step * i + rows.length * 2) % rows.length; if (rows[n].toLowerCase().includes(word)) { pre.children[row]?.classList.remove("hit"); row = n; pre.children[n].classList.add("hit"); pre.scrollTop = pre.children[n].offsetTop - 40; return; } }
    find.value = ""; find.placeholder = "Not found: " + word;
  };
  p.querySelector("button").onclick = () => end();
  p.querySelector("form").onsubmit = e => { e.preventDefault(); word = find.value.toLowerCase(); row = -1; go(1); pre.focus(); };
  p.onkeydown = e => {
    if (e.key === "Escape") return e.preventDefault(), end();
    if (e.target === find || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = { q: end, "/": () => { find.value = ""; find.focus(); }, n: () => go(1), N: () => go(-1), g: () => pre.scrollTo(0, 0), G: () => pre.scrollTo(0, pre.scrollHeight), b: () => pre.scrollBy(0, 40 - pre.clientHeight), f: () => pre.scrollBy(0, pre.clientHeight - 40), j: () => pre.scrollBy(0, 24), Enter: () => pre.scrollBy(0, 24), k: () => pre.scrollBy(0, -24) }[e.key];
    if (k) { e.preventDefault(); k(); }
  };
  pre.focus();
});
const edit = ({ path, text }) => over(`<div class="sh-page"><textarea spellcheck="false" autocapitalize="off" autocomplete="off" aria-label="Text of ${esc(path)}"></textarea><form><span>${esc(path.replace(HOME, "~"))}</span><button>Save (Ctrl+S)</button><button type="button">Leave (Esc)</button></form></div>`, (p, end) => {
  const area = p.querySelector("textarea"), [save, leave] = p.querySelectorAll("button"), note = p.querySelector("span"); let kept = text; area.value = text;
  const store = async () => { const now = area.value && !area.value.endsWith("\n") ? area.value + "\n" : area.value, r = await ask("write", path, now); if (r.error) return note.textContent = `Error writing ${path.split("/").pop()}: ${r.error}`; kept = area.value; note.textContent = "Saved"; };
  const go = () => { if (area.value !== kept && leave.textContent !== "Leave without saving") return leave.textContent = "Leave without saving"; end(); };
  p.querySelector("form").onsubmit = e => { e.preventDefault(); store(); }; leave.onclick = go;
  p.onkeydown = e => { const c = e.ctrlKey && e.key.toLowerCase(); if (c === "s" || c === "o") { e.preventDefault(); store(); } else if (e.key === "Escape" || c === "x") { e.preventDefault(); go(); } };
  area.focus();
});

// ---------------------------------------------------------------- exercises
const here = location.pathname.match(/(\w+)\.html$/)?.[1], LINES = { linux: "Linux", codes: "Codes", files: "Files", detective: "Detective" };
function panes() {
  const p = $(".panes"); p.ariaLabel = `${solved.size} of ${list.length} exercises solved`;
  if (!p.childElementCount) p.innerHTML = list.map((e, i) => `<i style="--n:${i}" title="${esc(e.title)}"></i>`).join("");
  list.forEach((e, i) => p.children[i].classList.toggle("lit", solved.has(e.id)));
}
function menu(only) {
  task = null; ask("leave");
  const some = list.filter(e => !only || e.page === only), left = some.find(e => !solved.has(e.id));
  panel.innerHTML = `<h2>${solved.size ? `${solved.size} of ${list.length} solved` : "A Linux to play with"}</h2><p>${solved.size ? "Every exercise you solve lights a piece of the window." : "It lives in this page. Nothing you type can break your computer, and your files stay here until you come back."}</p>`
    + (left ? `<p><button type="button" class="btn" data-begin="${left.id}">${solved.size ? "Go on" : "First exercise"}</button></p>` : "<p><b>All solved.</b> Your own practice machine has more: <a href=\"setup.html\">get it</a>.</p>")
    + Object.entries(LINES).map(([k, name]) => { const mine = some.filter(e => e.page === k); return mine.length ? `<h3 class="line-${k}">${name}</h3><ol class="line-${k}">${mine.map(e => `<li><button type="button" data-begin="${e.id}"${solved.has(e.id) ? ' class="lit"' : ""}>${esc(e.title)}${solved.has(e.id) ? "<small> solved</small>" : ""}</button></li>`).join("")}</ol>` : ""; }).join("")
    + (only ? '<p><button type="button" data-do="all">All exercises</button></p>' : "");
  panel.scrollTop = 0;
}
async function begin(id) {
  await ready;
  const e = list.find(x => x.id === id); if (!e || busy) return;
  busy = true; task = { ...e, way: [...e.way], shown: 0 };
  const r = await ask("begin", id);
  cwd = r.cwd || cwd; open = ""; busy = false; out.replaceChildren();
  show(); put(""); fresh(); input.focus({ preventScroll: true });
}
/** In the drawer of a lesson, and nothing left to solve there: time to go back to the notes */
const lessonDone = () => box.classList.contains("drawer") && !list.some(e => e.page === task.page && e.station === task.station && !solved.has(e.id));
function show() {
  const e = task, mine = box.classList.contains("drawer") ? list.filter(x => x.page === e.page && x.station === e.station) : list, n = mine.findIndex(x => x.id === e.id);
  panel.innerHTML = `<p class="sh-nr line-${e.page}">Exercise ${n + 1} of ${mine.length}${mine === list ? "" : " in this lesson"}</p><h2>${esc(e.title)}</h2><p>${e.text}</p>`
    + e.hints.slice(0, e.shown).map(h => `<p class="hint">${esc(h)}</p>`).join("") + (e.way.told ? `<p class="hint">One way:</p><pre tabindex="0">${esc(e.way.join("\n"))}</pre>` : "")
    + (e.over ? `<p class="well"><b>Solved.</b> ${esc(e.well)}</p><p>${lessonDone() ? 'You finished the exercises of this lesson.</p><p><button type="button" class="btn" data-do="close">Back to the notes</button> <button type="button" data-do="next">More exercises</button>' : '<button type="button" class="btn" data-do="next">Next exercise</button>'}</p>` : "")
    + `<p class="sh-row">${!e.over && e.shown < e.hints.length ? `<button type="button" data-do="hint">${e.shown ? "Second hint" : "Hint"}</button>` : ""}${!e.over && e.shown === e.hints.length && !e.way.told ? '<button type="button" data-do="way">Show one way</button>' : ""}<button type="button" data-do="over">Start over</button><button type="button" data-do="menu">All exercises</button>${e.page !== here ? `<a href="${e.page}.html#${e.station}">The lesson</a>` : ""}</p>`;
  if (e.shown || e.over) panel.scrollTop = panel.scrollHeight;
}
function win(id) {
  solved.add(id); remember(SOLVED, JSON.stringify([...solved]));
  print(`Solved. ${task.well}\n${lessonDone() ? "That was the last one of this lesson. Press Enter to go back to the notes." : "Press Enter for the next one."}`, "won"); task.over = true; panes(); show();
}
const next = () => { const i = list.findIndex(e => e.id === task?.id), e = [...list.slice(i + 1), ...list.slice(0, i)].find(e => !solved.has(e.id)); return e ? begin(e.id) : menu(); };
/** "Try it" next to an example in the notes: the same folder, and its lines to tap or to type. */
async function follow(folder, lines) {
  await ready; if (busy) return;
  busy = true; task = { at: folder ? "session/" + folder : "" };
  const r = await ask("begin", task); cwd = r.cwd || cwd; open = ""; busy = false; out.replaceChildren();
  panel.innerHTML = `<h2>From the notes</h2><p>You stand in the right folder. Type these lines yourself, or tap one to put it there, and press Enter.</p><ol class="say">${lines.map(l => `<li><button type="button" data-line="${esc(l)}"><code>${esc(l)}</code></button></li>`).join("")}</ol><p><button type="button" data-do="menu">Exercises</button></p>`;
  put(""); fresh(); input.focus({ preventScroll: true });
}

box.addEventListener("click", async e => {
  const b = e.target.closest("button"); if (!b) return;
  if (b.dataset.begin) return begin(b.dataset.begin);
  if (b.dataset.line !== undefined) { put(b.dataset.line); return input.focus({ preventScroll: true }); }
  const go = { hint: () => { task.shown++; show(); }, way: () => { task.way.told = true; show(); }, over: () => begin(task.id), next, menu: () => menu(LINES[here] && here), all: () => menu(), close,
    reset: async () => {
      if (busy) return;
      if (b.dataset.sure !== "1") { b.dataset.sure = "1"; b.textContent = "Really? Your files go"; return setTimeout(() => { b.dataset.sure = ""; b.textContent = "Reset files"; }, 4000); }
      busy = true; const r = await ask("fresh"); cwd = r.cwd; busy = false; b.dataset.sure = ""; b.textContent = "Reset files"; print("All files are back as they were on the first day.", "note"); menu(LINES[here] && here); fresh();
    } }[b.dataset.do];
  if (go) { await go(); if (["hint", "way"].includes(b.dataset.do)) input.focus({ preventScroll: true }); }
});

// ---------------------------------------------------------------- open and close
let from = null;
function close() { box.classList.remove("up"); box.inert = true; document.documentElement.style.removeProperty("--sh"); from?.focus({ preventScroll: true }); }
function fit() {  // above a phone's keyboard
  const v = visualViewport; if (!v || !matchMedia("(pointer:coarse)").matches) return;
  box.style.setProperty("--tall", v.height + "px"); box.style.setProperty("--down", v.offsetTop + "px"); screen.scrollTop = screen.scrollHeight;
}
visualViewport?.addEventListener("resize", fit); visualViewport?.addEventListener("scroll", fit);

/** what: {exercise: id}, {station: id}, {folder, lines} or nothing. inside: the element that holds it on terminal.html */
export async function start(what = {}, inside) {
  if (!ready) {
    hire();
    if (inside) { inside.replaceChildren(box); $('[data-do="close"]').hidden = true; } else { box.classList.add("drawer"); document.body.append(box); box.offsetWidth; }
    panel.innerHTML = "<p>Waking the machine up…</p>";
    ready = ask("start", memory).then(r => {
      if (r.error) { panel.innerHTML = `<p>${esc(r.error)} You can still get <a href="setup.html">your own machine</a>.</p>`; return; }
      cwd = r.cwd; history = r.history; at = history.length; list = r.exercises; busy = false; panes(); fresh();
      if (memory?.history?.length) print("Welcome back. Your files are where you left them.", "note"); else print("This is a small Linux. Type help to see what it knows, or begin with an exercise.", "note");
    });
  }
  if (!inside) { from = document.activeElement; box.inert = false; box.classList.add("up"); document.documentElement.style.setProperty("--sh", box.offsetHeight + "px"); }
  await ready; fit(); if (!list.length) return;
  if (what.lines) return follow(what.folder, what.lines);
  const e = list.find(e => e.id === what.exercise) || what.station && (list.find(e => e.station === what.station && !solved.has(e.id)) || list.find(e => e.station === what.station));
  if (e) return begin(e.id);
  if (!task) menu(LINES[here] && here);
  if (!inside || matchMedia("(pointer:fine)").matches) input.focus({ preventScroll: true });
}
