// The models on the table. Every one stands on its own bottom centre, faces the camera (+z) and is a THREE.Group or Mesh.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { C, scene, to, every, aniso, ease, onScreen } from "./stage.js";

const PX = 220;                                             // canvas pixels per unit of the table
const FONT = { sign: "700 {}px Sign", text: "600 {}px Text", mono: "600 {}px Mono" };
export const font = (kind, px) => FONT[kind].replace("{}", px);

/* ---------- surfaces ---------- */
const made = new Map();
export function mat(color, o = {}) {                        // same look, same material; own: true gives one that can change by itself
  const key = JSON.stringify([color, o]);
  if (!o.own && made.has(key)) return made.get(key);
  const m = new THREE.MeshPhysicalMaterial({ color, roughness: o.rough ?? .5, metalness: o.metal ?? 0, clearcoat: o.coat ?? 0, clearcoatRoughness: .18, emissive: o.glow ? color : "#000", emissiveIntensity: o.glow ?? 0, transparent: o.alpha !== undefined, opacity: o.alpha ?? 1 });
  if (!o.own) made.set(key, m);
  return m;
}
export const enamel = (c, o) => mat(c, { rough: .38, coat: .7, ...o });
export const metal = (c = C.steel, o) => mat(c, { rough: .42, metal: .9, ...o });
export const hot = (c, k = 2.2, own = false) => mat(c, { glow: k, own });
export const put = (o, x = 0, y = 0, z = 0, parent = scene) => { o.position.set(x, y, z); parent.add(o); return o; };
export const group = (...kids) => { const g = new THREE.Group(); kids.length && g.add(...kids); return g; };
export function solid(geometry, material, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(geometry, typeof material === "string" ? enamel(material) : material); m.castShadow = m.receiveShadow = true; m.position.set(x, y, z); return m; }
const geo = new Map(), once = (key, make) => { if (!geo.has(key)) geo.set(key, make()); return geo.get(key); };
export const box = (w, h, d, material, r = .06, x, y, z) => solid(once(["b", w, h, d, r].join(), () => new RoundedBoxGeometry(w, h, d, 4, Math.min(r, w / 2.01, h / 2.01, d / 2.01)).translate(0, h / 2, 0)), material, x, y, z);
export const turned = (points, material, x, y, z) => solid(once("l" + points.join(), () => new THREE.LatheGeometry(points.map(p => new THREE.Vector2(...p)), 48)), material, x, y, z);   // turned on a lathe: [radius, height], ...
export const rod = (r, h, material, x, y, z) => turned([[0, 0], [r - Math.min(.03, r / 3), 0], [r, Math.min(.03, h / 3)], [r, h - Math.min(.03, h / 3)], [r - Math.min(.03, r / 3), h], [0, h]], material, x, y, z);
export const ball = (r, material, x, y, z) => solid(once("s" + r, () => new THREE.SphereGeometry(r, 40, 28)), material, x, y, z);
export const ring = (r, thick, material, x, y, z) => solid(once(["t", r, thick].join(), () => new THREE.TorusGeometry(r, thick, 16, 64)), material, x, y, z);
export function shape(draw, depth, material, x, y, z) { const s = new THREE.Shape(); draw(s); return solid(new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelSize: .025, bevelThickness: .025, bevelSegments: 3, curveSegments: 24 }), material, x, y, z); }

/* ---------- pictures and words ---------- */
export function canvas(w, h, draw, px = PX) {
  const c = document.createElement("canvas"); c.width = Math.round(w * px); c.height = Math.round(h * px);
  const g = c.getContext("2d"); g.scale(px, px); draw?.(g, w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; t.g = g; return t;
}
const ruler = document.createElement("canvas").getContext("2d");
export function wide(str, h, kind = "sign") { ruler.font = font(kind, 100); return ruler.measureText(str).width / 100 * h; }
// Words printed on something. h is the size of the letters in table units, glow > 0 lets them shine.
export function words(str, h = .5, color = C.bone, o = {}) {
  const rows = String(str).split("\n"), kind = o.kind || "sign", w = Math.max(...rows.map(r => wide(r, h, kind))) + h * .3, lh = h * (o.lead || 1.15), tall = rows.length * lh + h * .2;
  const t = canvas(w, tall, g => { g.font = font(kind, 100); g.fillStyle = "#fff"; g.textBaseline = "alphabetic"; rows.forEach((r, i) => { g.save(); const rw = wide(r, h, kind); g.translate(o.align === "left" ? h * .15 : o.align === "right" ? w - rw - h * .15 : (w - rw) / 2, h * .1 + lh * i + h * .86); g.scale(h / 100, h / 100); g.fillText(r, 0, 0); g.restore(); }); }, Math.min(PX, 2000 / w));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, tall), o.glow ? new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(color).multiplyScalar(o.glow), transparent: true, depthWrite: false }) : new THREE.MeshStandardMaterial({ map: t, color, roughness: .6, transparent: true, depthWrite: false, emissive: color, emissiveMap: t, emissiveIntensity: o.lit ?? .28 }));
  m.w = w; m.h = tall; m.renderOrder = 2;
  if (o.align === "left") m.geometry.translate(w / 2 - h * .15, 0, 0);
  if (o.align === "right") m.geometry.translate(-w / 2 + h * .15, 0, 0);
  return m;
}
// A small station sign on two posts
export function sign(str, color = C.bone, h = .42, o = {}) {
  const w = Math.max(...String(str).split("\n").map(r => wide(r, h))) + h * 1.1, rows = String(str).split("\n").length, tall = h * (1.15 * rows + .5), up = o.up ?? .35;
  const g = group(box(w, tall, .12, enamel(color), .07, 0, up)), t = words(str, h, o.ink || C.night, { lit: 0 }); t.position.set(0, up + tall / 2, .064); g.add(t);
  if (up) for (const s of [-1, 1]) g.add(rod(.035, up + .05, metal(), s * w * .32, 0, -.02));
  g.w = w; g.tall = up + tall; return g;
}
// A board that a program can write on: paint(g, w, h, t) draws one state; it is painted again only when key(t) changes
export function panel(w, h, paint, o = {}) {
  const map = canvas(w, h, null, o.px || Math.min(PX, 1900 / w)), k = o.glow ?? 1, m = new THREE.MeshBasicMaterial({ map, color: new THREE.Color(k, k, k), toneMapped: false });
  const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); let was;
  every(t => { const now = o.key ? o.key(t) : 0; if (now === was) return; was = now; map.g.clearRect(0, 0, w, h); paint(map.g, w, h, t, now); map.needsUpdate = true; });
  face.w = w; face.h = h; return face;
}
export const write = (g, str, x, y, h, color = C.bone, kind = "mono", align = "left") => { g.save(); g.translate(x, y); g.scale(h / 100, h / 100); g.font = font(kind, 100); g.fillStyle = color; g.textAlign = align; g.fillText(str, 0, 0); g.restore(); return wide(str, h, kind); };

