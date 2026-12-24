// The planets in the story on the home page, live: they turn, their clouds drift, two of them crash, and rocks fly out.
// Everything stands exactly where Blender put it for the still pictures (world-*.webp), so the page can show those first,
// and keeps them on a device without WebGL 2, or when this runs too slowly there. notes.js loads it on the first scroll.
const film = document.querySelector(".film"), stage = film.querySelector(".stage"), pics = [...film.querySelectorAll(".pic img")];
const A = "art/", rad = Math.PI / 180;
const add = (a, b, k = 1) => a.map((v, i) => v + b[i] * k), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], unit = a => a.map(v => v / Math.hypot(...a));
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const clamp = v => Math.min(1, Math.max(0, v)), soft = v => (v = clamp(v)) * v * (3 - 2 * v);
const turned = (x, y, z) => {  // Blender's rotation, as columns
  const [a, b, c] = [x, y, z].map(v => v * rad), [ca, sa, cb, sb, cc, sc] = [a, b, c].flatMap(v => [Math.cos(v), Math.sin(v)]);
  return [cb * cc, cb * sc, -sb, sa * sb * cc - ca * sc, sa * sb * sc + ca * cc, sa * cb, ca * sb * cc + sa * sc, ca * sb * sc - sa * cc, ca * cb];
};
const axis = unit([.60, -.06, .80]), side = unit(cross(axis, [0, 0, 1])), up2 = cross(axis, side);  // the line between the two worlds, and the plane they meet in
const SHOTS = [
  { eye: [0, -4, 0], to: [0, 0, 0], lens: 40, shift: 0, shade: 1, sun: [0, 0, 1], rocks: 46, from: [.92, -.3, -.60], near: 0, far: 1, thick: .1, size: [.0035, .010] },
  { eye: [0, -4.7, .3], to: [.05, 0, 0], lens: 46, shift: -.17, sun: [-.80, -.36, .44], turn: [4, 16, -168] },
  { eye: [.10, -3.7, .12], to: [.03, 0, .02], lens: 50, shade: 1, roll: 2, shift: -.13, sun: [-.86, -.06, .40], turn: [-28, 34, 150], turn2: [150, 18, 35], rocks: 190, from: [0, 0, 0], near: .12, far: 1.9, thick: .16, size: [.004, .036] },
  { eye: [0, -4.7, .3], to: [.05, 0, 0], lens: 46, shift: -.17, sun: [-.80, -.36, .44], turn: [4, 16, -168], rocks: 90, from: [-1.78, 1.2, .70], near: .20, far: .95, thick: .10, size: [.003, .020] },
  { eye: [0, -4.6, .45], to: [0, 0, 0], lens: 46, shift: -.19, sun: [-.78, -.42, .50], turn: [12, 8, 130] },
];

const LOOK = `#version 300 es
precision highp float; precision highp sampler2D;
uniform vec4 box; uniform vec2 size; uniform vec3 eye, eye0, sun; uniform mat3 cam, cam0, turn, turn2; uniform float lens, shift, T, S, gap, spin, dim, tall;
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float ramp(float v, float a, float b){ float t = clamp((v - a) / (b - a), 0., 1.); return t * t * (3. - 2. * t); }
float hash(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float noise(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 e = vec2(0, 1);
  return mix(mix(mix(hash(i), hash(i + e.yxx), f.x), mix(hash(i + e.xyx), hash(i + e.yyx), f.x), f.y), mix(mix(hash(i + e.xxy), hash(i + e.yxy), f.x), mix(hash(i + e.xyy), hash(i + e.yyy), f.x), f.y), f.z); }
float ball(vec3 o, vec3 d, vec3 c, float r){ o -= c; float b = dot(o, d), h = b * b - dot(o, o) + r * r; return h < 0. ? -1. : -b - sqrt(h); }  // how far away the ball is, or -1`;

