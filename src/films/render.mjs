// node render.mjs Kitchen            -> out/Kitchen.mp4 and out/Kitchen.webp
// node render.mjs Kitchen 3,8.5,20   -> out/look/Kitchen.png, those moments side by side
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { spawn, execFileSync } from "node:child_process"; import { chromium } from "playwright";
const here = import.meta.dirname, root = path.resolve(here, "../..");
const FPS = 30, N = +(process.env.N || 32), [name, list] = process.argv.slice(2), out = path.join(here, "out"); fs.mkdirSync(out + "/look", { recursive: true });
const folders = { "/three/": here + "/node_modules/three/", "/fonts/": root + "/docs/fonts/", "/photos/": root + "/src/photos/film/" }, types = { ".js": "text/javascript", ".html": "text/html", ".json": "application/json", ".woff2": "font/woff2", ".jpg": "image/jpeg" };
const server = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split("?")[0]), f = Object.keys(folders).find(k => u.startsWith(k)), p = f ? folders[f] + u.slice(f.length) : here + u; fs.readFile(p, (e, b) => { r.writeHead(e ? 404 : 200, { "content-type": types[path.extname(p)] || "" }); r.end(b); }); }).listen(0, "127.0.0.1");
await new Promise(ok => server.on("listening", ok));
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined, args: ["--headless=new", "--use-angle=vulkan", "--ignore-gpu-blocklist", "--enable-gpu"] }), page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
let bad = ""; page.on("pageerror", e => { bad += e.stack + "\n"; }); page.on("console", m => { if (["error", "warning"].includes(m.type()) && !/GPU stall|favicon/.test(m.text() + m.location().url)) bad += m.text().slice(0, 1500) + "\n"; });
await page.goto(`http://127.0.0.1:${server.address().port}/film.html?film=${name}`);
await page.waitForFunction(() => window.ready, null, { timeout: 60000 }).catch(() => { console.log(bad || "the film never got ready"); process.exit(1); });
const cdp = await page.context().newCDPSession(page), shot = async (t, format = "jpeg") => { await page.evaluate(([t, n]) => window.show(t, n), [t, N]); return Buffer.from((await cdp.send("Page.captureScreenshot", { format, quality: 96, optimizeForSpeed: true })).data, "base64"); };
const long = await page.evaluate(() => window.long), poster = await page.evaluate(() => window.poster), started = Date.now();
if (list) {
  const at = list === "all" ? [...Array(12)].map((_, i) => long * (i + .6) / 12) : list.split(",").map(Number), dir = fs.mkdtempSync(out + "/look/t");
  for (const [i, t] of at.entries()) fs.writeFileSync(`${dir}/${String(i).padStart(2, "0")}.jpg`, await shot(t));
  const cols = at.length > 6 || at.length === 3 ? 3 : at.length > 1 ? 2 : 1; execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${dir}/%02d.jpg`, "-vf", `scale=${1920 / cols}:-1:flags=lanczos,tile=${cols}x${Math.ceil(at.length / cols)}:padding=4`, "-frames:v", "1", `${out}/look/${name}.png`]); fs.rmSync(dir, { recursive: true });
  console.log(name, long.toFixed(1) + " s,", await page.evaluate(() => window.gpu), ((Date.now() - started) / at.length | 0) + " ms a picture");
} else {
  const film = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", FPS, "-c:v", "mjpeg", "-i", "-", "-i", `${out}/voice/${name}.wav`, "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-tune", "animation", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "112k", "-ac", "1", "-movflags", "+faststart", "-shortest", `${out}/${name}.mp4`], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise(ok => film.on("close", ok));
  for (let f = 0; f < Math.floor(long * FPS); f++) if (!film.stdin.write(await shot(f / FPS))) await new Promise(ok => film.stdin.once("drain", ok));
  film.stdin.end(); if (await done) process.exit(1);
  fs.writeFileSync(`${out}/${name}.png`, await shot(poster, "png")); execFileSync("ffmpeg", ["-v", "error", "-y", "-i", `${out}/${name}.png`, "-c:v", "libwebp", "-quality", "84", `${out}/${name}.webp`]); fs.rmSync(`${out}/${name}.png`);
  console.log(name, long.toFixed(1) + " s of film in", ((Date.now() - started) / 1000 | 0) + " s,", (fs.statSync(`${out}/${name}.mp4`).size / 1e6).toFixed(1) + " MB");
}
await browser.close(); server.close(); if (bad) { console.log(bad); process.exit(1); }