/* ---------- screens ---------- */
const frame = (w, h, d, material, r) => box(w, h, d, material, r);
// rows: [time, text, colour, typed?] in order; the last ones that fit are shown
export function terminal(w, h, rows, o = {}) {
  const lh = o.size || .34, fit = Math.floor((h - .3) / (lh * 1.45)), shown = t => rows.filter(r => t >= r[0]);
  return panel(w, h, (g, W, H, t) => {
    g.fillStyle = o.back || "#0d1813"; g.fillRect(0, 0, W, H);
    const now = shown(t), from = Math.max(0, now.length - fit);
    now.slice(from).forEach(([at, text, color, typed], i) => {
      const s = typed ? text.slice(0, Math.max(typed === true ? 0 : typed, Math.floor((t - at) * 17))) : text, y = .22 + lh * .85 + i * lh * 1.45, x = .25;
      write(g, s, x, y, lh, color || C.bone);
      if (i === now.length - from - 1 && Math.floor(t * 2) % 2 === 0) { g.fillStyle = C.sun; g.fillRect(x + wide(s, lh, "mono") + .05, y - lh * .78, lh * .5, lh); }
    });
  }, { key: t => Math.floor(t * 2) + "|" + shown(t).length + "|" + shown(t).slice(-2).map(r => r[3] ? Math.min(r[1].length, Math.floor((t - r[0]) * 17)) : 0).join(), glow: 1.25, ...o });
}
export function monitor(face, o = {}) {                     // face: a panel, words, or nothing
  const w = (face?.w || o.w) + .3, h = (face?.h || o.h) + .3, g = group(), body = group(frame(w, h, .26, enamel(o.color || C.plum), .1), box(w - .2, h - .2, .02, mat("#070f0b", { rough: .25 }), .01, 0, .1, .125));
  if (face) { face.position.set(0, h / 2, .142); body.add(face); }
  const lift = o.lift ?? .55; body.position.y = lift; body.rotation.x = o.tilt ?? -.06; g.add(body);
  if (lift) g.add(rod(.12, lift + .3, metal(), 0, 0, -.1), rod(.7, .08, metal(), 0, 0, -.05)); g.body = body; g.tall = lift + h; return g;
}
export function laptop(face, o = {}) {
  const w = (face?.w || 3) + .24, h = (face?.h || 2) + .24, g = group(box(w, .13, w * .64, metal(o.color || "#a2b0a9", { rough: .42 }), .06, 0, 0, w * .32));
  const n = 12, rows = 4, keys = new THREE.InstancedMesh(once("lk" + w, () => new RoundedBoxGeometry(w * .9 / n * .84, .05, w * .3 / rows * .8, 2, .02)), mat("#1d2a24", { rough: .6 }), n * rows), m = new THREE.Matrix4();
  for (let i = 0; i < n * rows; i++) keys.setMatrixAt(i, m.makeTranslation((i % n - (n - 1) / 2) * w * .9 / n, .14, w * .12 + (Math.floor(i / n)) * w * .3 / rows)); keys.receiveShadow = true; g.add(keys, box(w * .3, .01, w * .14, mat("#88968f", { rough: .35, metal: .6 }), .005, 0, .128, w * .54));
  const lid = group(box(w, h, .09, metal(o.color || "#a2b0a9", { rough: .42 }), .05), box(w - .08, h - .08, .01, mat("#070f0b", { rough: .2 }), .004, 0, .04, .045)); if (face) { face.position.set(0, h / 2, .056); lid.add(face); }
  lid.position.set(0, .1, .02); lid.rotation.x = o.open ?? -.2; g.add(lid); g.lid = lid; g.tall = h; return g;
}
export function phone(face, o = {}) { const w = (face?.w || 1.2) + .16, h = (face?.h || 2.3) + .2, g = group(box(w, h, .14, metal(o.color || "#2e4038", { rough: .35 }), .12), box(w - .08, h - .08, .01, mat("#070f0b", { rough: .2 }), .004, 0, .04, .07)); if (face) { face.position.set(0, h / 2, .08); g.add(face); } g.tall = h; return g; }
export function rack(units = 6, o = {}) {                   // a server cabinet, with lamps that live
  const w = o.w || 1.7, d = o.d || 1.5, uh = .44, h = units * uh + .3, g = group(box(w, h, d, mat(o.color || "#192620", { rough: .45, metal: .3 }), .07));
  const colors = [C.mint, C.sun, o.lamp || C.linux];
  for (let u = 0; u < units; u++) {
    g.add(box(w - .22, uh - .08, .08, metal("#3f534a", { rough: .45 }), .03, 0, .17 + u * uh, d / 2));
    for (let k = 0; k < 7; k++) g.add(box(.05, uh * .42, .02, mat("#0c1410"), .008, -.02 + k * .1, .17 + u * uh + .09, d / 2 + .035));
    for (let k = 0; k < 3; k++) { const l = hot(colors[(u + k) % 3], 2.4, true); g.add(solid(once("led", () => new THREE.SphereGeometry(.036, 12, 8)), l, -w / 2 + .26 + k * .13, .17 + u * uh + .18, d / 2 + .045)); const f = 1.3 + (u * 7 + k * 3) % 5 * .7, ph = u * 1.7 + k * 2.1; every(t => { l.emissiveIntensity = (g.dead ?? 0) > .5 ? 0 : k ? 1.4 + 1.8 * (Math.sin(t * f * 3 + ph) > 0) : 2.6; }); }
  }
  g.tall = h; g.w = w; return g;
}

