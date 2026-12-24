// The stage: a stone table in Doom's castle at night, seen through a long lens. Every frame is the average of many renders with the lights, the lens
// and the clock moved a little, which gives soft shadows, depth and motion blur that a single render cannot.
import * as THREE from "three";

export const C = { night: "#0c1410", plum: "#273b32", deep: "#182720", lilac: "#547566", bone: "#f3e9dc", sun: "#ffc64d", ember: "#ff5a2b", mint: "#6fe0b0", red: "#ff4b3e",
  linux: "#ff9a1f", codes: "#f4616e", files: "#2cc7a4", web: "#6ba1ff", detective: "#b594ff", steel: "#8c9892", brass: "#d9a441" };
export const W = 1920, H = 1080;

/* ---------- motion: every value is a pure function of the time, so frames can be drawn in any order ---------- */
export const ease = {
  io: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, out: x => 1 - (1 - x) ** 4, in: x => x ** 3, line: x => x,
  back: x => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, spring: x => x >= 1 ? 1 : 1 - Math.exp(-6.5 * x) * Math.cos(11 * x), soft: x => x * x * (3 - 2 * x) };
const tracks = new Map(), hooks = [];
export function to(target, values, at, long = .9, how = "io") {
  if (!tracks.has(target)) tracks.set(target, {});
  const mine = tracks.get(target);
  for (const [k, v] of Object.entries(values)) {
    mine[k] ||= { from: target[k], keys: [] };
    mine[k].keys.push([at, long, v, ease[how]]);
    mine[k].keys.sort((a, b) => a[0] - b[0]);
  }
}
export const every = f => { hooks.push(f); };
function pose(t) {
  for (const [target, props] of tracks) for (const k in props) {
    let v = props[k].from;
    for (const [at, long, goal, how] of props[k].keys) { if (t <= at) break; v += (goal - v) * (t >= at + long ? 1 : how((t - at) / long)); }
    target[k] = v;
  }
  for (const f of hooks) f(t);
}

/* ---------- camera: it looks at a point from an angle and a distance ---------- */
export const eye = { x: 0, y: 1.2, z: 0, far: 25, turn: 0, up: 15, lens: .2, focus: 0 };
export const look = (values, at, long = 2.4, how = "io") => at === undefined ? Object.assign(eye, values) : to(eye, values, at, long, how);

const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
document.body.prepend(renderer.domElement);
export const gpu = () => { const g = renderer.getContext(), e = g.getExtension("WEBGL_debug_renderer_info"); return g.getParameter(e.UNMASKED_RENDERER_WEBGL); };
export const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(24, W / H, 1, 400);
export const aniso = renderer.capabilities.getMaxAnisotropy();

/* ---------- light: one warm lamp above the table, the green window behind it, a cool night around ---------- */
const lamp = new THREE.DirectionalLight("#ffe6c4", 1);
lamp.castShadow = true; lamp.shadow.mapSize.set(2048, 2048); lamp.shadow.bias = -.0004; lamp.shadow.normalBias = .03;
const sky = new THREE.DirectionalLight("#fff", 1);
sky.castShadow = true; sky.shadow.mapSize.set(1024, 1024); sky.shadow.bias = -.0006; sky.shadow.normalBias = .05;
for (const l of [lamp, sky]) { Object.assign(l.shadow.camera, { left: -15, right: 15, top: 13, bottom: -13, near: 1, far: 70 }); scene.add(l, l.target); }
export const light = { lamp: 5.4, sky: 2.9, ember: .32, dim: 1 };
const violet = new THREE.Color("#a3b5ad"), fire = new THREE.Color("#6fe0a0"), cold = new THREE.Color("#4d625a");

{ // what shiny things reflect: two soft boxes, the window and two fire bowls
  const env = new THREE.Scene(), pm = new THREE.PMREMGenerator(renderer), glow = (c, k, w, h, x, y, z) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m); };
  env.background = new THREE.Color("#070f0b");
  glow("#ffe9cf", 9, 9, 3, -7, 9, 4); glow("#b9a6ff", 3, 4, 9, 13, 5, 3); glow("#58f09a", 2.2, 16, 4.5, 0, 3, -14); glow("#ff9a3a", 2.4, 3, 1.4, -13, 1.6, -8); glow("#ff9a3a", 2.4, 3, 1.4, 13, 1.6, -8); glow("#2b4e3e", 1.2, 40, 40, 0, 20, 0);
  scene.environment = pm.fromScene(env, .02).texture;
  scene.environmentIntensity = .62;
}