const PICTURE = shot => `${LOOK}
#define SHOT ${shot}
uniform sampler2D day, clouds, night, battle, lights, still, depth; uniform float alpha; out vec4 o;
// the film look of the Blender pictures: AgX, medium-high contrast, then the finishing
vec3 look(vec3 c, vec2 p){ c *= 1.42;
  c = mat3(.842479, .0423282, .0423757, .0784336, .8784686, .0784336, .0792237, .0791661, .879143) * max(c, 1e-7);
  c = clamp((log2(max(c, 1e-10)) + 12.47393) / 16.5, 0., 1.); vec3 q = c * c, r = q * q;
  c = 15.5 * r * q - 40.14 * r * c + 31.96 * r - 6.868 * q * c + .4298 * q + .1191 * c - .00232; c = pow(max(c, 0.), vec3(1.34)); c = max(mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, 1.22), 0.);
  c = mat3(1.19687900512, -.0528968517, -.0529716355, -.0980208811, 1.1519031299, -.0980434501, -.0990297440, -.0989611768, 1.1510736726) * c;
  c = pow(max(c, 0.), vec3(2.2)); c = c * (1. + c * .12) / (1. + c * .42) * 1.18; float l = dot(c, vec3(1. / 3.)); c = max(l + (c - l) * 1.05, 0.);
  p -= .5; c *= 1. - .55 * dot(p, p); c = clamp((pow(c, vec3(1. / 2.2)) - .035) / .965, 0., 1.); return c * (.86 + .14 * clamp(c * 3., 0., 1.)); }
vec3 air(vec3 e, vec3 d, vec3 c, float R, float H, vec3 blue, vec3 dusk, float power, float veil){  // light in the air around a planet: as in Blender
  vec3 near = e + d * dot(c - e, d) - c; float b = length(near) / R, in2 = max(1. - b * b, 0.); vec3 s = normalize(near - d * sqrt(in2) * R); float n = dot(s, sun);
  float thick = exp(-max(b - 1., 0.) / H) * min(veil / sqrt(max(in2, .0015)), 1.);
  return mix(blue, dusk, ramp(n, -.16, 0.) * ramp(n, .20, .03) * .45) * thick * pow(ramp(n, -.14, .42), 1.35) * power; }
vec2 place(vec3 n){ return vec2(atan(n.y, n.x) / 6.2831853 + .5, .5 - asin(clamp(n.z, -1., 1.)) / 3.14159265); }
float detail(float t, float face, float texels){ return log2(max(t * 36. / lens / box.z / sqrt(max(face, .06)) / 6.2831853 * texels, 1.)) ; }
vec3 earth(vec3 e, vec3 d, float t, vec3 c, mat3 m, float turned){
  vec3 N = normalize(e + d * t - c), n = N * m, s = sun * m; float nl = dot(N, sun), face = -dot(N, d), l = detail(t, face, 3072.) - .35, flatter = max(length(n.xy), .08);
  vec2 g = place(n) - vec2(turned, 0); vec3 east = vec3(-n.y, n.x, 0) / flatter, north = cross(n, east); vec2 to = vec2(dot(s, east) / flatter / 6.2831853, -dot(s, north) / 3.14159265);
  vec3 N2 = normalize(e + d * max(ball(e, d, c, 1.006), 0.) - c); vec2 w = place(N2 * m) - vec2(turned * 1.25, 0);   // the clouds are a shell of their own, and a little faster
  float cl = textureLod(clouds, w, l).r, near = textureLod(clouds, w + to * .010, l + .6).r, shade = textureLod(clouds, place(n) - vec2(turned * 1.25, 0) + to * .022, l + 1.2).r;
  vec3 a = lin(textureLod(day, g, l).rgb); float sea = ramp(a.b - a.r, .05, .12), open = ramp(textureLod(day, g, 5.5).b - textureLod(day, g, 5.5).r, .12, .30); a *= mix(vec3(1.25, 1.12, .95), vec3(.42, .92, 1.02), sea);
  vec3 light = vec3(5.6, 5.32, 4.93) / 3.14159, fill = vec3(.036, .052, .08) * .3 * max(dot(N, vec3(.636, -.742, -.212)), 0.), h = normalize(sun - d); float nh = max(dot(N, h), 0.), q = nh * nh * (.0130 - 1.) + 1.;
  vec3 col = a * (light * max(nl, 0.) * (1. - .62 * shade) + fill) + light * sea * open * max(nl, 0.) * (1. - shade) * .0034 / (q * q * 3.) * .34;
  col = mix(col, vec3(.92, .94, .97) * (light * max(nl + .02, 0.) * clamp(1.08 + (cl - near) * 2.4, .38, 1.5) + fill), cl * .96);
  float city = pow(lin(textureLod(night, g, max(l - .6, 0.)).rrr).r * 1.9, 1.6);
  return col + mix(vec3(1, .62, .28), vec3(1), .35) * city * ramp(nl, .10, -.12) * 7. * (1. - .8 * cl); }
vec3 blue(vec3 e, vec3 d, vec3 c){ return air(e, d, c, 1., .0085, vec3(.18, .42, 1.), vec3(1., .36, .12), 1.6, .055) + air(e, d, c, 1., .10, vec3(.5, .62, .8), vec3(.5, .4, .4), .020, .05); }
vec3 space(vec3 d){ vec3 col = vec3(0); for (float k = 0.; k < 2.; k++) { vec3 p = d * (70. + 60. * k), i = floor(p), f = fract(p) - .5; float h = hash(i + 7. * k); col += step(.988, h) * smoothstep(.16, .0, length(f + (hash(i + 3.) - .5) * .5)) * (h - .986) * 34. * mix(vec3(.7, .82, 1), vec3(1, .85, .7), hash(i + 5.)); } return col * .22; }
vec2 seen(vec3 w){ vec3 v = (w - eye0) * cam0; return vec2(.5 - shift + v.x / v.z * lens / 36., .5 - v.y / v.z * lens / 36. * 16. / 9.); }  // where the Blender camera saw this place
void main(){
  vec2 px = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y), p = (px - box.xy) / box.zw; vec3 col;
  vec3 d = normalize(cam * vec3((p.x - .5 + shift) * 36. / lens, (.5 - p.y) * 36. / lens * 9. / 16., 1));
#if SHOT == 0
  vec2 move = vec2(eye.x, -eye.z) * .075, q = p; for (int k = 0; k < 5; k++) q = p + move * (textureLod(depth, clamp(q, 0., 1.), 0.).r - .38);   // near parts move, the sky stays
  q = (q - .5) / 1.035 + .5; vec3 c0 = textureLod(still, clamp(q, 0., 1.), 0.).rgb; vec2 hand = (q - vec2(.80, .80)) * vec2(1., .55); float close = exp(-dot(hand, hand) * 34.);
  float fire = ramp(c0.g - max(c0.r, c0.b), .10, .42) * close; vec2 wave = vec2(noise(vec3(q * 26. + vec2(0, T * 1.9), T * .8)), noise(vec3(q * 21. + vec2(9., T * 2.3), T * .7))) - .5;
  c0 = mix(c0, textureLod(still, clamp(q + wave * vec2(.016, .034) * close, 0., 1.), 0.).rgb, ramp(close, .12, .5)); col = c0 * (1. + (noise(vec3(T * 2.6)) - .45) * (.16 * close + .75 * fire));
#elif SHOT == 2
  vec3 ax = normalize(vec3(.60, -.06, .80)), ca = -ax * (.996 + gap), cb = ax * (.996 + gap); float ta = ball(eye, d, ca, 1.), tb = ball(eye, d, cb, 1.); bool a = ta > 0. && (tb < 0. || ta < tb); float t = a ? ta : tb;
  float flat_ = dot(-eye, cam0[2]) / dot(d, cam0[2]), meet = length(eye + d * dot(-eye, d)); vec3 w = eye + d * (t > 0. ? t : flat_);
  float wound = ramp(length(w) + (noise(w * 6.) - .5) * .5, S * 9. + .55, S * 9. - .15); col = vec3(0);   // from the first touch on, Blender's broken ground, fire and rocks grow out of the point where they meet
  if (wound < 1.) { col = t > 0. ? (a ? earth(eye, d, t, ca, turn, gap * .16) : earth(eye, d, t, cb, turn2, -gap * .13)) : space(d);
    col += (a || t < 0. ? blue(eye, d, ca) : vec3(0)) + (!a || t < 0. ? blue(eye, d, cb) : vec3(0)); col += vec3(1., .34, .08) * exp(-meet * 5.) * .5 * exp(-gap * 9.); col = look(col, p); }
  if (wound > 0.) { vec3 c0 = textureLod(still, seen(w), 0.).rgb; float hot = ramp(c0.r - c0.b, .12, .6); c0 *= 1. + hot * (noise(w * 7. + vec3(0, 0, T * .9)) - .42) * .9; col = mix(col, c0, wound); }
  col += vec3(1., .62, .30) * exp(-meet * 2.6) * exp(-S * S * 900.) * .9;   // the flash
#else
  float t = ball(eye, d, vec3(0), 1.); col = space(d);
  #if SHOT == 4
  if (t > 0.) { vec3 N = eye + d * t, n = N * turn; float face = -dot(N, d), l = detail(t, face, 3072.) - .5; vec2 g = place(n) - vec2(spin, 0);
    col = lin(textureLod(battle, g, l).rgb) * (vec3(6.4, 6.14, 5.76) * max(dot(N, sun), 0.) + vec3(.09, .35, .18) * max(dot(N, vec3(-.97, .216, -.108)), 0.) + vec3(.02, .045, .03)) / 3.14159 + lin(textureLod(lights, g, max(l - 1., 0.)).rgb) * 2.6; }
  col += air(eye, d, vec3(0), 1.010, .0085, vec3(.30, .72, 1.), vec3(1., .36, .12), 1.9, .02) + air(eye, d, vec3(0), 1.03, .045, vec3(.05, 1., .35), vec3(.05, 1., .35), .10, .004); col = look(col, p);
  #else
  if (t > 0.) col = earth(eye, d, t, vec3(0), turn, spin); col = look(col + blue(eye, d, vec3(0)), p);
    #if SHOT == 3
    vec3 far = (vec3(-7.6, 22.3, 1.6) - eye) * cam; vec2 c = vec2(.5 - shift + far.x / far.z * lens / 36., .5 - far.y / far.z * lens / 36. * 16. / 9.), k = (p - c) * vec2(1., .5625); float r = length(k), g = T * .05, big = 1. + S * .16;
    k = mat2(cos(g), -sin(g), sin(g), cos(g)) * k / big; vec3 c0 = textureLod(still, seen(vec3(-7.2, 22.3, .9)) + k * vec2(1., 1.7778), 0.).rgb;   // the lost world: far behind, turning, still burning
    if (t < 0.) col += c0 * ramp(r / big, .0535, .0485) * (1. + (noise(vec3(k * 90., T * .7)) - .4) * .9) + vec3(.42, .07, .02) * exp(-r * 26.) * .5;
    #endif
  #endif
#endif
  vec2 v = px / size; float low = 1. - v.y, dark = tall > .5 ? (low < .42 ? mix(1., .8, clamp((low - .34) / .08, 0., 1.)) : mix(.8, 0., clamp((low - .42) / .18, 0., 1.))) : v.x < .32 ? mix(.78, .6, clamp((v.x - .08) / .24, 0., 1.)) : v.x < .46 ? mix(.6, .2, (v.x - .32) / .14) : mix(.2, 0., clamp((v.x - .46) / .12, 0., 1.));
  col *= 1. - dark * (tall > .5 ? 1. : dim); o = vec4(col + (hash(vec3(px, fract(T) * 60.)) - .5) / 160., alpha); }`;