/* ---------- letters that flip like the board in a station ---------- */
const glyphs = new Map();
function glyph(ch, w, h, color, back) {
  const key = [ch, w, h, color, back].join("|");
  if (!glyphs.has(key)) glyphs.set(key, canvas(w, h, g => {
    g.fillStyle = back; g.fillRect(0, 0, w, h); const s = [...ch].length > 1 ? Math.min(h * .7, w * 1.5 / [...ch].length) : h * .74; write(g, ch === " " ? "" : ch, w / 2, h / 2 + s * .35, s, color, "mono", "center");
    g.fillStyle = "rgba(0,0,0,.6)"; g.fillRect(0, h / 2 - .012, w, .024);
  }, 200));
  return glyphs.get(key);
}
const halves = (w, h, top) => once(["half", w, h, top].join(), () => { const p = new THREE.PlaneGeometry(w, h / 2), uv = p.attributes.uv; for (let i = 0; i < 4; i++) uv.setY(i, uv.getY(i) / 2 + (top ? .5 : 0)); p.translate(0, top ? h / 4 : -h / 4, 0); return p; });
const card = map => new THREE.MeshStandardMaterial({ map, roughness: .5, emissive: "#fff", emissiveMap: map, emissiveIntensity: .32 });
// tile.flip(time, "x", {color, turns}) turns it to a new letter
export function tile(ch, o = {}) {
  const w = o.w || .8, h = o.h || 1.1, back = o.back || "#1f3229", g = group(box(w + .08, h + .1, .2, mat(o.body || "#0e1914", { rough: .4 }), .05, 0, 0, -.06)), base = o.color || C.bone;
  const inner = group(); inner.position.set(0, h / 2 + .05, .045); g.add(inner);
  const mk = (top, z) => { const m = new THREE.Mesh(halves(w, h, top), card(glyph(ch, w, h, base, back))); m.position.z = z; m.receiveShadow = true; inner.add(m); return m; };
  const T = mk(true, 0), B = mk(false, 0), F = mk(true, .006), K = mk(false, .004); F.castShadow = true; K.rotation.x = Math.PI; const leaf = group(F, K); K.position.z = -.002; inner.add(leaf);
  const keys = [[-1, ch, base, 0, back]], set = (m, c) => { const x = glyph(c[0], w, h, c[1], c[2]); if (m.material.map !== x) { m.material.map = m.material.emissiveMap = x; m.material.needsUpdate = false; } };
  const letters = o.letters || "abcdefghijklmnopqrstuvwxyz";
  g.flip = (at, to, p = {}) => { keys.push([at, to, p.color || base, p.turns || 1, p.back || back, p.each || .13]); keys.sort((a, b) => a[0] - b[0]); return g; };
  every(t => {
    let i = keys.length - 1; while (t < keys[i][0]) i--;
    const [at, to, color, turns, bk, each] = keys[i], from = keys[Math.max(0, i - 1)], x = turns ? (t - at) / each : 9, k = Math.floor(x), f = x - k;
    const nth = n => n <= 0 ? [from[1], from[2], from[4]] : n >= turns ? [to, color, bk] : [letters[(n * 7 + Math.floor(at * 60) + (o.seed || 0) * 5) % letters.length], color, bk];
    if (k >= turns) { set(T, nth(turns)); set(B, nth(turns)); set(F, nth(turns)); F.visible = K.visible = false; return; }
    set(T, nth(k + 1)); set(B, nth(k)); set(F, nth(k)); set(K, nth(k + 1)); leaf.rotation.x = f * Math.PI; F.visible = f < .5; K.visible = f >= .5;
  });
  g.w = w + .08; g.tall = h + .1; return g;
}
export function board(str, o = {}) {                         // a row of tiles; board.say(time, "new words", {color, turns, step})
  const n = o.n || [...str].length, gap = o.gap ?? .06, g = group(), tiles = [...Array(n)].map((_, i) => tile([...str][i] || " ", { ...o, seed: i })), step = tiles[0].w + gap;
  tiles.forEach((t, i) => put(t, (i - (n - 1) / 2) * step, 0, 0, g)); g.tiles = tiles; g.step = step; g.w = n * step;
  g.say = (at, s, p = {}) => { tiles.forEach((t, i) => t.flip(at + i * (p.step ?? .05), [...s][i] || " ", p)); return g; };
  return g;
}

