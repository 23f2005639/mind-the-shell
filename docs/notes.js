// Mind the Shell: copy buttons, videos that load only when asked for, the station you are at, and the small tools.
"use strict";
const $$ = (s, e = document) => [...e.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const abc = "abcdefghijklmnopqrstuvwxyz";

document.addEventListener("click", async e => {
  const copy = e.target.closest("[data-copy]"), yt = e.target.closest("[data-yt]");
  if (copy) {
    try { await navigator.clipboard.writeText(copy.dataset.copy); copy.textContent = "Copied"; } catch { copy.textContent = "Select it by hand"; }
    setTimeout(() => copy.textContent = "Copy", 1600);
  }
  if (yt && !e.ctrlKey && !e.metaKey && !e.shiftKey) {  // YouTube hears of you only when you press play
    e.preventDefault();
    const f = document.createElement("iframe");
    f.src = `https://www.youtube-nocookie.com/embed/${yt.dataset.yt}?autoplay=1`;
    f.title = yt.querySelector("b").textContent;
    f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    f.referrerPolicy = "strict-origin-when-cross-origin";
    yt.replaceWith(f);
    f.focus();
  }
});

// films: the play button and the slider stand under the picture, because the story is told at its lower edge
$$(".film").forEach(f => {
  const v = f.querySelector("video"), bar = document.createElement("div");
  bar.className = "bar";
  const icon = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`, clock = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  const loud = icon("M4 9v6h4l5 4V5L8 9zM16 8.5a5 5 0 0 1 0 7M18.7 5.8a9 9 0 0 1 0 12.4"), quiet = icon("M4 9v6h4l5 4V5L8 9zM16.5 9.5l5 5M21.5 9.5l-5 5");
  bar.innerHTML = `<button type="button">Play the film</button><input type="range" min="0" max="1000" value="0" aria-label="Position in the film"><span class="left">${clock(v.dataset.seconds)}</span><button type="button" class="small" aria-label="Sound" aria-pressed="true">${loud}</button><button type="button" class="small" aria-label="Full screen">${icon("M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5")}</button>`;
  v.after(bar);
  v.controls = false;
  const [b, r, left, sound, full] = bar.children, go = () => v.paused ? v.play() : v.pause();
  b.onclick = v.onclick = go;
  r.oninput = () => { if (v.duration) v.currentTime = r.value / 1000 * v.duration; };
  v.ontimeupdate = () => { r.value = v.currentTime / v.duration * 1000 || 0; left.textContent = clock((v.duration || v.dataset.seconds) - v.currentTime); };
  sound.onclick = () => { const off = !v.muted; $$(".film").forEach(o => { o.querySelector("video").muted = off; const s = o.querySelector("[aria-label=Sound]"); s.innerHTML = off ? quiet : loud; s.setAttribute("aria-pressed", !off); }); };
  full.onclick = () => (v.requestFullscreen || v.webkitEnterFullscreen)?.call(v);
  v.onplay = () => { b.textContent = "Pause"; $$(".film video").forEach(o => o !== v && o.pause()); };
  v.onpause = () => { b.textContent = v.ended ? "Play it again" : "Go on"; };
  v.onerror = v.querySelector("source").onerror = () => { b.textContent = "The film did not load"; };
});

// the king's sign turns only while you look at it, and never for people who asked for less motion or save data
const king = document.querySelector(".hero video");
if (king && !matchMedia("(prefers-reduced-motion: reduce)").matches && !navigator.connection?.saveData) {
  king.style.opacity = 0;
  king.oncanplay = () => { king.style.opacity = 1; };
  new IntersectionObserver(([e]) => { if (e.isIntersecting) { king.src ||= king.dataset.src; king.play().catch(() => {}); } else king.pause(); }).observe(king);
}

// the rail shows where you are
const stops = $$(".stop"), rail = Object.fromEntries($$(".rail a").map(a => [a.hash.slice(1), a.parentElement]));
if (stops.length) {
  const look = () => {
    const now = stops.filter(s => s.getBoundingClientRect().top < innerHeight * .35).pop() || stops[0];
    for (const [id, li] of Object.entries(rail)) { li.classList.toggle("here", id === now.id); li.firstChild.toggleAttribute("aria-current", id === now.id); }
  };
  let wait; addEventListener("scroll", () => { wait ||= requestAnimationFrame(() => { wait = 0; look(); }); }, { passive: true });
  look();
}

const tools = {
  path(box) {
    const tree = { "/": ["etc", "home", "usr"], "/etc": ["hostname"], "/usr": ["bin"], "/usr/bin": ["cat", "ls"], "/home": ["asha"], "/home/asha": ["notes", "photos", "welcome.txt"], "/home/asha/notes": ["todo.txt"], "/home/asha/photos": ["beach.jpg", "cat.jpg"] };
    const files = { "/etc/hostname": "tiny-shell", "/home/asha/welcome.txt": "Look into notes.", "/home/asha/notes/todo.txt": "1. learn cd  2. eat  3. learn cd again" };
    const home = "/home/asha"; let at = home, back = home;
    box.innerHTML = `<output class="screen" aria-live="polite"></output><label><span>Type here: ls, cd photos, cd .., pwd, cat welcome.txt</span><input type="text" autocomplete="off" autocapitalize="none" spellcheck="false"></label>`;
    const out = box.querySelector("output"), inp = box.querySelector("input");
    const show = p => p.replace(home, "~");
    const walk = p => {
      const full = p[0] === "~" ? home + p.slice(1) : p[0] === "/" ? p : at + "/" + p, r = [];
      for (const x of full.split("/")) if (x === "..") r.pop(); else if (x && x !== ".") r.push(x);
      return "/" + r.join("/");
    };
    const isFile = p => { const i = p.lastIndexOf("/"); return !tree[p] && (tree[p.slice(0, i) || "/"] || []).includes(p.slice(i + 1)); };
    const run = line => {
      const [cmd, ...a] = line.trim().split(/\s+/), t = a.find(x => x[0] !== "-");
      const p = t === undefined ? at : walk(t);
      if (cmd === "pwd") return at;
      if (cmd === "ls") return tree[p] ? tree[p].join("  ") : isFile(p) ? t : `ls: cannot access '${t}': No such file or directory`;
      if (cmd === "cd") {
        const to = t === undefined && a[0] !== "-" ? home : a[0] === "-" ? back : p;
        if (tree[to]) { back = at; at = to; return ""; }
        return `bash: cd: ${t}: ${isFile(to) ? "Not a directory" : "No such file or directory"}`;
      }
      if (cmd === "cat") return t === undefined ? "cat waits for a file name. Try: cat welcome.txt" : files[p] || (tree[p] ? `cat: ${t}: Is a directory` : isFile(p) ? "(a lot of unreadable signs: this is not a text)" : `cat: ${t}: No such file or directory`);
      if (cmd === "clear") { out.innerHTML = ""; return ""; }
      if (/^cd\.\.?/.test(cmd)) return `bash: ${cmd}: command not found   (one space is missing: cd ..)`;
      return cmd ? `bash: ${cmd}: command not found   (this one is tiny: it knows ls, cd, pwd and cat)` : "";
    };
    const say = (cls, s) => { if (s) out.insertAdjacentHTML("beforeend", `<span class="${cls}">${esc(s)}</span>\n`); };
    say("d", "You are asha, at home. ~ is short for /home/asha.");
    inp.onkeydown = e => {
      if (e.key !== "Enter") return;
      say("y", `${show(at)}$ ${inp.value}`); say("", run(inp.value)); inp.value = ""; out.scrollTop = out.scrollHeight;
    };
  },
  rights(box) {
    const who = ["Owner", "Group", "Everybody"], on = [1, 1, 0, 1, 0, 0, 1, 0, 0];
    box.innerHTML = `<div class="row">${who.map((w, g) => `<fieldset><legend>${w}</legend>${[..."rwx"].map((c, i) => `<button type="button" class="key" data-i="${g * 3 + i}" aria-label="${w}: ${["read", "write", "run"][i]}">${c}<small>${[4, 2, 1][i]}</small></button>`).join("")}</fieldset>`).join("")}</div><output aria-live="polite"></output>`;
    const draw = () => {
      $$(".key", box).forEach((b, i) => b.setAttribute("aria-pressed", !!on[i]));
      const n = [0, 1, 2].map(g => on[g * 3] * 4 + on[g * 3 + 1] * 2 + on[g * 3 + 2]).join("");
      const note = { 644: "The usual one for texts.", 755: "The usual one for programs and folders.", 600: "Only you. For keys and diaries.", 777: "Everybody may do everything. Almost never a good idea.", "000": "Nobody may do anything. Except root." }[n] || "";
      box.querySelector("output").innerHTML = `<span class="big">${n}</span><br><span class="y">chmod ${n} file</span><br>-${on.map((v, i) => v ? "rwx"[i % 3] : "-").join("")}<br><span class="d">${note || "&nbsp;"}</span>`;
    };
    box.onclick = e => { const b = e.target.closest(".key"); if (b) { on[b.dataset.i] ^= 1; draw(); } };
    draw();
  },
  byte(box) {
    const on = [0, 1, 0, 0, 0, 0, 0, 1];
    box.innerHTML = `<div class="row"><fieldset><legend>Eight switches</legend>${on.map((_, i) => `<button type="button" class="key" data-i="${i}" aria-label="${2 ** (7 - i)}"></button>`).join("")}</fieldset></div><output aria-live="polite"></output>`;
    const draw = () => {
      $$(".key", box).forEach((b, i) => { b.setAttribute("aria-pressed", !!on[i]); b.innerHTML = `${on[i]}<small>${2 ** (7 - i)}</small>`; });
      const n = parseInt(on.join(""), 2), sum = on.map((v, i) => v && 2 ** (7 - i)).filter(Boolean).join(" + ") || "0";
      const c = n === 32 ? "a space" : n > 32 && n < 127 ? esc(String.fromCharCode(n)) : "not a letter";
      box.querySelector("output").innerHTML = `<span class="big">${c}</span><br>${sum}${sum === String(n) ? "" : " = " + n}<br><span class="d">hex ${n.toString(16).padStart(2, "0")}, octal ${n.toString(8).padStart(3, "0")}</span>`;
    };
    box.onclick = e => { const b = e.target.closest(".key"); if (b) { on[b.dataset.i] ^= 1; draw(); } };
    draw();
  },
  caesar(box) {
    const move = (s, k) => s.replace(/[a-z]/gi, c => { const n = abc[(abc.indexOf(c.toLowerCase()) + k + 26) % 26]; return c < "a" ? n.toUpperCase() : n; });
    box.innerHTML = `<label><span>A message, already locked. Or type your own.</span><input type="text" value="Aol ayhpu dhpaz mvy uvivkf" maxlength="120" spellcheck="false"></label><label><span>Turn back by <b class="y">0</b></span><input type="range" min="0" max="25" value="0"></label><output aria-live="polite"></output>`;
    const [t, r] = $$("input", box), draw = () => { box.querySelector("b").textContent = r.value; box.querySelector("output").innerHTML = `<span class="m">${esc(move(t.value, -r.value))}</span>`; };
    t.oninput = r.oninput = draw; draw();
  },
  hash(box) {
    box.innerHTML = `<label><span>Any text</span><input type="text" value="kite" maxlength="200" spellcheck="false"></label><output></output>`;
    const t = box.querySelector("input"), out = box.querySelector("output"); let old = "", turn = 0;
    const draw = async () => {
      const mine = ++turn, raw = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t.value));
      if (mine !== turn) return;
      const h = [...new Uint8Array(raw)].map(b => b.toString(16).padStart(2, "0")).join(""), n = [...h].filter((c, i) => c !== old[i]).length;
      out.innerHTML = [...h].map((c, i) => old && c !== old[i] ? `<span class="y">${c}</span>` : c).join("") + `<br><span class="d">SHA-256, always 64 signs.${old && n ? ` That change moved ${n} of them.` : ""}</span>`;
      old = h;
    };
    if (crypto.subtle) { t.oninput = draw; draw(); } else out.textContent = "Your browser only does this on https pages. In the machine: echo -n kite | sha256sum";
  },
  sql(box) {
    const dishes = [["chai", 10, 0], ["samosa", 15, 0], ["maggi", 30, 0], ["the cook's own cake", 0, 1]];
    const tries = ["chai", "chai'", "' OR 1=1", "' OR 1=1 --", "' OR name='maggi' --"];
    box.innerHTML = `<label><span>Search for a dish</span><input type="text" value="chai" maxlength="60" autocomplete="off" autocapitalize="none" spellcheck="false"></label><div class="row">${tries.map(t => `<button type="button" class="try">${esc(t)}</button>`).join("")}</div><output aria-live="polite"></output>`;
    const inp = box.querySelector("input"), out = box.querySelector("output");
    // A toy, not a database: it understands  name = '..', 1=1 and hidden = 0, joined by AND and OR, and the comment --
    const ask = q => {
      let s = `name = '${q}' AND hidden = 0`, code = "", texts = [], i = 0;
      while (i < s.length) {
        if (s.startsWith("--", i)) break;
        if (s[i] === "'") { const e = s.indexOf("'", i + 1); if (e < 0) return null; texts.push(s.slice(i + 1, e)); code += ` "${texts.length - 1}" `; i = e + 1; } else code += s[i++];
      }
      const parts = code.trim().split(/\s+or\s+/i).map(o => o.split(/\s+and\s+/i).map(p => p.trim()));
      const val = (w, d) => /^"\d+"$/.test(w) ? texts[w.slice(1, -1)] : /^\d+$/.test(w) ? +w : { name: d[0], price: d[1], hidden: d[2] }[w.toLowerCase()];
      const rows = []; let bad = false;
      for (const d of dishes) if (parts.map(o => o.map(p => { const m = p.match(/^(\S+)\s*=\s*(\S+)$/) || p.match(/^([^=\s]+)=([^=\s]+)$/); const a = m && val(m[1], d), b = m && val(m[2], d); if (!m || a === undefined || b === undefined) { bad = true; return false; } return a === b; }).every(Boolean)).some(Boolean)) rows.push(d);
      return bad ? null : rows;
    };
    const draw = () => {
      const q = inp.value, cut = q.indexOf("--"), rows = ask(q), rest = `' AND hidden = 0`;
      out.innerHTML = `SELECT name FROM dishes<br>WHERE name = '<span class="y">${esc(q)}</span>${cut < 0 || !q.slice(0, cut).includes("'") ? rest : `<span class="d">${rest}</span>`}<br><br>` +
        (rows === null ? `<span class="r">Database error near your text</span>` : rows.length ? rows.map(d => `<span class="${d[2] ? "y" : "m"}">${esc(d[0])}</span>${d[2] ? " (hidden!)" : ""}`).join("<br>") : `<span class="d">Nothing found.</span>`);
    };
    inp.oninput = draw; box.onclick = e => { if (e.target.matches(".try")) { inp.value = e.target.textContent; draw(); } }; draw();
  },
  zones(box) {
    const z = [["New York", "America/New_York"], ["London", "Europe/London"], ["Nairobi", "Africa/Nairobi"], ["Dubai", "Asia/Dubai"], ["India", "Asia/Kolkata"], ["Tokyo", "Asia/Tokyo"], ["Sydney", "Australia/Sydney"]];
    box.innerHTML = `<label><span>Your clock in India shows <b class="y"></b></span><input type="range" min="0" max="95" value="94"></label><div class="clocks"></div>`;
    const r = box.querySelector("input"), day = new Date(); day.setUTCHours(0, 0, 0, 0);
    const draw = () => {
      const t = new Date(day.getTime() + (r.value * 15 - 330) * 6e4), at = (zone, o) => new Intl.DateTimeFormat("en-GB", { timeZone: zone, ...o }).format(t), hm = { hour: "2-digit", minute: "2-digit" };
      box.querySelector("b").textContent = at("Asia/Kolkata", hm);
      box.querySelector(".clocks").innerHTML = [["UTC", "UTC"], ...z].map(([n, k]) => { const h = +at(k, { hour: "2-digit", hourCycle: "h23" }); return `<div>${n}<b>${at(k, hm)}</b><span class="d">${at(k, { weekday: "short" })}, ${h < 6 ? "asleep" : h < 10 ? "breakfast" : h < 12 ? "morning" : h < 14 ? "lunch" : h < 18 ? "afternoon" : h < 22 ? "evening" : "night"}</span></div>`; }).join("");
    };
    r.oninput = draw; draw();
  }
};
$$("[data-demo]").forEach(b => tools[b.dataset.demo](b));

// the tools, the film buttons and then the fonts move things, so aim at the asked-for station again, unless the reader has moved
if (location.hash) {
  let moved = false;
  for (const e of ["wheel", "touchmove", "keydown", "pointerdown"]) addEventListener(e, () => { moved = true; }, { once: true, passive: true });
  const aim = () => moved || document.getElementById(location.hash.slice(1))?.scrollIntoView();
  aim();
  document.fonts.ready.then(aim);
  addEventListener("load", aim);
}
