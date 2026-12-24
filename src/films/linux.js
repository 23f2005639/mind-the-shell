import * as THREE from "three";
import { C, to, every, look, light, ease, scene, eye } from "./stage.js";
import * as K from "./kit.js";
const { put, group, box, rod, ball, ring, turned, solid, enamel, metal, mat, hot, words, sign, tag, show, hide, move, spin, shine, packet, cable, ride, slab, person, terminal, laptop, monitor, rack, disk, paper, photo, drawers, house, write, panel, app, machine, booth, keyThing, cup, samosa, bowl, plate, board, tile, toggle, usb, floppy, wide, paint } = K;

export const linux = {
  Kitchen: { poster: 12.5, play({ L, end }) {
    look({ x: -.2, y: 1.3, far: 21.5, up: 13, turn: -8 }); look({ turn: 7, far: 20.5 }, 0, end, "soft");
    // the cupboard, the worktop, the cook
    const cab = put(drawers(3, 4, { w: 1.15, h: .82, d: 1.5 }), -5.4, 0, -.6), foods = [];
    const top = put(group(box(4.6, .2, 2.4, metal("#d1ded8", { rough: .3, metal: .55 }), .06, 0, 1), box(4.2, 1, 2, enamel("#345043"), .05)), 0, 0, 0);
    const light0 = put(box(4.3, .03, .03, hot(C.mint, 2.4, true), .01), 0, .93, 1.02);
    const cook = put(person(C.linux, { hat: "cook", head: enamel("#e8b48c", { coat: .1 }) }), 4.9, 0, .1); cook.scale.setScalar(1.55);
    const stove = put(group(box(1.5, 1, 1.6, enamel("#20332a"), .06), rod(.5, .06, hot(C.ember, 2), 0, 1, 0), rod(.46, .5, metal(), 0, 1.06, 0), box(.9, .07, .1, metal(), .03, .8, 1.35, 0)), 3.1, 0, .9); void stove;
    const colors = [C.codes, C.sun, C.mint, C.web, C.detective, C.ember];
    const food = i => i % 3 === 0 ? rod(.24, .5, enamel(colors[i % 6])) : i % 3 === 1 ? box(.46, .5, .4, enamel(colors[i % 6]), .08) : ball(.26, enamel(colors[i % 6]), 0, 0, 0);
    tag(cab, "cupboard", .6, L(1, "disk") - .1); tag(top, "worktop", .8, L(2, "memory") - .1, { y: 1.7 }); tag(cook, "cook", 1, L(3, "processor") - .1, { y: 1.95 });
    tag(cab, "disk", L(1, "disk"), 1e9, { color: C.mint }); tag(top, "memory", L(2, "memory"), 1e9, { color: C.mint, y: 1.7 }); tag(cook, "processor", L(3, "processor"), 1e9, { color: C.mint, y: 1.95 });
    // things come out of the drawers and land on the worktop
    [[4, -1.5, 2], [6, -.5, 0], [8, .55, 1], [1, 1.5, 4]].forEach(([d, x, f], i) => {
      const dr = cab.drawer[d], at = i ? L(2, "use") + i * .55 : L(1, "Everything"), out = dr.position.z + .85;
      move(dr, { z: out }, at - .45, .5); move(dr, { z: out - .85 }, at + 1.1, .5);
      const o = put(food(f), dr.position.x - 5.4, dr.position.y + .3, .6), lift = f % 3 === 2 ? .26 : 0; show(o, at, "pop", .3);
      const go = i ? at + .25 : L(2, "put") - .3; if (!i) move(o, { z: 1.1 }, at, .5);
      move(o, { x, z: .3 }, go, .9); const y = o.position.y; to(o.position, { y: 3.1 }, go, .42, "out"); to(o.position, { y: 1.2 + lift }, go + .42, .48, "in"); void y; foods.push(o);
    });
    // the cook hops from step to step, faster and faster
    const from = L(3, "does"), off = L(5, "goes");
    every(t => { const x = Math.max(0, Math.min(t, off) - from), beat = x * (1 + Math.max(0, t - L(4)) * .35); cook.position.y = t > from && t < off ? Math.abs(Math.sin(beat * 4.2)) * .28 : 0; cook.rotation.y = -.6 + (t > from && t < off ? .35 * Math.sin(beat * 4.2) : 0); });
    foods.forEach((o, i) => { for (let k = 0; k < 3; k++) spin(o, { y: (k + 1) * 2.1 }, L(3, "does") + .3 + i * .45 + k * 1.9, .4, "back"); });
    // the power goes
    to(light, { dim: .32 }, off, .25, "out"); to(light, { dim: 1 }, L(5, "cupboard") - .1, .9); to(light0.material, { emissiveIntensity: 0 }, off, .1); to(light0.material, { emissiveIntensity: 2.4 }, L(5, "cupboard"), .5);
    foods.forEach((o, i) => hide(o, L(5, "wiped") - .2 + i * .1, .25));
    cab.drawer.forEach((d, i) => { const z = d.position.z; move(d, { z: z + .5 }, L(5, "stays") + (i % 3) * .06 + Math.floor(i / 3) * .05, .5, "back"); put(food(i), 0, .42 + (i % 3 === 2 ? .2 : 0), .22, d).scale.setScalar(.8); });
  } },

  Caretaker: { poster: 13.5, play({ L, end }) {
    look({ x: 0, y: 1.75, far: 21.5, up: 13, turn: 7 }); look({ turn: -7, far: 20 }, 0, end, "soft");
    const apps = [["browser", C.web], ["music", C.mint], ["game", C.codes], ["camera", C.sun]].map(([n, c], i) => { const a = put(app(n, c, 1.45), -6 + (i % 2) * 1.95, 0, -1.7 + Math.floor(i / 2) * 2.3); show(a, .2 + i * .12, "drop"); return a; });
    const things = [put(disk(), 5.3, 0, 1.2), put(monitor(panel(2.1, 1.35, (g, w, h) => { const c = g.createLinearGradient(0, 0, w, h); c.addColorStop(0, "#ff9a1f"); c.addColorStop(1, "#ff5c86"); g.fillStyle = c; g.fillRect(0, 0, w, h); }, { glow: 1 })), 6.3, 0, -1.9), put(group(box(1.9, .6, .14, enamel("#2f8d6b"), .03, 0, .16), ...[0, 1, 2, 3].map(i => box(.3, .32, .09, mat(C.night), .02, -.63 + i * .42, .29, .08)), box(1.7, .14, .07, metal(C.brass), .01, 0, 0)), 3.6, 0, -1.4)];
    things.forEach((o, i) => { o.scale.setScalar([.88, .9, 1][i]); show(o, .5 + i * .12, "drop"); }); tag(things[0], "disk", L(0, "disk"), 1e9, { y: -.45, z: 1.3 }); tag(things[1], "screen", L(0, "screen"), 1e9); tag(things[2], "memory", L(0, "memory"), 1e9, { y: .8 });
    // everybody runs at once, and it is a mess
    apps.forEach((a, i) => { for (let k = 0; k < 4; k++) { const p = put(packet([C.web, C.mint, C.codes, C.sun][i], .4)), to3 = things[(i + k) % 3].position, w = cable([[a.position.x + .7, .8, a.position.z], [-1 + k * .8, 1.5 + (i + k) % 3 * .9, (i - 1.5) * .5], [to3.x - .4, .9, to3.z]], C.sun, { grow: 0 }); const at = L(0, "wants") + i * .17 + k * .75; if (at > L(1) - .7) continue; show(p, at, "pop", .15); ride(p, w, at, .95, "soft"); hide(p, at + .9, .15); } });
    // the caretaker
    const b = put(booth("operating system", C.linux, { w: 3.4, size: .52 }), 0, 0, -.3); show(b, L(1) - .1, "rise", .9);
    const ringOf = put(group(ring(.34, .05, metal(C.brass))), 1.15, 2.35, .55); ringOf.scale.setScalar(1.15); for (let i = 0; i < 4; i++) { const k = keyThing(); k.scale.setScalar(.42); k.rotation.z = -Math.PI / 2; k.position.set(-.16, 0, 0); const h = group(k); h.position.y = -.3; h.rotation.z = (i - 1.5) * .42; ringOf.add(h); } show(ringOf, L(1, "keys") - .3, "pop"); every(t => { ringOf.rotation.z = .16 * Math.sin(t * 2.4); });
    // the camera asks
    const pic = put(plate("photo", C.sun, .42), -4.05, 1.6, 1.5), way = cable([[-3.6, 1.6, 1.4], [-2.2, 2.5, 1.5], [-.3, 1.5, .85]], C.sun, { grow: 0 }), way2 = cable([[-.3, 1.5, .85], [2.6, 2.7, 1.5], [5.1, .8, 1.2]], C.sun, { grow: 0 });
    show(pic, L(2, "camera"), "pop"); ride(pic, way, L(2, "says"), .9, "io", { up: 0 }); ride(pic, way2, L(2, "save"), 1.1, "io", { up: 0 }); hide(pic, L(2, "photo") + .7, .3); tag(apps[3], "please save this photo", L(2, "says"), L(2, 1) + .2, { color: C.sun, y: 2.75 }); to(b.man.position, { y: 1.2 }, L(2, "please"), .2, "out"); to(b.man.position, { y: .95 }, L(2, "please") + .2, .25, "in"); shine(things[0], L(2, "photo") + .3, .3, .3); shine(things[0], L(3), 0, .6);
    // one falls over
    const f = L(3, "falls"); spin(apps[2], { z: 1.571 }, f, .5, "in"); move(apps[2], { x: apps[2].position.x + .55, y: .725 }, f, .5, "in"); paint(apps[2], "#3d4d46", f + .2, .5);
    [0, 1, 3].forEach((i, k) => { for (let n = 0; n < 5; n++) { move(apps[i], { y: .4 }, f + .7 + n * .5 + k * .14, .2, "out"); move(apps[i], { y: 0 }, f + .9 + n * .5 + k * .14, .2, "in"); } });
    ["Windows", "Mac", "Android", "Linux"].forEach((w, i) => { const p = put(sign(["Windows", "macOS", "Android", "Linux"][i], [C.web, C.bone, C.mint, C.sun][i], .5, { up: 0 }), -3.45 + i * 2.35, 4.85, -.8); show(p, L(4, w) - .15, "drop", .5); });
  } },

  Hobby: { photos: ["linus"], poster: 21, play({ L, end }) {
    look({ x: -1.7, y: 1.75, far: 18.5, up: 10, turn: -7 }); look({ y: 2.5, x: -1.2, far: 21 }, L(1) - .2, 1.6); look({ far: 20, y: 1.4, x: 0, turn: 3, up: 15 }, L(2) - .1, 2.4); look({ turn: -3, far: 23.4, x: 0, y: 1.6 }, L(3) - .3, 2); look({ turn: 5 }, L(3) + 1.7, end - L(3), "soft");
    const pic = put(photo("linus", 3.5), -5.4, 0, -.4); show(pic, .3, "drop"); tag(pic, "Linus Torvalds", 1.2, 1e9, { quiet: 1 });
    const pc = put(monitor(terminal(3.4, 2.45, [[L(0, "student"), "$ make", C.sun, 2], [L(0, "small"), "compiling ...", C.bone], [L(0, "himself"), "it starts!", C.mint]], { size: .36 }), { color: "#d8c9b4", tilt: -.04 }), .4, 0, -.5); show(pc, .5, "drop"); const kb = put(box(2.8, .16, .9, enamel("#cbb9a2", { coat: .1 }), .05), .4, 0, 1.3); show(kb, .6, "drop");
    const cube = put(group(box(1.9, 1.9, 1.9, enamel(C.linux), .2)), .4, 2.6, .2), nm = words("Linux", .64, C.night, { lit: 0 }); nm.position.set(0, .95, .956); cube.add(nm); cube.tall = 1.9; show(cube, L(1, "puts"), "pop"); move(cube, { y: 4 }, L(1, "puts"), .8, "out");
    for (const o of [pc, kb, pic]) hide(o, L(2) - .5, .5); move(cube, { y: 1.1, x: 0 }, L(2) - .1, .9); const low = put(rod(1.5, 1.1, enamel("#426354")), 0, 0, .2); show(low, L(2) - .2, "rise", .6); hide(low, L(3) - .3, .3);
    const recipe = put(paper(1.5, 1.95, (g, w, h) => { write(g, "recipe", .18, .42, .32, C.night, "sign"); K.scribble(g, w, .62, h - .1, .19); }), 2.5, 3.9, .4); show(recipe, L(1, "recipe") - .2, "pop"); hide(recipe, L(2) - .5);
    // strangers, two circles of them
    const col = [C.web, C.codes, C.mint, C.detective, C.sun, C.bone];
    for (let i = 0; i < 26; i++) { const out = i > 9, n = out ? 16 : 10, a = (out ? i - 10 : i) / n * Math.PI * 2 + (out ? .1 : .3), r = out ? 5.6 : 3.3, p = put(person(col[i % 6]), Math.sin(a) * r * 1.15, 0, Math.cos(a) * r * .66 - .4), at = out ? L(2, "more") - .2 + (i - 10) * .05 : L(2) + i * .09; show(p, at, "drop", .5);
      const way = cable([[p.position.x, .9, p.position.z], [p.position.x * .5, 2.4, p.position.z * .5], [0, 1.3, 0]], col[i % 6], { grow: 0 }); for (let k = 0; k < 3; k++) { const q = put(packet(col[i % 6], .26)), t0 = at + .6 + k * 1.15 + (i % 4) * .13; if (t0 < L(3) - .7) { show(q, t0, "pop", .1); ride(q, way, t0, .7, "soft", k === 1 ? { from: 1, to: 0 } : {}); hide(q, t0 + .66, .1); } else q.visible = false; } hide(p, L(3) - .45 + (i % 5) * .04, .35); }
    [1.08, 1.16, 1.25].forEach((s, k) => to(cube.scale, { x: s, y: s, z: s }, L(2, "changes") + k * .7, .4, "back"));
    // where it lives today
    move(cube, { z: -2.2, y: 2 }, L(3) - .2, .8); const stand = put(box(2.6, 2, 2, enamel("#426354"), .12), 0, 0, -2.2); show(stand, L(3) - .3, "rise", .6);
    for (let i = 0; i < 4; i++) { const p = put(K.phone(panel(.95, 1.8, (g, w, h) => { const c = g.createLinearGradient(0, 0, 0, h); c.addColorStop(0, [C.mint, C.web, C.codes, C.sun][i]); c.addColorStop(1, "#182720"); g.fillStyle = c; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,.75)"; for (let k = 0; k < 12; k++) { g.beginPath(); g.roundRect(.15 + k % 3 * .25, .6 + Math.floor(k / 3) * .26, .17, .17, .04); g.fill(); } })), -7.4 + i * .78, 0, .9 - i * .35); p.rotation.y = .3; show(p, L(3, "phones") - .25 + i * .06, "drop"); if (i === 1) tag(p, "phones", L(3, "phones"), 1e9, { x: .3 }); }
    for (let i = 0; i < 3; i++) { const r = put(rack(5), -3.6 + i * 1.5, 0, 1 - i * .1); r.scale.setScalar(.82); show(r, L(3, "web") - .3 + i * .08, "drop"); if (i === 1) tag(r, "web servers", L(3, "web")); }
    for (let i = 0; i < 8; i++) { const r = put(rack(7, { lamp: C.web, w: 1 }), 1.9 + (i % 4) * .92, 0, .9 - Math.floor(i / 4) * 1.5); r.scale.setScalar(.8); show(r, L(3, "computers") - .5 + i * .05, "drop"); if (i === 5) tag(r, "supercomputers", L(3, "computers") - .2, 1e9, { x: .3 }); }
    const heli = put(group(box(.5, .4, .4, metal(C.brass), .05, 0, .55), box(.8, .03, .5, mat("#1d2450", { rough: .2 }), .01, 0, 1.55), rod(.03, .75, metal(), 0, .9, 0)), 7, 1.6, .9); for (const [y, s] of [[1.18, 1], [1.34, -1]]) { const b = put(box(2.1, .025, .15, mat(C.bone), .01), 0, y, 0, heli); every(t => { b.rotation.y = s * t * 21; }); } for (let i = 0; i < 4; i++) { const l = rod(.018, .75, metal(), 0, .6, 0); l.rotation.z = Math.PI - .6; const q = group(l); q.rotation.y = i * Math.PI / 2 + .78; heli.add(q); } heli.tall = 1.6; show(heli, L(3, "flew") - .3, "drop"); every(t => { if (t > L(3, "flew") + .6) heli.position.y = 1.6 + .2 * Math.sin(t * 2.2); }); const mars = put(rod(1.5, .14, mat("#a9431f", { rough: .95 })), 7, 0, .9); show(mars, L(3, "flew") - .4, "drop"); tag(heli, "Mars", L(3, "Mars") - .1);
    shine(cube, L(4, "began"), .4, .8);
  } },

  Enter: { poster: 14, play({ L, end }) {
    look({ x: -5.6, y: 1.9, far: 15.5, up: 10, turn: -8 }); look({ x: -1.8, y: 1.8, turn: -3, far: 17 }, L(1) - .3, 2); look({ x: .6, turn: 3, far: 17.5 }, L(2) - .2, 1.8); look({ x: 5.7, turn: 6, far: 17.5 }, L(3) - .1, 2.4); look({ x: 7.2, turn: 9 }, L(4), 1.8); look({ x: 1.2, y: 1.9, far: 28.5, up: 13, turn: -4 }, L(5) - .5, 2.4); look({ turn: 3 }, L(5) + 1.9, 4, "soft");
    const lap = put(laptop(terminal(3.3, 2.1, [[0, "$ ls photos", C.sun, 2], [L(5) + .2, "beach.jpg  cat.jpg", C.mint], [L(5, "waits"), "$ ", C.sun]], { size: .27 })), -7, 0, -.3);
    const floor = cable([[-7, .06, 1.6], [-3, .06, 1.9], [1, .06, 1.9], [5, .06, 1.9], [9, .06, 1.6]], C.linux, { r: .045, floor: 1, glow: 1.5, grow: 0 }); scene.add(floor); to(floor, { grow: 1 }, .2, 2.2);
    // the shell: a blade that cuts at the space
    const shell = put(group(box(2.3, .3, 1.7, enamel(C.plum), .08), box(.25, 3, .25, metal(), .05, -1, 0, -.6), box(.25, 3, .25, metal(), .05, 1, 0, -.6), box(2.5, .4, .5, enamel(C.linux), .08, 0, 2.9, -.6)), -2.6, 0, .1), blade = put(box(.1, 1.3, 1.1, metal("#e4ece8", { rough: .12 }), .02), -2.66, 2.1, .1); tag(shell, "shell", L(1, "shell") - .2, 1e9, { y: 3.3 }); shell.tall = 3.3;
    move(blade, { y: 1.75 }, L(1, "cuts") - .35, .3); move(blade, { y: .4 }, L(1, "cuts") + .02, .13, "in"); move(blade, { y: 2.1 }, L(1, "space"), .6);
    const line = put(plate("ls photos", C.sun, .38), -7, .3, 1.7); show(line, L(0, "Enter") - .1, "pop"); move(line, { x: -2.6, z: .5, y: .34 }, L(0, "What") - .1, 1.4); line.gone = L(1, "cuts") + .1;
    const ls = put(plate("ls", C.sun, .38), -3.3, .34, .5), arg = put(plate("photos", C.sun, .38), -2.05, .34, .5); for (const o of [ls, arg]) show(o, L(1, "cuts") + .1, "none"); move(ls, { x: -3.55 }, L(1, "cuts") + .1, .4, "back"); move(arg, { x: -1.75 }, L(1, "cuts") + .1, .4, "back");
    tag(ls, "program", L(1, "program") - .2, L(2) - .3, { quiet: 1 }); tag(arg, "what to work on", L(1, "photos"), L(2) - .3, { quiet: 1, y: .5 });
    // PATH: a row of cupboards, one after another
    const places = [["/usr/local/bin", false], ["/usr/bin", true]].map(([n, yes], i) => { const g = put(group(box(2.2, 2.2, 1.3, enamel("#618373"), .08), box(1.7, 1.65, .1, mat("#111d17"), .03, 0, .2, .61)), .5 + i * 2.4, 0, -.7), door = group(box(1.7, 1.65, .1, enamel("#8aae9d"), .04, .85, 0, 0), ball(.07, metal(C.brass), 1.5, .8, .09)); put(door, -.85, .2, .68, g); g.tall = 2.1; tag(g, n, L(2, "folder") + i * .3, L(3) + .4, { mono: 1, x: i ? .25 : -.25 }); const at = L(2, "folder", 0) + .3 + i * 1.35; spin(door, { y: -1.9 }, at, .5, "out"); const say = tag(g, yes ? "here!" : "not here", at + .45, at + (yes ? 1.2 : 1.2), { y: yes ? 1.7 : 1.35, z: 1, color: yes ? C.mint : C.red }); void say; g.at = at; return g; });
    move(ls, { x: .5, y: .7, z: 1.1 }, L(2, "looks") - .1, .9); move(ls, { x: 2.9 }, places[1].at - .1, .5);
    const prog = put(app("gear", C.mint, 1.15), 2.9, .28, -.6); prog.scale.setScalar(.9); show(prog, places[1].at + .3, "pop"); hide(ls, places[1].at + .8, .3); hide(arg, L(2) + .3, .3); move(prog, { z: 1.2, y: 0 }, L(3) - .3, .6); move(prog, { x: 4.9 }, L(3, "starts"), .9); tag(prog, "ls", L(3) + .5, 1e9, { mono: 1, color: C.mint });
    // the kernel guards the disk
    const guard = put(booth("kernel", C.linux, { w: 2.5 }), 6.9, 0, -.7); const d = put(disk(), 10, 0, .1); d.busy = 0; to(d, { busy: 2.2 }, L(4), .3); to(d, { busy: .3 }, L(5), .5); tag(d, "disk", L(3, "disk"), 1e9, { y: -.55, z: 1.4 }); every(t => { d.plate.rotation.y = t * 9; }); void guard;
    const ask = put(plate("photos?", C.sun, .32), 4.9, 1.5, 1.4); show(ask, L(3, "asks") - .2, "pop"); move(ask, { x: 6.9, y: 1.45, z: .5 }, L(3, "asks") + .1, .7); move(ask, { x: 9.8, y: .8, z: .6 }, L(4) - .1, .7); hide(ask, L(4) + .6, .2);
    const ans = put(plate("beach.jpg cat.jpg", C.mint, .36), 9.8, .7, .8); show(ans, L(4, "answers") - .5, "pop"); move(ans, { x: 6.9, y: 1.45, z: .7 }, L(4, "answers") - .1, .7); move(ans, { x: 4, y: .3, z: 2.1 }, L(5) - .6, .7); move(ans, { x: -6.6, y: .3, z: 2 }, L(5) + .05, 1.5); hide(ans, L(5) + 1.4, .3);
  } },

  Tree: { poster: 14.3, play({ L, end }) {
    look({ x: 0, y: 2.75, far: 21.5, up: 13, turn: -8 }); look({ turn: 8 }, 0, end, "soft");
    const at = { "/": [0, 4.7, -1.6], home: [-3.6, 3.2, -.9], etc: [1.6, 3.2, -.9], usr: [5.2, 3.2, -.9], asha: [-3.6, 1.75, .1], photos: [-5.6, .55, 1], notes: [-1.6, .55, 1] }, up = { home: "/", etc: "/", usr: "/", asha: "home", photos: "asha", notes: "asha" }, P = {};
    Object.entries(at).forEach(([n, [x, y, z]], i) => { const g = put(group(box(n === "/" ? 1.7 : 1.9, .2, 1.25, enamel(n === "/" ? C.linux : "#719584"), .08), box(n === "/" ? 1.5 : 1.7, .04, .04, hot(n === "/" ? C.sun : C.linux, 1.6), .015, 0, .08, .625)), x, y, z), t = words(n, n === "/" ? .6 : .5, C.bone, { lit: .6 }); t.position.set(0, -.24, .7); g.add(t); show(g, .15 + i * .11, "drop"); P[n] = g;
      const post = rod(.045, y, metal(), x, 0, z); put(post, x, 0, z - .3); show(post, .15 + i * .11, "none"); });
    Object.entries(up).forEach(([k, u], i) => { const [a, b, c] = at[u], [x, y, z] = at[k], w = cable([[a, b, c + .2], [a + (x - a) * .5, b - .35 - (b - y) * .15, (c + z) / 2 + .2], [x, y + .2, z]], C.linux, { dark: 1, r: .045, grow: 0 }); scene.add(w); to(w, { grow: 1 }, .9 + i * .08, .6); });
    const you = put(person(C.sun, { head: enamel("#e8b48c", { coat: .1 }) }), at.photos[0], at.photos[1] + .2, at.photos[2]); you.scale.setScalar(.95); show(you, L(1) - .1, "drop"); tag(you, "you", L(1, "stand"), L(2), { color: C.sun, y: 1.6 });
    const go = (n, t, d = .62) => { const [x, y, z] = at[n]; move(you, { x, z }, t, d, "soft"); const from = you.last || at.photos[1], top = Math.max(from, y) + (n === "/" ? .75 : 1.1); to(you.position, { y: top }, t, d * .5, "out"); to(you.position, { y: y + .2 }, t + d * .5, d * .5, "in"); shine(P[n], t + d, .28, .2); shine(P[n], t + d + .5, 0, .5); you.last = y; };
    go("asha", L(2, "one")); go("home", L(3, "Up") - .1, .5); go("/", L(3, "Up") + .5, .5); go("etc", L(3, "down"), .6);
    const slash = L(4, "top") - .2; go("/", slash, .5); go("home", slash + .6, .4); go("asha", slash + 1.05, .4); go("notes", slash + 1.5, .45); go("asha", L(5, "takes") - .1, .6);
    // what is typed, and what pwd would say
    const rows = [[L(1, "P") - .2, "pwd", "/home/asha/photos"], [L(2) - .1, "cd ..", "/home/asha"], [L(3) - .1, "cd ../../etc", "/etc"], [L(4) - .1, "cd /home/asha/notes", "/home/asha/notes"], [L(5) - .1, "cd", "/home/asha"], [L(6), "pwd", "/home/asha"], [L(6, "L") - .1, "ls", "notes photos welcome.txt"]];
    const scr = put(monitor(panel(5.2, 1.75, (g, w, h, t) => { g.fillStyle = "#0d1813"; g.fillRect(0, 0, w, h); const r = rows.filter(r => t >= r[0]).pop(); if (!r) return; write(g, "$ " + r[1].slice(0, Math.floor((t - r[0]) * 16)), .25, .68, r[1].length > 17 ? .36 : .42, C.sun); if (t > r[0] + r[1].length / 16 + .35) write(g, r[2], .25, 1.38, r[2].length > 20 ? .32 : .38, C.mint); }, { key: t => Math.floor(t * 16), glow: 1.2 }), { lift: .4 }), 4.1, 0, 1.2); show(scr, L(1) + .1, "drop");
  } },

  Pipe: { poster: 19.5, play({ L, end }) {
    look({ x: .15, y: 1.95, far: 23.4, up: 11, turn: -7 }); look({ turn: 8 }, 0, end, "soft");
    const rows = ["asha,chai", "ravi,samosa", "zoya,chai", "omar,maggi", "lena,chai", "kabir,samosa"], items = rows.map(r => r.split(",")[1]), order = [...rows.keys()].sort((a, b) => items[a] < items[b] ? -1 : items[a] > items[b] ? 1 : a - b), col = { chai: C.sun, samosa: C.codes, maggi: C.mint }, Y = i => .25 + (5 - i) * .62;
    const X = [-6.35, -4.1, -2.05, 0, 2.05, 4.1];
    const M = ["cut", "sort", "uniq -c"].map((n, i) => { const g = put(machine(n), X[1 + i * 2], 0, 0); show(g, L(i + 1) - .35, "drop"); g.start = L(i + 1); g.stop = L(i + 1, 1) + .3; return g; }); void M;
    const head = put(sign("orders.csv", C.bone, .42, { up: 0 }), X[0], 4.1, 0); show(head, .4, "drop");
    const names = [], foods = [], sorted = [];
    rows.forEach((r, i) => { const [n, f] = r.split(","), a = put(plate(n + ",", C.bone, .34, { w: 1.3 }), X[0] - .72, Y(i), 0), b = put(plate(f, col[f], .34, { w: 1.5 }), X[0] + .7, Y(i), 0); show(a, .5 + i * .1, "drop"); show(b, .5 + i * .1, "drop"); names.push(a); foods.push(b);
      const at = L(1, "keeps") + i * .3; move(b, { x: X[2] }, at, .9); move(a, { x: X[1] - 1.75 }, at, .35); to(a.position, { y: Y(i) - .5, z: 1.1 }, at + .35, .35, "in"); spin(a, { z: -.5 }, at + .35, .3); hide(a, at + .42, .35); });
    order.forEach((i, k) => { const at = L(2, "puts") + k * .24; move(foods[i], { x: X[4], y: Y(k) }, at, 1); });
    const counts = Object.entries(items.reduce((a, w) => (a[w] = (a[w] || 0) + 1, a), {})).sort(); let k = 0;
    counts.forEach(([w, n], j) => { const at = L(3, "melts") - .2 + j * .55, y = 3.05 - j * 1.35; for (let m = 0; m < n; m++, k++) { const o = foods[order[k]]; move(o, { x: 6.95, y: y + .1 }, at + m * .16, .7); o.gone = at + m * .16 + .72; }
      const num = put(tile(" ", { w: .72, h: 1, color: C.bone, letters: "123" }), 5.75, y - .1, .1); show(num, at + .4, "pop"); for (let m = 1; m <= n; m++) num.flip(Math.max(at + .5, L(3, "counts") - 1.4) + m * .16, String(m), { color: w === "chai" ? C.sun : C.bone }); const p = put(plate(w, col[w], .4, { w: 1.7 }), 7.05, y + .08, .05); show(p, at + .7, "none"); if (w === "chai") { for (const o of [num, p]) { move(o, { z: .45 }, L(4, "chai") - .2, .4, "back"); shine(o, L(4, "chai") - .2, .55); } const c = put(cup(), 6.4, y + .95, .6); show(c, L(4, "chai") - .1, "drop"); } });
    // the one line, as it is typed
    const cmd = "cut -d, -f2 orders.csv | sort | uniq -c", t = put(plate(cmd, C.night, .4, { ink: C.sun, d: .2 }), -.6, .05, 2.1); show(t, L(4) - .2, "rise", .6);
  } },

  Rights: { poster: 18, play({ L, end }) {
    look({ x: 0, y: 2.7, far: 23.6, up: 11, turn: -6 }); look({ turn: 6 }, 0, end, "soft");
    const s = "rw-r-----", full = "rwxr-xr-x", v = [4, 2, 1], X = i => (i - 4) * 1.28 + (Math.floor(i / 3) - 1) * .75, U = 1.2;
    const desk = put(group(box(14, 3.2, .5, enamel("#517564"), .14)), 0, .25 + U, -.45); for (const x of [-5.6, 5.6]) desk.add(box(.4, 1.6, .4, metal(), .06, x, -1.5, 0)); show(desk, .1, "rise", .7);
    const line = put(board("-" + s, { w: .56, h: .82, color: C.bone, letters: "rwx-" }), -1.65, 4.75, -.3); show(line, .3, "drop"); const nm = put(plate("report.txt", C.bone, .44), 3.75, 4.85, -.3); show(nm, .5, "drop");
    [...s].forEach((c, i) => { const t = put(toggle(0, { s: 1.25, color: C.linux }), X(i), 1.05 + U, -.05); show(t, L(0, "Nine") - .4 + i * .07, "pop"); if (c !== "-") to(t, { on: 1 }, L(0, "switches") - .1 + i * .08, .25); else if (full[i] !== "-") to(t, { on: 1 }, L(5, "Switch") + .3 + i * .09, .25);
      const l = words("rwx"[i % 3], .5, C.bone, { kind: "mono", lit: .7 }); put(l, X(i), 2.62 + U, -.08); show(l, L(0, "Nine") - .3 + i * .07, "pop"); const n = words(v[i % 3], .56, C.sun, { lit: .7 }); put(n, X(i), .68 + U, .02); show(n, L(2, ["four", "two", "one"][i % 3]) - .1 + Math.floor(i / 3) * .08, "pop"); });
    ["owner", "group", "everybody"].forEach((w, g) => { const c = [C.sun, C.mint, C.web][g], b = put(box(3.7, .07, .07, hot(c, 2), .02), X(g * 3 + 1), 3.13 + U, -.05); show(b, L(1, w) - .1, "pop"); const p = put(sign(w, c, .42, { up: 0 }), X(g * 3 + 1), 3.05 + U, -.15); show(p, L(1, w) - .1, "pop"); });
    line.position.y = 6; nm.position.y = 6.08;
    [6, 4, 0].forEach((n, g) => { const d = put(tile("0", { w: 1, h: 1.35, color: C.mint, letters: "0123456" }), X(g * 3 + 1), .02, .7); show(d, L(3, "Add") - .2 + g * .1, "drop"); d.flip(L(3, "group") - .3 + g * .35, String(n), { turns: 6 }); d.flip(L(5, "number") + g * .15, "755"[g], { turns: 4 }); });
    const sums = put(plate("4   2   1   4+2=6   4+1=5   2+1=3   4+2+1=7", C.night, .42, { ink: C.sun }), 0, 6.08, .3); show(sums, L(4, "Because"), "drop"); hide(sums, L(5) - .2);
    line.say(L(5, "number") - .2, "-" + full, { step: .04 });
  } },

  Deleted: { poster: 8, play({ L, end }) {
    look({ x: -.1, y: 1.55, far: 20, up: 13, turn: 7 }); look({ turn: -7 }, 0, end, "soft");
    const cab = put(drawers(1, 2, { w: 2.7, h: 1.35, d: 1.6 }), -5.2, 0, -.5), dr = cab.drawer[0]; move(dr, { z: dr.position.z + .75 }, .5, .7); show(cab, .1, "drop"); tag(cab, "folder", 1, 1e9);
    const card = put(plate("plan.txt", C.sun, .46, { d: .1 }), -5.2, 1.6, 1.32); show(card, L(0, "name") - .1, "drop");
    const base = put(slab(4, 2.5, "#3e544a", { edge: C.mint }), 4.6, 0, 0), data = put(group(box(3.3, 1.3, .8, mat("#1f5e4c", { rough: .15, coat: 1, glow: .25 }), .1)), 4.6, .16, 0), tx = words("meet at noon\nby the mill", .42, C.bone, { kind: "mono", lit: .7 }); tx.position.set(0, .66, .41); data.add(tx); data.tall = 1.3; show(base, .2, "drop"); tag(base, "disk", 1, 1e9, { y: 1.7 }); show(data, L(0, "data") - .1, "pop");
    const w1 = cable([[-4, 1.95, 1.32], [-1, 1, 1.3], [2.9, .85, .3]], C.sun, { grow: 0 }); scene.add(w1); to(w1, { grow: 1 }, L(0, "data") + .2, .7);
    const prog = put(app("text", C.web, 1.5), -.2, 0, -2.2); show(prog, L(1) - .1, "drop"); tag(prog, "a program", L(1, "program"), L(5, "lets") + .3); const w2 = cable([[.5, 1, -1.9], [1.8, 2.3, -1.2], [4.2, 1.4, -.2]], C.web, { grow: 0 }); scene.add(w2); to(w2, { grow: 1 }, L(1, "opens"), .8);
    // rm: the scissors only cut the name
    const cut = put(group(), -2.2, 2.9, 1.3); for (const s of [-1, 1]) { const b = group(box(.26, 1.7, .07, metal("#e8f0ec", { rough: .5, metal: .3 }), .03, 0, 0, s * .04), ring(.32, .1, enamel(C.ember), s * -.2, -.4, s * .03)); cut.add(b); spin(b, { z: s * .55 }, L(2) - .1, .4); spin(b, { z: s * .04 }, L(2, "takes") + .35, .18, "in"); } cut.rotation.z = Math.PI; cut.tall = 0; show(cut, L(2) - .2, "drop"); tag(cut, "rm plan.txt", L(2) - .1, L(2, 1) + .3, { mono: 1, color: C.sun, y: -1 }); move(cut, { y: 2.3 }, L(2, "takes"), .4); hide(cut, L(2, 1) + .1);
    to(w1, { grow: 0 }, L(2, "takes") + .5, .6, "in"); move(card, { y: .06, x: -2.6, z: 2 }, L(2, "takes") + .55, .7, "in"); spin(card, { x: -1.45, z: .3 }, L(2, "takes") + .55, .7, "in"); hide(card, L(3) - .1, .4);
    tag(cab, "not here", L(3, "gone") - .3, L(4), { y: -.6, z: 1.6, color: "#ff8a7d" }); shine(data, L(3, "still") - .1, .7); shine(data, L(4) + .2, .28, 1);
    const lap = put(laptop(terminal(4.3, 1.6, [[L(4) + .1, "$ cat /proc/PID/fd/5", C.sun, 2], [L(4, "read"), "meet at noon", C.mint], [L(4, "read") + .25, "by the mill", C.mint]], { size: .29 })), -1.8, 0, 1.2); lap.scale.setScalar(.92); show(lap, L(4) - .3, "drop");
    to(w2, { grow: 0 }, L(5, "lets") - .1, .6, "in"); hide(prog, L(5, "lets") + .35, .4); to(data.scale, { x: 1.06, y: .02, z: 1.06 }, L(5, "data") - .15, .6, "in"); hide(data, L(5, "data") + .35, .1); hide(lap, L(5) - .2, .4);
  } },

  Vanish: { poster: 12, play({ L, end }) {
    look({ x: -.7, y: 2, far: 22.5, up: 11, turn: -8 }); look({ turn: -2, x: -.6 }, 1, L(3) - 1, "soft"); look({ x: .4, turn: 5, far: 22.5 }, L(3) - .2, 2); look({ x: 0, turn: -4, far: 23.5 }, L(5) - .3, 2); look({ turn: 3 }, L(5) + 1.8, 7, "soft");
    // the film: a wall of small pictures, a sunset over hills
    const N = 9, M = 5, cells = [], pic = K.canvas(9, 5, (g, w, h) => { const s = g.createLinearGradient(0, 0, 0, h); s.addColorStop(0, "#3a1e6e"); s.addColorStop(.45, "#ff5c86"); s.addColorStop(.72, "#ffc64d"); g.fillStyle = s; g.fillRect(0, 0, w, h); g.fillStyle = "#fff3d0"; g.beginPath(); g.arc(6.1, 2.7, .75, 0, 7); g.fill(); for (const [c, y, a, f] of [["#3a7056", 3.3, .5, .9], ["#274d3b", 3.8, .45, 1.5], ["#173326", 4.35, .25, 2.2]]) { g.fillStyle = c; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += .1) g.lineTo(x, y + a * Math.sin(x * f + y * 3)); g.lineTo(w, h); g.fill(); } g.fillStyle = "#fff"; for (let i = 0; i < 26; i++) g.fillRect(i * 1.37 % 9, i * .61 % 1.7, .035, .035); }, 160);
    const home = [], put9 = (g, s) => { for (let i = 0; i < N * M; i++) { const c = i % N, r = Math.floor(i / N), q = new THREE.PlaneGeometry(.86, .86), uv = q.attributes.uv; for (let k = 0; k < 4; k++) uv.setXY(k, (c + uv.getX(k)) / N, 1 - (r + 1 - uv.getY(k)) / M); const f = new THREE.Mesh(q, new THREE.MeshBasicMaterial({ map: pic, color: "#e6dcd6" })); f.position.set(0, .47, .13); const b = group(box(.94, .94, .24, enamel("#1c2f26"), .05), f); b.position.set((c - (N - 1) / 2) * s, (M - 1 - r) * s, 0); g.add(b); home.push(b); } };
    const wall = put(group(), 0, .12, -.6); wall.scale.setScalar(.9); put9(wall, 1); const base = put(slab(9, 1.6, C.plum, { edge: C.linux }), -.2, 0, -.6); base.position.y = -.05; void base; const blocks = home.splice(0); blocks.forEach((b, i) => show(b, .15 + (i % N) * .05 + Math.floor(i / N) * .06, "drop", .5)); wall.tall = 5.1; tag(wall, "the film", 1.6, L(1), { y: 5 });
    // nine tenths go, in no order anybody chose
    let seed = 5; const rank = blocks.map((_, i) => [(seed = seed * 16807 % 2147483647), i]).sort((a, b) => a[0] - b[0]).map(x => x[1]), lost = rank.slice(0, 41), t0 = L(2) + .1, t1 = L(2, "gone"); blocks.forEach((b, i) => { const k = lost.indexOf(i); if (k < 0) return; const at = t0 + (k / 41) ** .7 * (t1 - t0); paint(b.children[0], C.ember, at - .2, .2); to(b.position, { z: 1.4 + (i % 3) * .5, y: b.position.y - 1 }, at, .55, "in"); spin(b, { x: 1.2, z: (i % 5 - 2) * .4 }, at, .55, "in"); to(b.scale, { x: .001, y: .001, z: .001 }, at + .15, .42, "in"); });
    const cmd = put(plate("$ rm -r ...", C.night, .5, { ink: C.sun, d: .2 }), -.2, .05, 1.6); show(cmd, L(1, "delete") - .5, "rise"); hide(cmd, L(3) - .2);
    const pc = put(board("100%", { w: .62, h: .9, color: C.mint }), -6.5, 1.4, .4); show(pc, L(2) - .3, "drop"); for (let i = 1; i <= 9; i++) pc.say(t0 + ((i / 9) ** 1.43) * (t1 - t0), String(100 - i * 10).padStart(3) + "%", { step: 0, color: i > 5 ? C.red : C.sun, each: .1 }); tag(pc, "left", L(2), 1e9, { quiet: 1 });
    const bk = put(rack(7), 6.6, 0, .1); bk.dead = 0; to(bk, { dead: 1 }, L(3, "stopped"), .05); show(bk, L(3) - .2, "drop"); tag(bk, "backup", L(3, "backups") - .2, L(5)); const no = put(sign("failed", C.red, .5, { ink: C.bone }), 6.6, 0, 1.5); show(no, L(3, "stopped") + .1, "drop"); hide(no, L(4) - .2); hide(bk, L(4) - .3);
    const hm = put(house(C.bone, { w: 2.2, h: 1.5, d: 1.4 }), 6.6, 0, -.4); show(hm, L(4) - .1, "drop"); tag(hm, "home", L(4, "home") - .2, L(4, "copy") - .2); const lp = put(laptop(panel(1.7, 1.05, g => { g.drawImage(pic.image, 0, 0, 1.7, 1.05); }, { glow: 1.1 })), 6.5, 0, 1); lp.scale.setScalar(.85); show(lp, L(4, "copy") - .3, "drop"); tag(lp, "a copy", L(4, "copy") - .1, 1e9, { color: C.mint, y: 3.1 });
    // and back they fly
    const way = cable([[5.6, .7, 1], [3.6, 3.4, 2], [0, 2.6, .4]], C.mint, { grow: 0 }); lost.forEach((i, k) => { const b = blocks[i], at = L(5) - .1 + k * .035, x = (i % N - 4), y = M - 1 - Math.floor(i / N); to(b.position, { x: 6.2, y: .4, z: 1.6 }, at - .3, .02); to(b.rotation, { x: 0, z: 0 }, at - .3, .02); to(b.scale, { x: 1, y: 1, z: 1 }, at, .4, "out"); to(b.position, { x, z: 0 }, at, .8, "soft"); to(b.position, { y: y + 1.5 }, at, .4, "out"); to(b.position, { y }, at + .4, .4, "in"); paint(b.children[0], "#1c2f26", at, .3); }); void way;
    for (let i = 1; i <= 9; i++) pc.say(L(5) + .2 + i * .16, String(10 + i * 10).padStart(3) + "%", { step: 0, color: C.mint, each: .08 });
  } },
};