/* ---------- things ---------- */
export function person(color = C.bone, o = {}) {
  const m = enamel(color, { rough: .45, coat: .35 }), g = group(turned([[0, 0], [.34, 0], [.38, .04], [.37, .12], [.27, .5], [.21, .86], [.19, .95], [.13, 1.02], [0, 1.03]], m), ball(.235, o.head || m, 0, 1.23, 0));
  if (o.hat === "cook") g.add(turned([[0, 0], [.2, 0], [.21, .16], [.29, .27], [.3, .38], [.22, .47], [0, .5]], mat(C.bone, { rough: .7 }), 0, 1.38, 0));
  if (o.hat === "cap") g.add(turned([[0, 0], [.27, 0], [.26, .1], [.16, .2], [0, .23]], enamel(o.cap || C.ember), 0, 1.32, 0), box(.3, .04, .24, enamel(o.cap || C.ember), .02, 0, 1.33, .24));
  if (o.hat === "crown") { g.add(turned([[.19, 0], [.23, .02], [.24, .12], [.2, .12], [.19, 0]], metal(C.brass), 0, 1.36, 0)); for (let i = 0; i < 7; i++) g.add(turned([[0, 0], [.045, 0], [0, .17]], metal(C.brass), Math.sin(i * .898) * .215, 1.46, Math.cos(i * .898) * .215)); }
  g.tall = 1.5; return g;
}
export function paper(w, h, draw, o = {}) {
  const g = group(box(w, h, .04, mat(o.color || "#f0e4d2", { rough: .85 }), .015)), t = canvas(w, h, (c, W, H) => { c.fillStyle = o.color || "#f0e4d2"; c.fillRect(0, 0, W, H); draw?.(c, W, H); }, Math.min(PX, 1600 / Math.max(w, h)));
  const f = new THREE.Mesh(new THREE.PlaneGeometry(w - .02, h - .02), new THREE.MeshStandardMaterial({ map: t, roughness: .85, emissive: "#fff", emissiveMap: t, emissiveIntensity: .12 })); f.position.set(0, h / 2, .023); f.receiveShadow = true; g.add(f); g.tall = h; g.w = w; return g;
}
export const scribble = (g, w, y0, y1, step = .2, color = "#7d8a84", seed = 3) => { g.fillStyle = color; let s = seed; for (let y = y0; y < y1; y += step) { s = s * 16807 % 2147483647; g.fillRect(.18, y, (w - .36) * (.55 + s % 45 / 100), step * .3); } };
export const files = {};                                     // pictures loaded before the film starts
export const loadPicture = name => new Promise((ok, no) => { const i = new Image(); i.onload = () => { files[name] = i; ok(); }; i.onerror = () => no(new Error("no picture " + name)); i.src = `/photos/${name}.jpg`; });
export function photo(name, h = 2.6, o = {}) {              // a real photograph in a frame, never changed
  const i = files[name], w = h * i.width / i.height, g = group(box(w + .24, h + .24, .12, mat(C.bone, { rough: .55 }), .03)), t = new THREE.Texture(i); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; t.needsUpdate = true;
  const f = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(.92, .9, .88) })); f.position.set(0, h / 2 + .12, .064); g.add(f);
  const inner = group(...g.children); inner.rotation.x = o.lean ?? -.09; const all = group(inner, box(.5, .5, .06, metal(), .02, 0, 0, -.28)); all.w = w + .24; all.tall = h + .24; return all;
}
export function envelope(w = 1.3, color = C.bone) { const h = w * .64, g = group(box(w, h, .08, mat(color, { rough: .75 }), .025)), m = mat("#778780", { rough: .8 }); for (const s of [-1, 1]) { const b = box(w * .6, .022, .012, m, .004, s * w * .243, h * .68, .044); b.rotation.z = s * .56; g.add(b); } g.tall = h; g.w = w; return g; }
export function padlock(color = C.sun) { const g = group(box(.9, .75, .34, enamel(color), .1), rod(.09, .02, mat(C.night), 0, 0, 0)), s = solid(new THREE.TorusGeometry(.28, .07, 14, 40, Math.PI), metal(), 0, .95, 0); g.children[1].rotation.x = Math.PI / 2; g.children[1].position.set(0, .4, .165); const shackle = group(s, rod(.07, .4, metal(), -.28, .56, 0), rod(.07, .4, metal(), .28, .56, 0)); g.add(shackle); g.shackle = shackle; g.tall = 1.3; return g; }
export function keyThing(color = C.brass) { const m = metal(color), g = group(solid(new THREE.TorusGeometry(.3, .08, 14, 40), m, 0, .38, 0)); const r = rod(.065, 1.2, m, .3, .38, 0); r.rotation.z = -Math.PI / 2; g.add(r, box(.1, .26, .09, m, .02, 1.2, .14), box(.1, .2, .09, m, .02, 1.4, .2)); return g; }
export function usb(color = C.codes) { const g = group(box(.95, .24, .42, enamel(color), .07), box(.36, .17, .3, metal("#ccd4d0"), .02, .62, .035)); return g; }
export function floppy(color = "#2b2f55") { const g = group(box(2, 2, .1, mat(color, { rough: .5 }), .06), box(1.5, .95, .02, mat("#efe6da", { rough: .8 }), .01, 0, .08, .05), box(1, .62, .03, metal("#c6ceca"), .02, .08, 1.36, .05), box(.24, .44, .02, mat("#15162a"), .01, .32, 1.45, .068)); g.tall = 2; return g; }
export function disk(o = {}) {                               // an open hard disk; its plate spins
  const g = group(box(2.7, .3, 2, metal("#4f655b", { rough: .4 }), .1)), plate = group(rod(.86, .05, metal("#e1e8e5", { rough: .12 })), rod(.2, .09, metal("#86938d"))); put(plate, -.3, .3, 0, g);
  const arm = group(box(1.05, .05, .14, metal("#d5deda"), .02, -.5, .1), rod(.17, .16, metal("#86938d"))); put(arm, 1.02, .3, .62, g); g.plate = plate; g.arm = arm; every(t => { arm.rotation.y = -.28 + (g.busy ?? 1) * .13 * Math.sin(t * 5) * Math.sin(t * 1.7); }); g.tall = .4; return g;
}
export function barrel() { const g = group(turned([[0, 0], [.52, 0], [.6, .35], [.62, .65], [.6, .95], [.52, 1.3], [.46, 1.3], [.45, 1.24], [0, 1.24]], mat("#7a4a2a", { rough: .7 }))); for (const [y, r] of [[.18, .575], [.48, .625], [.82, .625], [1.12, .575]]) { const b = solid(once("hoop" + r, () => new THREE.TorusGeometry(r, .035, 10, 56)), metal("#66726c"), 0, y, 0); b.rotation.x = Math.PI / 2; g.add(b); } g.tall = 1.3; return g; }
export function house(color = C.bone, o = {}) {
  const w = o.w || 1.5, h = o.h || 1.05, d = o.d || 1.2, g = group(box(w, h, d, mat(color, { rough: .7 }), .04)), roof = shape(s => { s.moveTo(-w / 2 - .12, 0); s.lineTo(w / 2 + .12, 0); s.lineTo(0, w * .42); s.closePath(); }, d + .2, enamel(o.roof || C.ember, { coat: .2 }), 0, h - .01, -d / 2 - .1); g.add(roof);
  g.add(box(.3, .56, .03, mat("#26372f"), .02, w * .22, 0, d / 2)); for (const x of [-w * .25, ...(o.wins || [])]) g.add(box(.34, .34, .03, hot(C.sun, 1.8), .02, x, h * .42, d / 2)); g.tall = h + w * .42; return g;
}
export function tower() { const m = mat(C.bone, { rough: .7 }), g = group(turned([[0, 0], [.5, 0], [.5, .1], [.4, .15], [.34, 2.1], [.46, 2.2], [.46, 2.45], [0, 2.45]], m), turned([[0, 0], [.56, 0], [.1, .85], [0, .9]], enamel(C.ember, { coat: .2 }), 0, 2.45, 0), box(.16, .3, .04, hot(C.sun, 2), .02, 0, 1.5, .35)); g.tall = 3.3; return g; }
export function mill() { const g = group(turned([[0, 0], [.62, 0], [.6, .1], [.42, 1.5], [0, 1.5]], mat(C.bone, { rough: .7 })), turned([[0, 0], [.47, 0], [.3, .35], [0, .5]], enamel(C.web, { coat: .2 }), 0, 1.5, 0)), sails = group(rod(.07, .3, metal(), 0, 0, 0)); sails.children[0].rotation.x = Math.PI / 2; for (let i = 0; i < 4; i++) { const s = group(box(.05, 1.15, .04, metal(), .015), box(.26, .9, .02, mat("#e9dccb", { rough: .8 }), .008, .13, .22)); s.rotation.z = i * Math.PI / 2; sails.add(s); } put(sails, 0, 1.6, .55, g); every(t => { sails.rotation.z = t * .7; }); g.tall = 2.8; return g; }
export function bridge() { const m = mat("#9a6fa6", { rough: .6 }), g = group(), s = shape(p => { p.moveTo(-1.25, 0); p.lineTo(-1.25, .7); p.quadraticCurveTo(0, 1.15, 1.25, .7); p.lineTo(1.25, 0); p.lineTo(.85, 0); p.absarc(.45, 0, .38, 0, Math.PI); p.lineTo(-.07, 0); p.absarc(-.45, 0, .38, 0, Math.PI); p.closePath(); }, .7, m, 0, 0, -.35); g.add(s); for (let i = 0; i < 7; i++) g.add(rod(.03, .3, metal(), -1.05 + i * .35, .7 + .2 * (1 - ((i - 3) / 3) ** 2), .32)); g.tall = 1.2; return g; }
export function clock(h, m, color = C.bone, r = .8) {        // clock.at holds hours; the hands follow it
  const g = group(), f = turned([[0, 0], [r, 0], [r + .08, .05], [r + .08, .16], [r, .2], [r - .04, .16], [0, .16]], enamel(color, { coat: .4 })), hand = (l, w, c) => { const p = group(box(w, l, .03, mat(c), .012, 0, -.08, 0)); p.position.set(0, r + .08, .2); return p; };
  f.rotation.x = Math.PI / 2; f.position.y = r + .08; g.add(f); for (let i = 0; i < 12; i++) { const t = box(i % 3 ? .035 : .06, i % 3 ? .09 : .16, .02, mat(C.night), .006, 0, r - (i % 3 ? .13 : .2), 0), p = group(t); p.position.set(0, r + .08, .165); p.rotation.z = -i * Math.PI / 6; g.add(p); }
  const hh = hand(r * .56, .075, C.night), mm = hand(r * .82, .05, C.ember); mm.position.z = .23; const nail = rod(.06, .08, mat(C.night), 0, r + .08, .2); nail.rotation.x = Math.PI / 2; g.add(hh, mm, nail); g.at = h + m / 60; every(() => { hh.rotation.z = -g.at / 12 * Math.PI * 2; mm.rotation.z = -(g.at % 1) * Math.PI * 2; }); g.tall = 2 * r + .16; return g;
}
export function bell() { const g = group(), b = group(turned([[.62, 0], [.6, .06], [.44, .3], [.38, .7], [.26, .95], [0, 1.02], [0, .96], [.2, .9], [.32, .68], [.38, .3], [.55, .02], [.62, 0]], metal(C.brass, { rough: .25 }), 0, -1.02, 0), ball(.12, metal("#7d5a20"), 0, -1, 0)); b.position.y = 1.72; g.add(b, rod(.05, 1.8, metal(), -.85, 0, 0), rod(.05, 1.8, metal(), .85, 0, 0)); const bar = rod(.05, 1.8, metal(), -.9, 1.76, 0); bar.rotation.z = -Math.PI / 2; g.add(bar); g.bell = b; g.swing = 0; every(t => { b.rotation.z = g.swing * Math.sin(t * 9) * .5; }); g.tall = 1.8; return g; }
export function bicycle(color = C.mint) { const g = group(), m = enamel(color); const bar = (x1, y1, x2, y2, r = .035) => { const l = Math.hypot(x2 - x1, y2 - y1), b = rod(r, l, m, x1, y1, 0); b.rotation.z = -Math.atan2(x2 - x1, y2 - y1); g.add(b); }; for (const x of [-.62, .62]) { const w = group(ring(.4, .035, mat("#111915", { rough: .6 })), ring(.36, .012, metal())); for (let i = 0; i < 6; i++) { const s = rod(.006, .74, metal(), 0, 0, 0); s.geometry = s.geometry; const p = group(s); s.position.y = -.37; p.rotation.z = i * Math.PI / 6; w.add(p); } w.position.set(x, .43, 0); g.add(w); (g.wheels ||= []).push(w); } bar(-.62, .43, -.22, .98); bar(-.62, .43, -.05, .43); bar(-.05, .43, -.25, 1.08); bar(-.22, .95, .42, .95); bar(-.05, .43, .44, .9); bar(.62, .43, .4, 1.15); g.add(box(.34, .07, .15, mat("#111915"), .03, -.27, 1.08, 0), box(.07, .05, .5, metal(), .02, .4, 1.15, 0)); g.tall = 1.2; return g; }
export function toggle(on = 0, o = {}) {                     // a lamp and a switch in one: toggle.on goes from 0 to 1
  const s = o.s || 1, g = group(box(.62 * s, .95 * s, .2, mat("#182821", { rough: .4 }), .08)), knob = box(.4 * s, .36 * s, .2, mat("#4b6358", { own: true, rough: .4, coat: .5 }), .07, 0, .1 * s, .1), c = new THREE.Color(o.color || C.sun), off = new THREE.Color("#769184"); g.add(knob);
  if (o.label) { const l = words(o.label, .3 * s, C.bone, { kind: "mono" }); l.position.set(0, -.2 * s, .12); g.add(l); g.label = l; }
  g.on = on; every(() => { knob.position.y = (.1 + .38 * g.on) * s; knob.material.color.copy(off).lerp(c, g.on); knob.material.emissive.copy(c); knob.material.emissiveIntensity = g.on * 1.15; }); g.tall = .95 * s; g.w = .62 * s; return g;
}
export function drawers(cols, rows, o = {}) {                // a cabinet; cab.drawer[i] slides out along z
  const w = o.w || .9, h = o.h || .7, d = o.d || 1.2, g = group(box(cols * w + .24, rows * h + .24, d, mat(o.color || C.plum, { rough: .5 }), .08)); g.drawer = [];
  for (let i = 0; i < cols * rows; i++) { const x = (i % cols - (cols - 1) / 2) * w, y = .12 + (rows - 1 - Math.floor(i / cols)) * h, k = group(box(w - .08, h - .08, d * .8, mat(o.front || "#8aae9d", { rough: .45, coat: .3 }), .04, 0, .04, 0), rod(.045, .1, metal(C.brass), 0, h * .5, d * .4)); k.children[1].rotation.x = Math.PI / 2; put(k, x, y, d * .12, g); g.drawer.push(k); } g.tall = rows * h + .24; g.w = cols * w + .24; return g;
}