// Rocks: one rough stone, drawn many times, each flying outwards on its own way. In Doom's picture they are sparks from his hand
const ROCK_V = `${LOOK}
in vec3 at; in vec4 a, b; uniform vec3 from, axis, side, up2; uniform vec4 field; uniform vec2 rock; uniform float spark, show; out vec3 W; out float heat, fade; flat out float kind;
void main(){
  float life = fract(b.x + T * mix(.012, .035, b.y) * (1. + spark * 7.)), r = mix(field.x, field.y, life), s = mix(rock.x, rock.y, b.z) * smoothstep(0., .08, life) * smoothstep(1., .75, life) * show; vec3 c;
  if (spark > .5) c = from + vec3((a.y - .5) * .5 + sin(life * 9. + a.x) * .06 - life * .25, a.z, life * 1.1);
  else c = from + (side * cos(a.x + life * .5) + up2 * sin(a.x + life * .5)) * r + axis * a.z * (.3 + r) * field.z * 2.;
  float g = T * (.2 + b.y) + a.x * 9.; vec3 k = normalize(a.yzw - .5), q = at * (.62 + .62 * noise(at * 1.35 + a.x * 9.) + .22 * noise(at * 3.6 + a.x * 5.)) * vec3(1., .7 + .3 * a.y, .65 + .3 * a.w); q = q * cos(g) + cross(k, q) * sin(g) + k * dot(k, q) * (1. - cos(g));
  W = c + q * s; vec3 v = (W - eye) * cam; vec2 p = vec2(.5 - shift + v.x / v.z * lens / 36., .5 - v.y / v.z * lens / 36. * 16. / 9.); p = (box.xy + p * box.zw) / size;
  heat = exp(-length(c - from) * 3.4); fade = life; kind = b.w; gl_Position = v.z < .15 ? vec4(2, 2, 2, 1) : vec4(p.x * 2. - 1., 1. - p.y * 2., v.z / 30., 1); }`;
