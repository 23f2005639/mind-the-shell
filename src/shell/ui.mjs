#!/usr/bin/env node
// The terminal, used like a person would, in Chromium and Firefox.   node src/shell/ui.mjs [folder for pictures]     Needs playwright (src/films).
import playwright from "../films/node_modules/playwright/index.js";
import http from "node:http"; import { readFile, readdirSync, existsSync } from "node:fs"; import { fileURLToPath } from "node:url"; import { extname } from "node:path"; import { homedir } from "node:os";
import { EXERCISES } from "../../docs/shell/exercises.js";
const site = fileURLToPath(new URL("../../docs", import.meta.url)), pictures = process.argv[2], only = process.argv[3];
const types = { ".js": "text/javascript", ".html": "text/html", ".css": "text/css", ".webp": "image/webp", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png" };
const server = http.createServer((q, r) => readFile(site + decodeURIComponent(q.url.split("?")[0]).replace(/\/$/, "/index.html"), (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": types[extname(q.url.split("?")[0])] || "" }); r.end(b); })).listen(0, "127.0.0.1");
await new Promise(ok => server.on("listening", ok));
const base = `http://127.0.0.1:${server.address().port}/`;
let bad = 0, count = 0; const check = (ok, what) => { count++; if (!ok) { bad++; console.log("FAIL", what); } };
const cache = homedir() + "/.cache/ms-playwright/", found = (start, file) => readdirSync(cache).filter(d => d.startsWith(start)).map(d => cache + d + file).findLast(existsSync);

for (const [name, engine, executablePath] of [["chromium", playwright.chromium, found("chromium-", "/chrome-linux64/chrome")], ["firefox", playwright.firefox, found("firefox-", "/firefox/firefox")]]) {
  if (only && only !== name) continue;
  const browser = await engine.launch({ executablePath });
  const open = async (page, size, more = {}) => {
    const context = await browser.newContext({ viewport: size, ...more }), p = await context.newPage();
    p.on("pageerror", e => check(false, `${name} ${page}: ${e.message}`)); p.on("response", r => r.status() >= 400 && check(false, `${name}: ${r.status()} ${r.url()}`));
    await p.addInitScript(() => { localStorage.opened = 1; }); await p.goto(base + page);
    p.idle = () => p.waitForFunction(() => document.querySelector(".sh-in .prompt")?.textContent, null, { timeout: 40000 });
    p.line = async l => { await p.fill(".sh-in textarea", l); await p.press(".sh-in textarea", "Enter"); await p.waitForTimeout(30); await p.idle(); };
    p.out = () => p.evaluate(() => document.querySelector(".sh-out").innerText);
    p.pic = async n => pictures && p.screenshot({ path: `${pictures}/${name}-${n}.png` });
    p.wide = async n => check(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${name} ${n}: the page is wider than the screen`);
    return p;
  };

  // the drawer in a lesson
  let p = await open("linux.html#enter", { width: 1366, height: 768 });
  const t = Date.now(); await p.click("#enter [data-try]"); await p.idle(); console.log(name, "awake after", Date.now() - t, "ms");
  await p.waitForTimeout(500); await p.pic("try"); await p.wide("try");
  check((await p.locator(".say li").count()) === 4, `${name}: the four lines of the example are offered`);
  await p.click(".say button"); await p.keyboard.press("Enter"); await p.idle(); check(/\nstudent/.test(await p.out()), `${name}: a tapped line runs`);
  await p.line("cd col"); check(/No such file/.test(await p.out()), `${name}: errors show`);
  await p.fill(".sh-in textarea", "cat college/ti"); await p.press(".sh-in textarea", "Tab"); await p.waitForTimeout(200);
  check(await p.inputValue(".sh-in textarea") === "cat college/timetable.txt ", `${name}: Tab finishes a name, not ${await p.inputValue(".sh-in textarea")}`);
  await p.keyboard.press("Enter"); await p.idle(); check(/Programming/.test(await p.out()), `${name}: cat reads it`);
  await p.press(".sh-in textarea", "ArrowUp"); check(/timetable/.test(await p.inputValue(".sh-in textarea")), `${name}: the arrow brings the last line back`);
  await p.line("for i in 1 2; do"); check(await p.textContent(".sh-in .prompt") === "> ", `${name}: an open loop asks for more`);
  await p.line("echo nr $i; done"); check(/nr 1\nnr 2/.test(await p.out()), `${name}: and then runs`);
  await p.line("echo one\necho two"); check(/one\n[^\n]*echo two\ntwo/.test(await p.out()), `${name}: pasted lines run one by one`);
  await p.line("cat session/03-reading/b/wifi.txt"); check(/Wi-Fi password: \*{8}$/m.test(await p.out()), `${name}: stars over the password`);
  await p.line("echo '<img src=x onerror=alert(1)>'"); check(!await p.locator(".sh-out img").count() && /<img src=x/.test(await p.out()), `${name}: a file can't put HTML on the page`);
  // less and nano
  await p.line("less session/04-long-files/a/visitors.log").catch(() => {});
  await p.waitForSelector(".sh-page pre"); await p.keyboard.press("/"); await p.keyboard.type("librarian"); await p.keyboard.press("Enter"); await p.waitForTimeout(150);
  check(await p.locator(".sh-page .hit").count() === 1 && await p.evaluate(() => document.querySelector(".sh-page pre").scrollTop > 0), `${name}: less searches`); await p.pic("less");
  await p.keyboard.press("q"); await p.idle(); check(!await p.locator(".sh-page").count(), `${name}: q leaves less`);
  await p.fill(".sh-in textarea", "nano mine.txt"); await p.keyboard.press("Enter"); await p.waitForSelector(".sh-page textarea"); await p.keyboard.type("my words"); await p.keyboard.press("Control+s"); await p.waitForTimeout(200); await p.keyboard.press("Escape"); await p.idle();
  await p.line("cat mine.txt"); check(/\nmy words/.test(await p.out()), `${name}: nano writes a file`);
  // things that never end
  await p.line("while true; do echo again; done"); check(/never ends/.test(await p.out()), `${name}: an endless loop is stopped`);
  await p.fill(".sh-in textarea", "sleep 500"); await p.keyboard.press("Enter"); await p.waitForTimeout(400); await p.keyboard.press("Control+c"); await p.idle(); check(/Stopped/.test(await p.out()), `${name}: Ctrl+C`);
  await p.line("echo alive"); check(/alive\n?$/.test((await p.out()).trim()), `${name}: and the shell goes on`);
  // memory
  await p.waitForTimeout(100); await p.goto(base + "codes.html"); await p.click("[data-station]"); await p.idle(); await p.line("cat ~/mine.txt"); check(/my words/.test(await p.out()), `${name}: files are still there on another page`);
  // no keyboard trap, and closing gives the focus back
  await p.press(".sh-in textarea", "Escape"); check(await p.evaluate(() => document.activeElement.textContent) === "Close", `${name}: Escape leads out`); await p.keyboard.press("Enter"); await p.waitForTimeout(500);
  check(await p.evaluate(() => !document.querySelector(".sh.up") && document.activeElement.hasAttribute("data-station")), `${name}: closed, and back where it was opened`);
  await p.context().close();

  // every exercise by hand, on its own page
  p = await open("terminal.html", { width: 1440, height: 900 }); await p.idle(); await p.waitForTimeout(300); await p.pic("page"); await p.wide("terminal.html");
  await p.click(".sh-task .btn"); await p.idle();
  for (const [i, e] of EXERCISES.entries()) {
    check(await p.waitForFunction(t => document.querySelector(".sh-task h2").textContent === t, e.title, { timeout: 5000 }).catch(() => false), `${name}: ${e.id} comes next`); await p.idle();
    if (i === 14) { await p.click('[data-do="hint"]'); await p.click('[data-do="hint"]'); await p.click('[data-do="way"]'); await p.pic("exercise"); }
    for (const l of e.way) await p.line(l);
    check(await p.locator(".sh-task .well").count() === 1, `${name}: ${e.id} is seen as solved`); if (i === 14) await p.pic("solved");
    await p.press(".sh-in textarea", "Enter"); await p.waitForTimeout(60); await p.idle();
  }
  check(await p.locator(".panes .lit").count() === EXERCISES.length && /All solved/.test(await p.textContent(".sh-task")), `${name}: the whole window is lit`); await p.pic("all");
  await p.context().close();

  // a phone
  p = await open("linux.html#finding", { width: 390, height: 780 }, name === "chromium" ? { hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : {}); await p.click('[data-station="finding"]'); await p.idle(); await p.waitForTimeout(400);
  await p.line("ls"); check(/shelf-1 +shelf-/.test(await p.out()), `${name}: ls stands in columns`); await p.pic("phone"); await p.wide("phone"); await p.context().close();
  p = await open("terminal.html#fail", { width: 820, height: 1100 }); await p.idle(); await p.waitForTimeout(300); check(await p.textContent(".sh-task h2") === "Bad news", `${name}: an address can name an exercise`); await p.pic("tablet"); await p.wide("tablet"); await p.context().close();
  await browser.close();
}
server.close(); console.log(`${count} checks, ${bad} wrong`); process.exit(bad ? 1 : 0);