/* ---------- ways between things ---------- */
export function cable(points, color = C.linux, o = {}) {     // cable.grow goes from 0 to 1
  const curve = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), false, "catmullrom", o.bend ?? .35), n = 160, r = o.r ?? .05, m = o.dark ? enamel(color) : mat(color, { own: true, glow: o.glow ?? 1.1, rough: .4 }), tube = solid(new THREE.TubeGeometry(curve, n, r, 12), m), g = group(tube), full = tube.geometry.index.count;
  tube.castShadow = !o.floor; g.curve = curve; g.grow = o.grow ?? 1; g.tube = tube; every(() => { tube.geometry.setDrawRange(0, Math.floor(full / n * n * Math.min(1, Math.max(0, g.grow)) / 72) * 72); tube.visible = g.grow > .002; }); return g;
}
export function ride(thing, way, at, long = 1.4, how = "io", o = {}) { const h = { u: o.from ?? 0 }; to(h, { u: o.to ?? 1 }, at, long, how); const until = o.until ?? at + long + .02, p = new THREE.Vector3(); every(t => { if (t >= at && t <= until) { way.curve.getPointAt(Math.min(1, Math.max(0, h.u)), p); thing.position.set(p.x, p.y + (o.up ?? -.15), p.z); } }); return at + long; }
export const packet = (color = C.sun, s = .34) => { const g = group(box(s, s, s, hot(color, 1.7), .08)); return g; };
export function slab(w, d, color = C.plum, o = {}) { const g = group(box(w, o.h || .16, d, enamel(color, { coat: .35, rough: .45 }), .07)); g.tall = o.h || .16; if (o.edge) g.add(box(w - .3, .03, .03, hot(o.edge, 2), .012, 0, .06, d / 2)); if (o.name) { const t = words(o.name, o.size || .4, o.ink || C.bone); t.rotation.x = -Math.PI / 2; t.position.set(0, g.tall + .006, d / 2 - .36); g.add(t); } return g; }