/* ---------- the castle hall behind the table, already out of focus ---------- */
{
  const dark = new THREE.Mesh(new THREE.SphereGeometry(300, 32, 24), new THREE.MeshBasicMaterial({ color: "#020604", side: 1, depthWrite: false })); scene.add(dark);
  const map = await new THREE.TextureLoader().loadAsync("/hall.jpg"); map.colorSpace = THREE.SRGBColorSpace; map.wrapS = THREE.MirroredRepeatWrapping; map.repeat.x = -3; map.offset.x = 2;
  const hall = new THREE.Mesh(new THREE.CylinderGeometry(150, 150, 78, 64, 1, true, Math.PI - 1.387, 2.774), new THREE.MeshBasicMaterial({ map, side: 1, depthWrite: false })); hall.position.set(0, -13, 0); scene.add(hall);
}
export const table = new THREE.Mesh(new THREE.CylinderGeometry(60, 60, 1.4, 160).translate(0, -.7, 47.5), new THREE.MeshStandardMaterial({ color: "#262b29", roughness: .42, metalness: 0 }));
table.receiveShadow = true;
{ // fine grain keeps the table from looking like plastic
  const c = document.createElement("canvas"); c.width = c.height = 512; const g = c.getContext("2d"), d = g.createImageData(512, 512); let s = 3;
  for (let i = 0; i < d.data.length; i += 4) { s = s * 16807 % 2147483647; const v = 120 + s % 70; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 30); t.anisotropy = aniso; table.material.roughnessMap = t; table.material.roughness = .8;
}
scene.add(table);

