// The machine runs in here, away from the page: whatever a line does, the page stays quick, and terminal.js can switch this off and start it again.
import { Machine } from "./machine.js";
import { EXERCISES } from "./exercises.js";

let m, home, last, exercise, stop, queue = Promise.resolve();
const work = {
  async start(saved) {
    home = await (await fetch(new URL("home.json", import.meta.url))).json();
    try { m = await Machine.start(home, saved); } catch { m = await Machine.start(home); }  // a memory that can't be read is no memory
    last = keep();
    return { cwd: m.cwd, history: m.history, exercises: EXERCISES.map(({ done, at, from, first, ...e }) => e) };
  },
  async begin(what) {
    exercise = typeof what === "string" ? EXERCISES.find(e => e.id === what) : null;
    await m.begin(exercise || what);
    return { cwd: m.cwd };
  },
  leave() { exercise = null; },
  async run(line, cols) {
    stop = new AbortController();
    const r = await m.run(line, { signal: stop.signal, cols });
    if (r.more) return r;
    const { stdout, ...answer } = r;
    if (r.ask?.what === "fresh") { await m.fresh(); answer.cwd = m.cwd; }
    if (exercise && m.done(exercise, r)) { answer.solved = exercise.id; exercise = null; }
    return answer;
  },
  complete(line) { return m.complete(line); },
  async write(path, text) { try { await m.disk.writeFile(path, text); return {}; } catch (e) { return { error: /EACCES/.test(e.message) ? "Permission denied" : /ENOENT/.test(e.message) ? "No such folder" : "It could not be saved" }; } },
  async fresh() { exercise = null; await m.fresh(); return { cwd: m.cwd }; },
};
const keep = () => JSON.stringify(m.save());

onmessage = ({ data: [id, what, ...args] }) => {
  if (what === "ping") return postMessage([id, {}]);
  if (what === "stop") return stop?.abort();
  queue = queue.then(async () => {
    let answer;
    try { answer = await work[what](...args) || {}; } catch (e) { answer = { error: e.message, out: "", cwd: m?.cwd }; }
    const now = m && what !== "complete" ? keep() : last;
    postMessage([id, answer, now === last ? undefined : now]);
    last = now;
  });
};