/* ---------- programs, dishes and gates ---------- */
const ICON = {
  browser: g => { g.beginPath(); g.arc(50, 50, 34, 0, 7); g.moveTo(16, 50); g.lineTo(84, 50); g.ellipse(50, 50, 14, 34, 0, 0, 7); g.moveTo(22, 32); g.lineTo(78, 32); g.moveTo(22, 68); g.lineTo(78, 68); g.stroke(); },
  game: g => { g.beginPath(); g.roundRect(12, 32, 76, 42, 20); g.stroke(); g.fillRect(26, 49, 20, 7); g.fillRect(32.5, 42.5, 7, 20); for (const [x, y] of [[64, 58], [74, 48]]) { g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); } },
  music: g => { g.beginPath(); g.moveTo(38, 72); g.lineTo(38, 26); g.lineTo(74, 18); g.lineTo(74, 64); g.stroke(); for (const [x, y] of [[29, 73], [65, 65]]) { g.beginPath(); g.ellipse(x, y, 11, 8, -.3, 0, 7); g.fill(); } },
  camera: g => { g.beginPath(); g.roundRect(14, 30, 72, 48, 8); g.moveTo(34, 30); g.lineTo(40, 20); g.lineTo(60, 20); g.lineTo(66, 30); g.stroke(); g.beginPath(); g.arc(50, 54, 14, 0, 7); g.stroke(); },
  text: g => { g.beginPath(); g.moveTo(26, 14); g.lineTo(62, 14); g.lineTo(76, 28); g.lineTo(76, 86); g.lineTo(26, 86); g.closePath(); g.stroke(); for (const y of [40, 54, 68]) g.fillRect(36, y, 30, 5); },
  gear: g => { g.beginPath(); for (let i = 0; i < 32; i++) { const r = i % 4 < 2 ? 38 : 28, a = i * Math.PI / 16; g.lineTo(50 + r * Math.cos(a), 50 + r * Math.sin(a)); } g.closePath(); g.stroke(); g.beginPath(); g.arc(50, 50, 12, 0, 7); g.stroke(); } };