/* ---------- averaging, glow and the final grade ---------- */
const target = type => new THREE.WebGLRenderTarget(W, H, { type, depthBuffer: type === THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
const one = target(THREE.HalfFloatType), sum = target(THREE.FloatType);
const flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flatScene = new THREE.Scene(); flatScene.add(quad);
const pass = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, ...extra, vertexShader: "varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy,0.,1.); }", fragmentShader: `varying vec2 v; ${frag}` });
const add = pass("uniform sampler2D a; uniform float k; void main(){ gl_FragColor = vec4(min(texture2D(a,v).rgb, vec3(24.))*k, 1.); }", { a: { value: one.texture }, k: { value: 1 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
const levels = [2, 4, 8, 16, 32, 64].map(q => ["a", "b"].map(() => new THREE.WebGLRenderTarget(W / q | 0, H / q | 0, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter })));
const down = pass(`uniform sampler2D a; uniform vec2 px; uniform float cut; void main(){ vec3 c = vec3(0.); for (int i=0;i<4;i++){ vec2 o = vec2(i<2?-1.:1., mod(float(i),2.)*2.-1.)*px; vec3 s = texture2D(a,v+o).rgb; float l = max(s.r,max(s.g,s.b)); c += s*mix(1., smoothstep(.95,2.2,l), cut)*.25; } gl_FragColor = vec4(c,1.); }`, { a: { value: null }, px: { value: new THREE.Vector2() }, cut: { value: 0 } });
const blur = pass(`uniform sampler2D a; uniform vec2 px; void main(){ vec3 c = texture2D(a,v).rgb*.227; c += (texture2D(a,v+px*1.385).rgb+texture2D(a,v-px*1.385).rgb)*.316; c += (texture2D(a,v+px*3.231).rgb+texture2D(a,v-px*3.231).rgb)*.07; gl_FragColor = vec4(c,1.); }`, { a: { value: null }, px: { value: new THREE.Vector2() } });
const grade = pass(`uniform sampler2D a; ${levels.map((_, i) => `uniform sampler2D g${i};`).join("")} uniform float seed, dim;
  vec3 tone(vec3 c){ float s = .8-.04, d = .15, x = min(c.r,min(c.g,c.b)), o = x<.08 ? x-6.25*x*x : .04; c -= o; float p = max(c.r,max(c.g,c.b)); if (p<s) return c; float k = 1.-s, n = 1.-k*k/(p+k-s); c *= n/p; return mix(c, vec3(n), 1.-1./(d*(p-n)+1.)); }
  void main(){ vec3 c = texture2D(a,v).rgb; vec3 g = ${levels.map((_, i) => `texture2D(g${i},v).rgb*${[.2, .22, .22, .2, .18, .14][i]}`).join("+")}; c += g*.5;
    vec2 q = v-.5; c *= (1.-.62*smoothstep(.32,.92,length(q*vec2(1.,.86)))) * dim; c = tone(c*1.08); c = mix(c, c*c*(3.-2.*c), .22);
    c = mix(c*12.92, 1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055, step(.0031308,c)); c += (fract(sin(dot(gl_FragCoord.xy+seed,vec2(12.9898,78.233)))*43758.5453)-.5)*.014; gl_FragColor = vec4(c,1.); }`,
  { a: { value: sum.texture }, seed: { value: 0 }, dim: { value: 1 }, ...Object.fromEntries(levels.map((l, i) => [`g${i}`, { value: l[0].texture }])) });
const run = (material, out) => { quad.material = material; renderer.setRenderTarget(out); renderer.render(flatScene, flat); };

const halton = (i, b) => { let f = 1, r = 0; for (i++; i; i = i / b | 0) { f /= b; r += f * (i % b); } return r; };
const dir = new THREE.Vector3(), side = new THREE.Vector3(), upv = new THREE.Vector3(), aim = new THREE.Vector3(), tint = new THREE.Color();
renderer.autoClear = false;
export function draw(t, n = 32, shutter = 1 / 60) {
  renderer.setRenderTarget(sum); renderer.setClearColor(0, 1); renderer.clear();
  add.uniforms.k.value = 1 / n;
  for (let i = 0; i < n; i++) {
    pose(t + shutter * i / n);
    const a = eye.turn * Math.PI / 180, b = eye.up * Math.PI / 180;
    aim.set(eye.x, eye.y, eye.z); camera.position.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)).multiplyScalar(eye.far).add(aim); camera.lookAt(aim);
    const r = Math.sqrt(halton(i, 2)) * eye.lens, w = halton(i, 3) * Math.PI * 2, dx = r * Math.cos(w), dy = r * Math.sin(w), sharp = eye.far + eye.focus;
    camera.updateMatrixWorld(); side.setFromMatrixColumn(camera.matrixWorld, 0); upv.setFromMatrixColumn(camera.matrixWorld, 1); camera.position.addScaledVector(side, dx).addScaledVector(upv, dy);
    camera.setViewOffset(W, H, halton(i, 5) - .5, halton(i, 7) - .5, W, H); camera.updateProjectionMatrix();
    camera.projectionMatrix.elements[8] -= dx / sharp * camera.projectionMatrix.elements[0]; camera.projectionMatrix.elements[9] -= dy / sharp * camera.projectionMatrix.elements[5]; camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
    const lr = Math.sqrt(halton(i, 3)) * 3.4, lw = halton(i, 2) * Math.PI * 2;
    lamp.position.set(-9 + lr * Math.cos(lw) + eye.x, 19, 9 + lr * Math.sin(lw) + eye.z); lamp.target.position.set(eye.x, 0, eye.z); lamp.intensity = light.lamp * light.dim;
    const u = (i + .5) / n, sy = Math.sqrt(1 - u * .93), sr = Math.sqrt(1 - sy * sy), sw = i * 2.399963; dir.set(sr * Math.cos(sw), sy, sr * Math.sin(sw));
    sky.position.copy(dir).multiplyScalar(32).add(sky.target.position.set(eye.x, 0, eye.z));
    tint.copy(cold).lerp(violet, sy); const back = Math.max(0, -dir.z) * (1 - sy) ** .5; tint.lerp(fire, Math.min(1, back * 1.9 * light.ember)); sky.color.copy(tint); sky.intensity = light.sky * light.dim * (1 + back * 3.2 * light.ember);
    renderer.setRenderTarget(one); renderer.setClearColor(0, 1); renderer.clear(); renderer.render(scene, camera);
    run(add, sum);
  }
  let src = sum;
  levels.forEach(([p, q], i) => {
    down.uniforms.a.value = src.texture; down.uniforms.px.value.set(.5 / src.width, .5 / src.height); down.uniforms.cut.value = i ? 0 : 1; run(down, p);
    for (let k = 0; k < 2; k++) { blur.uniforms.a.value = p.texture; blur.uniforms.px.value.set(1 / p.width, 0); run(blur, q); blur.uniforms.a.value = q.texture; blur.uniforms.px.value.set(0, 1 / p.height); run(blur, p); }
    src = p;
  });
  pose(t); grade.uniforms.seed.value = Math.round(t * 60) % 97; grade.uniforms.dim.value = fade.k; run(grade, null);
  camera.clearViewOffset(); const a = eye.turn * Math.PI / 180, b = eye.up * Math.PI / 180;
  camera.position.set(Math.sin(a) * Math.cos(b), Math.sin(b), Math.cos(a) * Math.cos(b)).multiplyScalar(eye.far).add(aim.set(eye.x, eye.y, eye.z)); camera.lookAt(aim); camera.updateMatrixWorld(); camera.updateProjectionMatrix();
}
export const fade = { k: 1 };
const at3 = new THREE.Vector3();
export function onScreen(o, dx = 0, dy = 0, dz = 0) { o.updateWorldMatrix(true, false); at3.set(dx, dy, dz).applyMatrix4(o.matrixWorld).project(camera); return [(at3.x + 1) / 2 * W, (1 - at3.y) / 2 * H]; }
