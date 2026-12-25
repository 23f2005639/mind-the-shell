import * as THREE from "three";
import { C, to, every, look, light, scene } from "./stage.js";
import * as K from "./kit.js";
const { put, group, box, rod, ball, ring, turned, solid, enamel, metal, mat, hot, words, sign, tag, show, hide, move, spin, shine, paint, packet, cable, ride, slab, person, terminal, laptop, monitor, rack, paper, photo, drawers, house, write, panel, machine, app, floppy, plate, board, tile, scribble, clock, bell, bicycle, tower } = K;

export const files = {
  Magic: { poster: 19.5, play({ L, end }) {
    look({ x: 0, y: 1.9, far: 21, up: 12, turn: -7 }); look({ turn: 6 }, 0, end, "soft");
    const F = [["holiday.txt", "89 50 4e 47", ". P N G", C.web, "a picture"], ["invoice.pdf", "7f 45 4c 46", ". E L F", C.codes, "a program"], ["poem.mp3", "1f 8b 08 00", "gzip", C.mint, "a packed file"]];
    F.forEach(([name, bytes, mark, col, truth], i) => {
      const x = (i - 1) * 4.7, b = put(group(box(3.3, 2.7, 1.8, enamel("#618373"), .14), box(2.9, 1.15, .06, mat("#0d1813", { rough: .3 }), .03, 0, .22, .9)), x, 0, -.4), lid = put(group(box(3.4, .3, 1.9, enamel("#8aae9d"), .1, 0, 0, .95)), 0, 2.7, -.95, b); show(b, .2 + i * .15, "drop"); b.tall = 3.1;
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
};