export function app(icon, color, s = 1.3) {                 // a program: an enamel cube with its sign
  const g = group(box(s, s, s, enamel(color), .16)), t = canvas(s, s, c => { c.scale(s / 100, s / 100); c.strokeStyle = c.fillStyle = "#fff"; c.lineWidth = 7; c.lineCap = c.lineJoin = "round"; ICON[icon](c); });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(s * .84, s * .84), new THREE.MeshStandardMaterial({ map: t, color: C.night, roughness: .6, transparent: true, depthWrite: false })); f.position.set(0, s / 2, s / 2 + .004); g.add(f); g.tall = s; g.s = s; return g;
}
export function machine(name, color = C.linux, o = {}) {     // things go in on one side and come out changed on the other
  const w = o.w || 1.7, h = o.h || 4, d = 1.5, g = group(box(w, h, d, enamel("#426354", { coat: .5 }), .16), box(w + .16, .22, d + .16, enamel(color), .08, 0, h - .1, 0), box(w + .16, .22, d + .16, enamel(color), .08));
  for (const s of [-1, 1]) g.add(box(.06, h - .9, d * .5, mat("#09100d"), .02, s * w / 2, .4, 0));
  const eyeHole = group(ring(.48, .07, metal(C.brass)), solid(new THREE.CircleGeometry(.47, 40), mat("#0e1a14", { rough: .2 }))), t = group(); eyeHole.position.set(0, h * .47, d / 2 + .02); g.add(eyeHole);
  for (let i = 0; i < 8; i++) { const k = box(.13, .2, .06, hot(color, 1.3), .02, 0, .2, .02), q = group(k); q.rotation.z = i * Math.PI / 4; t.add(q); } const hub = solid(new THREE.TorusGeometry(.2, .06, 10, 30), hot(color, 1.3), 0, 0, .05); t.add(hub); eyeHole.add(t); g.busy = 0; let turn = 0; void turn; every(x => { t.rotation.z = -(g.start === undefined ? 0 : Math.max(0, Math.min(x, g.stop ?? 1e9) - g.start) * 4); });
  const p = sign(name, color, o.size || .56, { up: 0 }); p.position.set(0, h + .1, .1); g.add(p); g.tall = h + 1.1; return g;
}
export function booth(name, color = C.linux, o = {}) {       // somebody sits behind a counter and decides
  const w = o.w || 3.2, g = group(box(w, 1.25, 1.3, enamel("#426354", { coat: .5 }), .1), box(w + .25, .16, 1.65, enamel(color), .06, 0, 1.25, .05), box(w, 3.1, .2, mat("#7a5230", { rough: .7, glow: .22 }), .06, 0, 0, -.95), box(.22, 3.1, 1.1, enamel("#426354"), .06, -w / 2 + .1, 0, -.5), box(.22, 3.1, 1.1, enamel("#426354"), .06, w / 2 - .1, 0, -.5), box(w + .5, .24, 2, enamel(color), .09, 0, 3.05, -.25), box(w - .5, .05, .05, hot(C.sun, 2.2), .02, 0, 2.95, .3));
  const man = person(C.bone, { hat: "cap", cap: color, head: mat("#c98d62", { glow: .3 }) }); man.children[0].material = mat(C.bone, { glow: .22, rough: .5 }); man.scale.setScalar(1.25); man.position.set(o.at ?? 0, .95, -.1); g.add(man); g.man = man;
  if (name) { const p = sign(name, color, o.size || .56, { up: 0 }); p.position.set(0, 3.32, .1); g.add(p); } g.tall = name ? 4.2 : 3.3; return g;
}
export function cup(color = C.bone) { const m = enamel(color), g = group(turned([[0, 0], [.2, 0], [.24, .04], [.34, .5], [.32, .5], [.2, .08], [0, .08]], m), rod(.3, .02, mat("#9c5a2b", { rough: .25 }), 0, .4, 0), turned([[0, 0], [.42, 0], [.5, .05], [.42, .03], [0, .03]], m, 0, -.02, 0)), h = solid(new THREE.TorusGeometry(.13, .035, 12, 32), m, .38, .27, 0); g.add(h); g.tall = .6; return g; }
export function samosa() { const g = group(solid(new THREE.ConeGeometry(.46, .66, 3, 1).translate(0, .33, 0), mat("#d08a3a", { rough: .75 }))); g.children[0].rotation.y = .5; g.tall = .66; return g; }
export function bowl() { const g = group(turned([[0, 0], [.18, 0], [.42, .3], [.44, .36], [.4, .35], [.16, .06], [0, .06]], enamel(C.web)), solid(new THREE.SphereGeometry(.38, 28, 10, 0, 7, 0, 1.1).translate(0, -.05, 0), mat("#f0c75a", { rough: .8 }), 0, .2, 0)); g.tall = .5; return g; }
export function cake() { const g = group(turned([[0, 0], [.46, 0], [.46, .2], [0, .2]], mat("#7a3d22", { rough: .8 })), turned([[0, 0], [.46, 0], [.46, .1], [0, .1]], mat(C.bone, { rough: .5 }), 0, .2, 0), turned([[0, 0], [.46, 0], [.46, .2], [0, .2]], mat("#7a3d22", { rough: .8 }), 0, .3, 0), turned([[0, 0], [.48, 0], [.48, .08], [.4, .13], [0, .13]], enamel(C.codes), 0, .5, 0), ball(.09, enamel(C.red), 0, .69, 0)); g.tall = .8; return g; }
export function plate(str, color = C.bone, h = .34, o = {}) { const w = o.w || wide(str, h, "mono") + h * 1.1, t = h * 1.65, g = group(box(w, t, o.d || .16, enamel(color, { coat: .3 }), .05)), x = words(str, h, o.ink || C.night, { kind: "mono", lit: 0 }); x.position.set(0, t / 2, (o.d || .16) / 2 + .004); g.add(x); g.w = w; g.tall = t; return g; }
export function strip(str, x, y, h = .5, o = {}) { const t = words(str, h, o.color || C.bone, { kind: "mono", glow: o.glow ?? 1.05, ...o }); put(t, x, y, o.z ?? 0); return t; }