const ROCK_F = `${LOOK}
in vec3 W; in float heat, fade; flat in float kind; uniform float spark, alpha, two; out vec4 o;
void main(){
  if (spark > .5) { o = vec4(mix(vec3(.75, 1., .62), vec3(.12, .85, .38), fade) * 1.2, alpha * (1. - fade)); return; }
  vec3 d = W - eye; float far = length(d); d /= far; vec3 ax = normalize(vec3(.60, -.06, .80)); float t = two > .5 ? ball(eye, d, -ax * (.996 + gap), 1.) : ball(eye, d, vec3(0), 1.), t2 = two > .5 ? ball(eye, d, ax * (.996 + gap), 1.) : -1.; if ((t > 0. && t < far) || (t2 > 0. && t2 < far)) discard;
  vec3 N = normalize(cross(dFdx(W), dFdy(W))); if (dot(N, d) > 0.) N = -N; float grain = noise(W * 190.);
  vec3 c = mix(vec3(.022, .019, .017), vec3(.15, .12, .10), grain) * (vec3(5.6, 5.3, 4.9) * max(dot(N, sun), 0.) / 3.14 + vec3(.012, .016, .03)) + vec3(1., .26, .05) * heat * (.35 * max(dot(N, -normalize(W)), 0.) + 1.8 * pow(grain, 5.) * kind);
  o = vec4(pow(c / (c + .55) * 1.25, vec3(1. / 2.2)) - .03, alpha); }`;

