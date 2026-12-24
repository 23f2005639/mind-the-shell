import * as THREE from "three";
import { C, to, every, look, light, scene } from "./stage.js";
import * as K from "./kit.js";
const { put, group, box, rod, ball, ring, turned, solid, enamel, metal, mat, hot, words, sign, tag, show, hide, move, spin, shine, paint, packet, cable, ride, slab, person, terminal, laptop, monitor, rack, paper, photo, drawers, house, write, panel, machine, app, floppy, plate, board, tile, scribble, clock, bell, bicycle, tower } = K;

export const files = {
  Magic: { poster: 19.5, play({ L, end }) {
    look({ x: 0, y: 1.9, far: 21, up: 12, turn: -7 }); look({ turn: 6 }, 0, end, "soft");
    const F = [["holiday.txt", "89 50 4e 47", ". P N G", C.web, "a picture"], ["invoice.pdf", "7f 45 4c 46", ". E L F", C.codes, "a program"], ["poem.mp3", "1f 8b 08 00", "gzip", C.mint, "a packed file"]];
    F.forEach(([name, bytes, mark, col, truth], i) => {
      const x = (i - 1) * 4.7, b = put(group(box(3.3, 2.7, 1.8, enamel("#7b5a8a"), .14), box(2.9, 1.15, .06, mat("#150b1a", { rough: .3 }), .03, 0, .22, .9)), x, 0, -.4), lid = put(group(box(3.4, .3, 1.9, enamel("#a883b5"), .1, 0, 0, .95)), 0, 2.7, -.95, b); show(b, .2 + i * .15, "drop"); b.tall = 3.1;
      const old = put(plate(name, C.bone, .4, { w: 2.95, d: .06 }), 0, 1.68, .93, b); old.rotation.z = (i - 1) * .025;
      if (i === 0) { const fresh = put(plate("budget.xls", C.sun, .4, { w: 2.95, d: .06 }), x, 4.6, .7); show(fresh, L(1, "sticker") - .1, "pop"); move(fresh, { y: 1.68, z: .62 }, L(1, "write") - .2, .5, "in"); move(fresh, { y: 5, z: 1.4 }, L(2) - .1, .5); hide(fresh, L(2) + .2, .2); } else shine(old, L(1, "sticker") + i * .1, .35, .2), shine(old, L(2), 0, .3);
      spin(lid, { x: -1.15 }, L(2, "inside") - .3 + i * .1, .6, "back"); const glow = put(box(2.9, .05, 1.4, hot(col, 2.4), .02), 0, 2.62, 0, b); show(glow, L(2, "inside") - .1 + i * .1, "none");
      const n = bytes.split(" "), tiles = n.map((h, k) => { const t = put(tile(" ", { w: .6, h: .92, color: C.sun, letters: "0123456789abcdef" }), (k - 1.5) * .71, .28, .98, b); t.flip(L(2, "first") - .2 + i * .12 + k * .1, h, { turns: 4 }); return t; });
      const m = mark === "gzip" ? ["g", "z", "i", "p"] : mark.split(" "); tiles.forEach((t, k) => t.flip(L(3, "own") - .3 + i * .15 + k * .08, m[k], { color: col, turns: 2 }));
      const at = L(4, "reads") - .3 + i * .45; hide(glow, at + .3); let o;
      if (i === 0) o = paper(2.1, 1.5, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, "#5b8def"); s.addColorStop(.6, "#ffd58a"); g.fillStyle = s; g.fillRect(.1, .1, w - .2, h - .2); g.fillStyle = "#e2a855"; g.fillRect(.1, h * .72, w - .2, h * .2); g.fillStyle = "#fff6d8"; g.beginPath(); g.arc(1.5, .55, .2, 0, 7); g.fill(); g.fillStyle = "#2f7d63"; g.beginPath(); g.moveTo(.3, h * .75); g.lineTo(.75, .5); g.lineTo(1.15, h * .75); g.fill(); });
      else if (i === 1) o = app("gear", col, 1.5); else { o = group(box(1.5, 1.1, 1, mat("#c79a62", { rough: .85 }), .08)); for (const s of [-.38, .38]) o.add(box(.1, 1.16, 1.06, enamel(C.ember), .02, s, -.02, 0)); }
      put(o, x, 2.2, -.4); show(o, at, "none"); move(o, { y: 3.45 }, at, .7, "back"); o.tall = 1.6; tag(o, truth, at + .3, 1e9, { color: col, y: 1.45 });
    });
    const cmd = put(plate("$ file *", C.night, .46, { ink: C.sun }), 0, .05, 2.3); show(cmd, L(4) - .1, "rise");
  } },

  Clocks: { poster: 20, play({ L, end }) {
    look({ x: 0, y: 1.9, far: 22, up: 15, turn: -7 }); look({ turn: 5 }, 0, end, "soft");
    const S = .37, X = m => -4.4 + (m - 5) * S * 1.28;
    const mk = (z, y, color, name, h, m) => { const g = put(group(), 0, y, z), bar = put(box(13.2, .22, .55, enamel(color), .1), 1.1, 0, 0, g); void bar; for (let i = 5; i <= 29; i++) g.add(box(.035, i % 5 ? .05 : .09, .5, mat(C.night), .01, X(i), .2, 0)); for (let i = 10; i < 30; i += 5) { const t = words(`14:${i}`, .34, C.bone, { kind: "mono", lit: .7 }); t.position.set(X(i), -.24, .3); g.add(t); } const c = put(clock(h, m, C.bone, .72), -6.7, y - .1, z); show(c, .3, "drop"); show(g, .2, "drop"); g.c = c; const s = put(sign(name, color, .4, { up: 0 }), -6.7, y + 1.62, z); show(s, .5, "drop"); return g; };
    const lib = mk(-1.6, 2.6, C.files, "library", 14, 6), gate = mk(1.1, .55, C.sun, "gate", 14, 11);
    const on = (rail, m, o, t, name, s = .8) => { put(o, X(m), .2, 0, rail); o.scale.setScalar(s); show(o, t, "drop", .5); tag(o, name, t + .1, 1e9, { quiet: 1 }); return o; };
    const b1 = on(lib, 6, bell(), L(0, "wrote") - .1, "bell 14:06"), door = on(lib, 19, group(box(1, 1.7, .16, mat("#8a5631", { rough: .7 }), .04), box(.86, 1.56, .1, hot(C.sun, 1.2), .02, 0, .05, .02)), L(0, "wrote") + .2, "side door 14:19"), leaf = put(group(box(.86, 1.56, .07, enamel("#a86c3c"), .02, .43, 0, 0), ball(.05, metal(C.brass), .74, .75, .07)), -.43, .05, .1, door); spin(leaf, { y: -1.5 }, L(3, "opened") - .1, .5, "out"); door.tall = 1.7;
    const b2 = on(gate, 11, bell(), L(0, "same") - .1, "bell 14:11"), out = on(gate, 20, bicycle(C.codes), L(0, "same") + .2, "out 14:20", .95), inn = on(gate, 26, bicycle(C.mint), L(0, "same") + .45, "in 14:26", .95); void out; void inn;
    for (const b of [b1, b2]) { to(b, { swing: 1 }, L(1, "heard") - .1, .2); to(b, { swing: 0 }, L(1, "times"), .9); to(b, { swing: 1 }, L(2, "meet") - .1, .15); to(b, { swing: 0 }, L(2, 1) + .1, 1); }
    const wire = put(group(), 0, 0, 0), dots = []; for (let i = 0; i < 13; i++) { const d = put(ball(.05, hot(C.bone, 2)), 0, 0, 0, wire); dots.push(d); } show(wire, L(1, "bell") - .1, "none"); every(() => dots.forEach((d, i) => { const k = i / 12; d.position.set((lib.position.x + X(6)) * (1 - k) + X(11) * k, 2.75 * (1 - k) + 2.25 * k, -1.35 * (1 - k) + 1 * k); }));
    // the upper rail slides five minutes to the right
    const five = X(11) - X(6), at = L(2, "slide") - .1; move(lib, { x: five }, at, 1.3); to(lib.c, { at: 14 + 11 / 60 }, at, 1.3); const plus = put(sign("+ 5 minutes", C.mint, .42, { up: 0 }), 3.6, 5.1, -1.7); show(plus, at + .4, "drop"); hide(wire, L(3) - .1);
    const ray = put(box(.09, .09, 3.4, hot(C.mint, 2.6), .03), X(24), 2.6, .3); ray.rotation.x = .62; ray.position.y = 1.85; show(ray, L(3, "opened") + .3, "none"); const post = put(box(.09, 1.3, .09, hot(C.mint, 2.6), .03), X(24), .75, 1.35); show(post, L(3, "opened") + .5, "rise", .4);
    const t24 = put(plate("14:24", C.mint, .44), X(24) - .05, -.05, 2.2); show(t24, L(4, "twenty") - .4, "drop"); shine(out, L(4, "out") - .2, .6); shine(inn, L(4), 0);
  } },

  Floppy: { poster: 24, play({ L, end }) {
    look({ x: -.6, y: 1.7, far: 18.5, up: 12, turn: -7 }); look({ x: 0, turn: 0 }, L(1) - .2, 2); look({ x: .2, far: 17.5, turn: 5 }, L(2) - .1, 2); look({ x: .4, y: 2, far: 18.5, turn: -3 }, L(3) - .1, 2); look({ x: .6, far: 20, turn: 4 }, L(5) - .2, 2); look({ turn: -4 }, L(5) + 1.8, 6, "soft");
    const q = put(paper(3.6, 2.7, (g) => { ["Can I communicate", "with Floppy and not", "be traced to a", "computer. Be honest."].forEach((r, i) => write(g, r, .22, .6 + i * .55, .265, i === 3 ? "#c2331f" : "#3b2a33")); }), -3.1, 0, 0); q.rotation.y = .2; show(q, .4, "drop"); const d0 = put(floppy(), 1.2, .05, .2); d0.scale.setScalar(1.1); d0.rotation.y = -.25; show(d0, L(0, "floppy") - .3, "drop");
    const news = put(paper(3.4, 3.2, (g, w, h) => { write(g, "THE PAPER", w / 2, .5, .4, "#2a1d25", "sign", "center"); g.fillStyle = "#2a1d25"; g.fillRect(.2, .66, w - .4, .03); scribble(g, 1.75, .9, h - .2, .17, "#8d7a86", 5); g.strokeStyle = "#c2331f"; g.lineWidth = .05; g.strokeRect(1.8, 1.0, 1.42, 1.3); ["Rex, it", "will be", "OK"].forEach((r, i) => write(g, r, 1.92, 1.36 + i * .36, .25, "#2a1d25")); scribble(g, 3.3, 2.55, h - .1, .17, "#8d7a86", 9); }), 4.6, 0, -.3); news.rotation.y = -.3; show(news, L(1, "advertisement") - .5, "drop"); for (const o of [q, news]) hide(o, L(2) - .1);
    move(d0, { x: -3.6, y: .05, z: 0 }, L(2) - .1, .8); spin(d0, { y: .25 }, L(2) - .1, .8);
    // what is on it: one text on top, and underneath the thing he deleted
    const top = put(paper(2.7, 3.1, (g, w) => { write(g, "Test A", .25, .55, .34, "#3b2a33"); scribble(g, w, .95, 1.6, .22); }), 1.1, 0, .5); show(top, L(2, "single") - .4, "none"); top.position.set(-3.2, .4, .2); move(top, { x: 1.1, y: 0, z: .5 }, L(2, "single") - .4, .8); 
    const ghost = put(paper(2.9, 3.3, (g, w) => { write(g, "deleted", .25, .55, .34, "#8a3226"); scribble(g, w, .95, 1.8, .24, "#a88a80", 8); }, { color: "#d9c3ae" }), 1.1, 0, .1); show(ghost, L(3) - .1, "none"); move(top, { x: -.4, z: .9 }, L(3, "disappear") - .4, .7); spin(top, { y: .2 }, L(3, "disappear") - .4, .7); move(ghost, { x: 2.7, z: .3 }, L(3, "disappear") - .4, .7);
    const scan = put(box(3.4, .06, .5, hot(C.mint, 2.6), .02), 2.7, .1, .5); show(scan, L(3, "remains") - .5, "none"); move(scan, { y: 3.3 }, L(3, "remains") - .5, 1.1, "soft"); hide(scan, L(4) - .1, .2);
    const notes = put(group(plate("saved at: Christ Lutheran Church", C.sun, .36), (() => { const p = plate("saved by: Dennis", C.sun, .36); p.position.y = -.85; return p; })()), 1.1, 1.75, 1.7); show(notes.children[0], L(4, "notes") - .1, "pop"); show(notes.children[1], L(4, "written") - .1, "pop");
    const lap = put(laptop(terminal(3.6, 2, [[L(5) - .1, "church + Dennis", C.sun, 1], [L(5, "police") - .1, "1 name found", C.mint]], { size: .34 })), 3.9, 0, -.1); lap.scale.setScalar(1.15); lap.rotation.y = -.2; hide(ghost, L(5) - .4); hide(top, L(5) - .4); hide(d0, L(5) - .4); show(lap, L(5) - .2, "drop"); move(notes, { x: -2.6, z: .6 }, L(5) - .3, .7);
    const yr = put(board("31 years", { w: .62, h: .9, color: C.sun, letters: "0123456789" }), .5, 4.3, -.4); show(yr, L(6) - .2, "drop"); shine(notes, L(6, "two") - .1, .6); to(light, { dim: .6 }, L(6, "ended"), .8);
  } },

  Cents: { photos: ["stoll"], poster: 7.5, play({ L, end }) {
    look({ x: -.6, y: 1.8, far: 20, up: 12, turn: -7 }); look({ turn: -2, x: -.4 }, 1, L(3) - 1.4, "soft"); look({ x: 0, y: 1.9, far: 20.5, turn: 4 }, L(3) - .2, 1.8); look({ x: .4, y: 1.7, far: 22.5, turn: -3 }, L(4) - .2, 2); look({ turn: 4 }, L(4) + 1.8, end - L(4), "soft");
    const pic = put(photo("stoll", 3.4), -5.8, 0, -.5); show(pic, .3, "drop"); tag(pic, "Clifford Stoll", 1.1, 1e9, { quiet: 1 });
    // two piles of the same money, one of them a little shorter
    const coin = (x, z, y, t, o = {}) => { const c = put(rod(.62, .15, metal(o.c || C.brass, { rough: .3 })), x + (o.dx || 0), y, z); show(c, t, "drop", .35); return c; }, piles = []; for (let p = 0; p < 2; p++) for (let i = 0; i < (p ? 15 : 17); i++) piles.push(coin(-1.6 + p * 3.1, .2, i * .165, .5 + i * .06 + p * .15, { dx: Math.sin(i * 2.7 + p) * .035 }));
    const s1 = put(sign("used", C.files, .44, { up: 0 }), -1.6, .02, 1.55), s2 = put(sign("paid for", C.sun, .44, { up: 0 }), 1.5, .02, 1.55); show(s1, L(0, "programs") - .2, "drop"); show(s2, L(0, "programs"), "drop");
    const gap = put(box(5.4, .035, .035, hot(C.red, 2.6), .01), .3, 2.82, .8), gap2 = put(box(1.9, .035, .035, hot(C.red, 2.6), .01), 1.5, 2.5, .8); show(gap, L(1) - .1, "pop"); show(gap2, L(1) - .1, "pop"); const c75 = put(plate("75 cents", C.sun, .5), 4.3, 2.3, .5); show(c75, L(1, "cents") - .6, "pop"); const nine = put(plate("9 seconds, paid by nobody", C.mint, .4), 1.6, 4.1, -.2); show(nine, L(2, "nine") - .2, "drop"); for (const i of [15, 16]) shine(piles[i], L(1, "missing") - .3, .8);
    [...piles, s1, s2, gap, gap2, c75, nine].forEach((o, i) => hide(o, L(3) - .35 + (i % 9) * .02, .3));
    // the printer writes down every key
    const rows = ["> who is logged in?", "> search: nuclear", "> copy the file", "> bye"], T = rows.map((_, i) => L(3, "printer") - .1 + i * .62), pr = put(group(box(4.4, 1.1, 1.9, enamel("#cbb9a2", { coat: .2 }), .14), box(3.9, .1, .25, mat("#1a1020"), .03, 0, 1.06, -.2), box(1, .1, .3, hot(C.mint, 1.5), .03, 1.4, .8, .92)), 1.2, 0, .3); show(pr, L(3) - .2, "drop");
    const sheet = put(paper(3.6, 3.2, (g, w, h) => { for (let y = 0; y < h; y += .4) { g.fillStyle = y / .4 % 2 ? "#f0e4d2" : "#dcebdd"; g.fillRect(0, y, w, .4); } rows.forEach((r, i) => write(g, r, .2, .5 + i * .62, .28, "#33262d")); }), 1.2, -2.3, .06); show(sheet, L(3) - .1, "none"); T.forEach((t, i) => move(sheet, { y: -1.5 + i * .82 }, t, .3)); const head = put(box(.4, .22, .3, enamel(C.ember), .05), 1.2, 1.12, .25); show(head, L(3), "none"); every(t => { head.position.x = 1.2 + 1.5 * Math.sin(t * 13) * (t > T[0] && t < T[3] + .5 ? 1 : 0); });
    // step by step along the line
    for (const o of [pr, sheet, head]) hide(o, L(4) - .2, .3); const P = [["Berkeley", -2.7, .8, C.bone], ["Virginia", .5, -.4, C.bone], ["Hanover", 3.6, .7, C.files], ["KGB", 6.7, -.5, C.red]], at = P.map((_, i) => i < 3 ? L(4) + i * 1.05 : L(5, "spy") - .5);
    P.forEach(([n, x, z, c], i) => { const g = put(group(rod(.95, .16, enamel(i === 3 ? "#5a1f24" : "#7b5a8a")), i === 3 ? group(person("#2b1b33", { hat: "cap", cap: "#1b1020" })) : i ? (() => { const m = group(); for (const s of [0, 1, 2]) m.add(box(.5 - s * .1, .7, .5 - s * .1, enamel(C.bone), .04, 0, .16 + s * .66, 0)); m.add(rod(.03, .8, metal(), 0, 2, 0), ball(.07, hot(C.red, 3), 0, 2.85, 0)); return m; })() : house(C.bone, { w: 1.1, h: .8, d: .8 })), x, 0, z); if (i === 3) g.children[1].scale.setScalar(1.45); g.children[1].position.y = .16; g.tall = [1.6, 3, 3, 2.5][i]; show(g, at[i], "drop"); tag(g, n, at[i] + .1, 1e9, { color: c }); if (i) { const [, a, b] = P[i - 1], w = cable([[a + .5, .3, b + .3], [(a + x) / 2, .12, (b + z) / 2 + .9], [x - .5, .3, z + .4]], C.files, { grow: 0 }); scene.add(w); to(w, { grow: 1 }, at[i] - .45, .6); for (let k = 0; k < 3; k++) { const q = put(packet(C.sun, .22)), t = at[i] + .4 + k * .9; if (t > end - 1.2) { q.visible = false; continue; } show(q, t, "pop", .1); ride(q, w, t, .8, "soft", { from: 1, to: 0, up: -.05 }); hide(q, t + .75, .1); } } });
    const c = put(plate("75 cents", C.sun, .5), .6, .05, 2.4); show(c, L(5, "seventy") - .1, "drop");
  } },
};