/* ---------- appearing and leaving ---------- */
export function show(o, at, how = "drop", long = .75) {
  const p = o.position, s = o.scale, y = p.y; const sx = s.x; o.visible = false; o.showing = true; every(t => { o.visible = t >= at && !(o.gone && t >= o.gone); });
  if (how === "drop") { p.y = y + 1.6; to(p, { y }, at, long, "out"); s.setScalar(sx * .7); to(s, { x: sx, y: sx, z: sx }, at, long, "back"); }
  else if (how === "pop") { s.setScalar(.001); to(s, { x: sx, y: sx, z: sx }, at, long, "back"); }
  else if (how === "rise") { p.y = y - (o.tall || 2) - .3; to(p, { y }, at, long + .2, "out"); }
  return o;
}
export function hide(o, at, long = .4) { to(o.scale, { x: .001, y: .001, z: .001 }, at, long, "in"); o.gone = at + long; if (!o.showing) every(t => { o.visible = t < o.gone; }); return o; }
export const move = (o, v, at, long = 1, how = "io") => to(o.position, v, at, long, how);
export const spin = (o, v, at, long = 1, how = "io") => to(o.rotation, v, at, long, how);
export function shine(o, at, k = 1.2, long = .5) { o.traverse(m => { if (m.isMesh && m.material.emissive && !m.material.map) { if (!m.own) { m.material = m.material.clone(); m.own = true; if (!m.material.emissiveIntensity) m.material.emissive.copy(m.material.color); } to(m.material, { emissiveIntensity: k }, at, long, "soft"); } }); }
export function paint(o, color, at, long = .5) { const c = new THREE.Color(color); o.traverse(m => { if (m.isMesh && m.material.color && !m.material.map) { if (!m.own) { m.material = m.material.clone(); m.own = true; } to(m.material.color, { r: c.r, g: c.g, b: c.b }, at, long, "soft"); } }); }

/* ---------- names that float above the picture, always sharp ---------- */
const hud = document.getElementById("hud");
export const tags = [];
export function tag(o, str, at = 0, until = 1e9, p = {}) {
  const e = document.createElement("div"); e.className = "tag" + (p.quiet ? " quiet" : "") + (p.mono ? " mono" : ""); e.innerHTML = str; if (p.color) e.style.setProperty("--c", p.color); hud.append(e);
  tags.push(t => { const k = ease.out(Math.min(1, Math.max(0, (t - at) / .5))) * (1 - Math.min(1, Math.max(0, (t - Math.min(until, (o.gone ?? 1e9) - .4)) / .3))); e.style.opacity = k; if (!k) return; const [x, y] = onScreen(o, p.x || 0, (p.y ?? o.tall ?? 1) + .25, p.z || 0); e.style.transform = `translate(-50%,-100%) translate(${x.toFixed(1)}px,${(y + (1 - k) * 16).toFixed(1)}px)`; });
  return e;
}