const start = async () => {
  const canvas = document.createElement("canvas"), gl = canvas.getContext("webgl2", { alpha: false, antialias: true, powerPreference: "high-performance", failIfMajorPerformanceCaveat: true });
  if (!gl) return;  // no graphics chip, or only a slow imitation of one
  canvas.className = "live"; canvas.setAttribute("aria-hidden", "true"); let stopped = false;
  const stop = () => { stopped = true; stage.classList.remove("on"); canvas.remove(); };  // back to the still pictures
  canvas.addEventListener("webglcontextlost", stop);
  const pause = () => new Promise(requestAnimationFrame);
  const build = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); gl.attachShader(p, x); } gl.linkProgram(p); return p; };
  const ready = async p => {  // ask only when the graphics driver is done, so the page keeps moving while it works
    const ext = gl.getExtension("KHR_parallel_shader_compile"); while (ext && !gl.getProgramParameter(p, ext.COMPLETION_STATUS_KHR)) await pause();
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getAttachedShaders(p).map(s => gl.getShaderInfoLog(s)).join("\n") + gl.getProgramInfoLog(p));
    const at = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const { name } = gl.getActiveUniform(p, i); at[name] = gl.getUniformLocation(p, name); } return { p, at };
  };
  const fetched = async file => createImageBitmap(await (await fetch(file.includes("/") ? file : A + file)).blob());
  const put = (pic, [, gray, plain], unit) => {
    const tex = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gray ? gl.R8 : gl.RGBA8, gray ? gl.RED : gl.RGBA, gl.UNSIGNED_BYTE, pic); pic.close();
    const set = (k, v) => gl.texParameteri(gl.TEXTURE_2D, k, v); set(gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (plain) { set(gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); set(gl.TEXTURE_MIN_FILTER, gl.LINEAR); } else { gl.generateMipmap(gl.TEXTURE_2D); set(gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
  };
  const FULL = "#version 300 es\nvoid main(){ gl_Position = vec4(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1., 0, 1); }";
  const maps = [["globe-day.webp"], ["globe-clouds.webp", 1], ["globe-night.webp", 1], ["globe-battle.webp"], ["globe-battle-lights.webp"], ["story-depth.webp", 1, 1], [pics[0].src, 0, 1], [pics[2].src, 0, 1], [pics[3].src, 0, 1]];
  const files = maps.map(([file]) => fetched(file)); await Promise.all(files); for (const [i, f] of files.entries()) { await pause(); put(await f, maps[i], i); }  // one a frame, so nothing stutters
  const looks = []; for (const [v, f] of [...SHOTS.map((_, i) => [FULL, PICTURE(i)]), [ROCK_V, ROCK_F]]) { await pause(); await pause(); looks.push(await ready(build(v, f))); } const rock = looks.pop();

  // the stone: a cube cut into small squares and pushed onto a ball; every rock gets eight numbers of its own
  const stone = [], n = 6; for (let f = 0; f < 6; f++) for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) for (const [x, y] of [[0, 0], [1, 0], [0, 1], [0, 1], [1, 0], [1, 1]]) { const q = [(i + x) / n * 2 - 1, (j + y) / n * 2 - 1, 1], k = f % 3, s = f < 3 ? 1 : -1; stone.push(...unit([q[k] * s, q[(k + 1) % 3] * s, q[(k + 2) % 3] * s])); }
  const most = 190, own = new Float32Array(most * 8); let seed = 7; const any = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < most; i++) own.set([any() * 6.283, any(), any() - .5, any(), any(), any(), any() ** 3.2, any()], i * 8);
  const rocks = gl.createVertexArray(); gl.bindVertexArray(rocks);
  const feed = (data, name, size, stride, offset, each) => { if (data) { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW); } const l = gl.getAttribLocation(rock.p, name); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, size, gl.FLOAT, false, stride, offset); gl.vertexAttribDivisor(l, each); };
  feed(new Float32Array(stone), "at", 3, 0, 0, 0); feed(own, "a", 4, 32, 0, 1); feed(null, "b", 4, 32, 16, 1);
  const empty = gl.createVertexArray();

  let boxes, scale = 1, W, H, tall;
  const measure = () => {  // where each still picture sits in the window (object-fit: cover): the live one goes to the same place
    const k = Math.min(devicePixelRatio || 1, 1920 / stage.clientWidth, 1.5) * scale; W = stage.clientWidth; H = stage.clientHeight; canvas.width = Math.round(W * k); canvas.height = Math.round(H * k); tall = matchMedia("(max-width:760px),(max-aspect-ratio:1/1)").matches;
    boxes = pics.map(i => { const w = i.offsetWidth, h = i.offsetHeight, r = i.getAttribute("width") / i.getAttribute("height"), bw = Math.max(w, h * r), bh = bw / r, [x, y] = getComputedStyle(i).objectPosition.split(" ").map(v => parseFloat(v) / 100); return [i.offsetLeft + (w - bw) * x, i.offsetTop + (h - bh) * y, bw, bh].map(v => v * k); });
  };
  const camera = (shot, eye) => { const F = unit(add(shot.to, eye, -1)), R = unit(cross(F, [0, 0, 1])), U = cross(R, F), c = Math.cos((shot.roll || 0) * rad), s = Math.sin((shot.roll || 0) * rad); return [...R.map((v, i) => v * c + U[i] * s), ...U.map((v, i) => v * c - R[i] * s), ...F]; };
  const read = name => parseFloat(film.style.getPropertyValue(name)) || 0;
  gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthFunc(gl.LEQUAL);

  const draw = T => {
    const s = read("--p") * 4.45, mx = read("--mx"), my = read("--my"); gl.viewport(0, 0, canvas.width, canvas.height); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    SHOTS.forEach((shot, i) => {
      const S = s - i, alpha = clamp((S + .72) * 2.4); if (!alpha || S > .72) return;   // not here yet, or already covered by the next one
      const cam0 = camera(shot, shot.eye), away = add(shot.eye, shot.to, -1), near = 1.10 - .16 * soft((S + .7) / 1.4);  // scrolling brings you closer, the mouse and a slow drift take you around
      const view = add(add(add(shot.to, away, near), cam0.slice(0, 3), mx * .20 + Math.sin(T * .21) * .07), cam0.slice(3, 6), -my * .13 + Math.cos(T * .17) * .04), gap = .62 * soft((-.03 - S) / .62) ** 1.4;
      const use = ({ p, at }) => {
        gl.useProgram(p); const f = (n, ...v) => at[n] && gl["uniform" + v.length + "f"](at[n], ...v), m = (n, v) => at[n] && gl.uniformMatrix3fv(at[n], false, v);
        f("box", ...boxes[i]); f("size", canvas.width, canvas.height); f("eye", ...view); f("eye0", ...shot.eye); f("sun", ...unit(shot.sun)); m("cam", camera(shot, view)); m("cam0", cam0); if (shot.turn) m("turn", turned(...shot.turn)); if (shot.turn2) m("turn2", turned(...shot.turn2));
        f("lens", shot.lens); f("shift", shot.shift); f("T", T); f("S", S); f("gap", gap); f("spin", T * .0022 + (S + .3) * .055); f("dim", shot.shade || 0); f("tall", +tall); f("alpha", alpha); return { at, f };
      };
      gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(empty); const { at } = use(looks[i]);
      ["day", "clouds", "night", "battle", "lights", "depth"].forEach((n, u) => at[n] && gl.uniform1i(at[n], u)); if (at.still) gl.uniform1i(at.still, [6, 0, 7, 8][i]); gl.drawArrays(gl.TRIANGLES, 0, 3);
      const show = i === 2 ? soft((S + .05) * 5) : 1; if (!shot.rocks || !show) return;
      gl.enable(gl.DEPTH_TEST); gl.clear(gl.DEPTH_BUFFER_BIT); gl.bindVertexArray(rocks); const { f } = use(rock); f("from", ...shot.from); f("axis", ...axis); f("side", ...side); f("up2", ...up2); f("field", shot.near, shot.far, shot.thick, 0); f("spark", +!i); f("two", +(i === 2)); f("show", show); f("rock", ...shot.size);
      gl.drawArraysInstanced(gl.TRIANGLES, 0, stone.length / 3, shot.rocks);
    });
  };

  let seen = false, begun = 0, last = 0, slow = 0, count = 0;
  const run = now => {
    if (!seen || stopped) return; const step = now - last; last = now; begun ||= now; draw((now - begun) / 1000);
    if (step < 250) { slow += step; if (++count === 40) { if (slow / 40 > 21) { if (scale > .5) { scale -= .25; measure(); } else if (slow / 40 > 30) return stop(); } slow = count = 0; } }  // too slow here: fewer pixels first, then the still pictures
    requestAnimationFrame(run);
  };
  measure(); addEventListener("resize", () => stopped || measure()); stage.append(canvas); draw(0); stage.classList.add("on");
  new IntersectionObserver(([e]) => { const was = seen; seen = e.isIntersecting; if (seen && !was) { last = performance.now(); slow = count = 0; requestAnimationFrame(run); } }).observe(stage);
};
start().catch(e => console.warn("The planets stay still:", e.message));
