// Luz, névoa, céu e pós: shaders do estúdio (three.js / WebGL 2). Tudo depende só dos uniformes em U.
import * as THREE from 'three';
import { dadosArray, NOMES } from './texturas.js';
const v3 = (...a) => new THREE.Vector3(...a);
export const U = { uT: { value: 0 }, uNoite: { value: 0 }, uSol: { value: v3(0, 0, 1) }, uCam: { value: v3() }, uTexturas: { value: null }, uFogo: { value: 1 }, uMagia: { value: 0 }, uContra: { value: v3() } };
export function atlas() { const t = new THREE.DataArrayTexture(dadosArray(), 16, 16, NOMES.length); t.format = THREE.RGBAFormat; t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 4; t.needsUpdate = true; U.uTexturas.value = t; }
export const CEU = /* glsl */`
uniform float uT, uNoite; uniform vec3 uSol, uCam;
float hs(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
vec3 ceuBase(vec3 d){
  float h = max(d.z, 0.), lado = pow(max(dot(normalize(d.xy + 1e-5), normalize(vec2(-.9, .3))) * .5 + .5, 0.), 2.2);
  vec3 q = mix(vec3(.62, .24, .34), vec3(1.22, .50, .24), lado);
  vec3 t = mix(q, vec3(.50, .19, .36), smoothstep(0., .22, h)); t = mix(t, vec3(.13, .11, .33), smoothstep(.12, .48, h)); t = mix(t, vec3(.045, .055, .20), smoothstep(.4, .95, h));
  vec3 n = mix(mix(vec3(.10, .085, .20), vec3(.30, .12, .20), lado), vec3(.035, .045, .13), smoothstep(0., .30, h)); n = mix(n, vec3(.012, .018, .062), smoothstep(.25, .9, h));
  return mix(t, n, uNoite);
}
vec3 nevoa(vec3 c, vec3 w){
  vec3 r = w - uCam; float d = length(r); vec3 dir = r / max(d, 1e-3);
  float alt = exp(-max(w.z - 4., 0.) * .055), f = 1. - exp(-d * mix(.0021, .0050, uNoite) * (.45 + 1.1 * alt)); 
  float vale = smoothstep(11., 2., w.z) * smoothstep(18., 60., d) * .20; f = clamp(max(f, 0.) + vale * (1. - f), 0., .94);
  vec3 cor = ceuBase(normalize(vec3(dir.xy, max(dir.z, 0.) * .5 + .03))); cor += vec3(1., .42, .12) * pow(max(dot(dir, uSol), 0.), 9.) * .34 * (1. - uNoite);
  return mix(c, cor, f);
}`;
const CAB = `varying vec3 vW; varying vec3 vNW; varying vec2 vUvB; varying vec4 vDado;`;
export function matBloco(op = {}) { // Lambert + texturas em camadas + oclusão, luz de lanterna, brilho e névoa
  const m = new THREE.MeshLambertMaterial({ side: op.side || THREE.FrontSide });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, op.uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 dado; attribute vec2 uvb; uniform float uT; ${CAB}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvUvB = uvb; vDado = dado; if (dado.x > 99.) { vDado.x -= 100.; vec3 q = position; transformed += vec3(sin(uT * 1.7 + q.y * .7 + q.z), cos(uT * 1.3 + q.x * .6), .5 * sin(uT * 2.1 + q.x + q.y)) * .055; }`)
      .replace('#include <project_vertex>', `#include <project_vertex>\nvec4 wq = vec4(transformed, 1.); vec3 nq = normal;\n#ifdef USE_INSTANCING\nwq = instanceMatrix * wq; nq = mat3(instanceMatrix) * nq;\n#endif\nvW = (modelMatrix * wq).xyz; vNW = normalize(mat3(modelMatrix) * nq);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nprecision highp sampler2DArray; uniform sampler2DArray uTexturas; uniform float uFogo, uMagia; ${CAB} ${CEU} ${op.cab || ''}`)
      .replace('#include <map_fragment>', `vec3 tx = texture(uTexturas, vec3(vUvB, floor(vDado.x + .5))).rgb; diffuseColor.rgb *= tx; ${op.cor || ''}`)
      .replace('#include <aomap_fragment>', `float oc = vDado.y; reflectedLight.indirectDiffuse *= oc; reflectedLight.directDiffuse *= mix(1., oc, .45); float lz = vDado.z; reflectedLight.indirectDiffuse += diffuseColor.rgb * vec3(1.7, .82, .30) * lz * lz * (1.1 + .9 * uNoite) * mix(.6, 1., oc) * uFogo;`)
      .replace('#include <opaque_fragment>', `if (vDado.w > .01) { float viva = step(.42, tx.r + tx.b); outgoingLight = mix(outgoingLight, tx * tx * vDado.w * ${op.brilho || '2.1'}, viva); } ${op.fim || ''}\n#include <opaque_fragment>\ngl_FragColor.rgb = nevoa(gl_FragColor.rgb, vW);`);
  };
  m.customProgramCacheKey = () => JSON.stringify([op.cab, op.cor, op.fim, op.brilho]); return m;
}
export function geo(P) { const g = new THREE.BufferGeometry(), f = (k, n) => new THREE.BufferAttribute(new Float32Array(P[k]), n); g.setAttribute('position', f('pos', 3)); g.setAttribute('normal', f('nor', 3)); g.setAttribute('uvb', f('uv', 2)); g.setAttribute('dado', f('dado', 4)); g.setIndex(P.idx); return g; }
export function matLiso(cor, op = {}) { // cor lisa com névoa; contraluz de personagem opcional
  const m = new THREE.MeshLambertMaterial({ color: new THREE.Color(...cor), flatShading: !op.macio, vertexColors: !!op.vc, side: op.side || THREE.FrontSide, map: op.map || null, alphaTest: op.map ? .5 : 0 }); if (op.emissao) { m.emissive = new THREE.Color(...op.emissao); }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW, vNm;').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wq = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nwq = instanceMatrix * wq;\n#endif\nvW = (modelMatrix * wq).xyz; vNm = mat3(modelMatrix) * normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW, vNm; uniform vec3 uContra; ${CEU}`).replace('#include <opaque_fragment>', `${op.ator ? `vec3 nW = ${op.macio ? 'normalize(vNm + vec3(0., 0., 1e-4))' : 'normalize(cross(dFdx(vW), dFdy(vW)))'}, vd = normalize(uCam - vW); if (dot(nW, vd) < 0.) nW = -nW; float bor = pow(clamp(1. - dot(nW, vd), 0., 1.), 1.6); outgoingLight += diffuseColor.rgb * (uContra * max(dot(nW, uSol), 0.) * bor + ceuBase(vec3(nW.xy, max(nW.z, 0.))) * bor * .35);` : ''}\n#include <opaque_fragment>\ngl_FragColor.rgb = nevoa(gl_FragColor.rgb, vW);`);
  };
  m.customProgramCacheKey = () => 'liso' + !!op.ator + !!op.macio; return m;
}
export function domo() {
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(viewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: `varying vec3 vD; ${CEU}
  void main(){ vec3 d = normalize(vD), c = ceuBase(d);
    float s = max(dot(d, uSol), 0.); c += vec3(1.6, .62, .20) * (pow(s, 40.) * .5 + pow(s, 7.) * .22) * (1. - uNoite); 
    vec3 lat = normalize(cross(uSol, vec3(0., 0., 1.))), cim = cross(lat, uSol); vec2 q = vec2(dot(d, lat), dot(d, cim)); q = floor(q * 110.) / 110.; float disco = step(max(abs(q.x), abs(q.y)), .034) * step(0., dot(d, uSol)) * step(max(abs(q.x), abs(q.y)) + min(abs(q.x), abs(q.y)), .056);
    c = mix(c, vec3(4.2, 2.3, 1.05), disco * (1. - uNoite)); 
    vec3 g = floor(d * 170.); float e = step(.9975, hs(g)), p = .65 + .35 * sin(uT * (1. + 3. * hs(g + 7.)) + 40. * hs(g + 3.)); c += vec3(.8, .87, 1.) * e * p * smoothstep(.06, .4, d.z) * mix(.35, 1.1, uNoite);
    vec3 l = normalize(vec3(.52, .62, .42)); vec3 la = normalize(cross(l, vec3(0., 0., 1.))), lc = cross(la, l); vec2 lq = floor(vec2(dot(d, la), dot(d, lc)) * 150.) / 150.; float lua = step(max(abs(lq.x), abs(lq.y)), .042) * step(0., dot(d, l)); c = mix(c, vec3(1.25, 1.3, 1.5) * (.82 + .18 * step(.3, hs(vec3(floor(lq * 75.), 2.)))), lua * uNoite); c += vec3(.12, .15, .28) * pow(max(dot(d, l), 0.), 24.) * uNoite;
    gl_FragColor = vec4(c, 1.); }` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(100, 24, 16), m); o.frustumCulled = false; o.renderOrder = -10; return o;
}
export function agua(z, cx, cy, tam) {
  const m = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 vW; void main(){ vW = (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }', fragmentShader: `varying vec3 vW; ${CEU}
  void main(){ vec2 q = floor(vW.xy * 4.) / 4.; float t = floor(uT * 6.) / 6.; vec2 n = vec2(hs(vec3(q * 1.3, floor(t * 1.5))) - .5, sin(q.x * 1.3 + q.y * .7 + t * 1.6) * .5) * .16; vec3 v = normalize(vW - uCam), r = reflect(v, normalize(vec3(n, 1.))); r.z = abs(r.z);
    float f = .12 + .88 * pow(1. - max(-v.z, 0.), 3.); vec3 c = mix(vec3(.03, .10, .14), ceuBase(r), f); c += vec3(2.2, 1., .4) * pow(max(dot(r, uSol), 0.), 60.) * (1. - uNoite); gl_FragColor = vec4(nevoa(c, vW), 1.); }` });
  const o = new THREE.Mesh(new THREE.PlaneGeometry(tam[0], tam[1]), m); o.position.set(cx, cy, z); return o;
}
// ---------- pós: desfoque de lente, brilho em duas escalas, raios, cor de cinema ----------
const VS = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export class Pos {
  constructor(r, L, A, amostras = 4) {
    this.r = r; const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, ...o }); this.L = L; this.A = A;
    this.a = rt(L, A, { samples: amostras, depthTexture: new THREE.DepthTexture(L, A, THREE.UnsignedIntType) }); const q = [L >> 2, A >> 2], o = [L >> 4, A >> 4]; this.h = rt(L >> 1, A >> 1); this.b1 = rt(...q); this.b2 = rt(...q); this.c1 = rt(...o); this.c2 = rt(...o);
    this.cena = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.cena.add(this.q);
    const M = (u, fs) => new THREE.ShaderMaterial({ uniforms: Object.fromEntries(Object.entries(u).map(([k, x]) => [k, { value: x }])), vertexShader: VS, fragmentShader: 'varying vec2 v;\n' + fs, depthTest: false, depthWrite: false });
    this.claro = M({ t: null, px: new THREE.Vector2() }, `uniform sampler2D t; uniform vec2 px; void main(){ vec3 c = vec3(0.); for (int i = 0; i < 4; i++){ vec3 s = min(texture2D(t, v + px * (vec2(i & 1, i >> 1) * 2. - 1.)).rgb, vec3(6.)); s = max(s, 0.); float l = max(s.r, max(s.g, s.b)); c += s * smoothstep(.85, 1.7, l); } gl_FragColor = vec4(c * .25, 1.); }`);
    this.borra = M({ t: null, d: new THREE.Vector2() }, `uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t, v).rgb * .1964; float w[4]; w[0] = .1747; w[1] = .1210; w[2] = .0655; w[3] = .0276; for (int i = 0; i < 4; i++){ vec2 o = d * float(i + 1); c += (texture2D(t, v + o).rgb + texture2D(t, v - o).rgb) * w[i]; } gl_FragColor = vec4(c * 1.02, 1.); }`);
    const lin = 'uniform sampler2D z; uniform vec2 nf; float prof(vec2 p){ float d = texture2D(z, p).r * 2. - 1.; return 2. * nf.x * nf.y / (nf.y + nf.x - d * (nf.y - nf.x)); } uniform float foco, abre; float coc(float d){ return clamp(abre * (d - foco) / max(d, .05) * 1.35, -1., 1.); }';
    this.lente = M({ t: null, z: null, nf: new THREE.Vector2(), foco: 5, abre: 0, asp: 1 }, `uniform sampler2D t; uniform float asp; ${lin} void main(){ float c0 = coc(prof(v)); vec3 s = vec3(0.); float w = 0., m = 0.; for (int i = 0; i < 30; i++){ float a = float(i) * 2.39996, r = sqrt((float(i) + .5) / 30.); vec2 p = v + vec2(cos(a) / asp, sin(a)) * r * .017; float c = coc(prof(p)); float k = smoothstep(r - .25, r + .05, abs(c)) * (c < c0 + .12 ? 1. : step(c, 0.) > .5 ? 1. : abs(c0)); vec3 x = min(texture2D(t, p).rgb, vec3(5.)); k = k * (1. + .5 * max(x.r, x.g)) + 1e-4; s += x * k; w += k; m = max(m, c < 0. ? smoothstep(r - .3, r, -c) : 0.); } gl_FragColor = vec4(s / w, max(m, abs(c0))); }`);
    this.fim = M({ t: null, h: null, b: null, c: null, z: null, nf: new THREE.Vector2(), foco: 5, abre: 0, sol: new THREE.Vector3(), raios: 0, corR: new THREE.Color(1, .55, .25), f: 0, esc: 0, ganho: 1, clar: 0, asp: 1, frio: 0 }, `uniform sampler2D t, h, b, c; uniform vec3 sol, corR; uniform float raios, f, esc, ganho, clar, asp, frio; ${lin}
      vec3 aces(vec3 x){ x *= .82; return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
      void main(){ vec3 x = max(texture2D(t, v).rgb, 0.); if (abre > .01){ vec4 d = texture2D(h, v); x = mix(x, d.rgb, smoothstep(.06, .26, d.a)); }
        x += texture2D(b, v).rgb * .30 + texture2D(c, v).rgb * .42;
        if (raios > 0.){ vec3 g = vec3(0.); vec2 p = v, dd = (sol.xy - v) / 28.; float w = 1.; for (int i = 0; i < 28; i++){ p += dd; vec2 q = clamp(p, 0., 1.); g += min(texture2D(b, q).rgb, vec3(1.5)) * w; w *= .955; } x += g / 28. * corR * raios * 2.2; }
        x *= ganho; x = aces(x); float l = dot(x, vec3(.2126, .7152, .0722)); x = mix(vec3(l), x, 1.0); x = mix(x, x * vec3(.94, 1., 1.09) + vec3(.004, .006, .018) * (1. - l), frio); x = mix(x, x * vec3(1.03, 1., .98), (1. - frio) * .7);
        vec2 q = (v - .5) * vec2(mix(1., asp, .5), 1.); x *= 1. - .55 * smoothstep(.35, 1.05, length(q)); x = mix(x, vec3(.86, .97, 1.), clar); x *= 1. - esc;
        x = mix(12.92 * x, 1.055 * pow(max(x, 1e-5), vec3(1. / 2.4)) - .055, step(.0031308, x));
        float n = fract(sin(dot(gl_FragCoord.xy + mod(f, 97.) * 13.7, vec2(12.9898, 78.233))) * 43758.5453); gl_FragColor = vec4(x + (n - .5) * .014, 1.); }`);
  }
  passa(m, u, alvo) { for (const k in u) { const a = m.uniforms[k]; if (a.value && a.value.set && Array.isArray(u[k])) a.value.set(...u[k]); else a.value = u[k]; } this.q.material = m; this.r.setRenderTarget(alvo); this.r.render(this.cena, this.cam); }
  desenhar(cena, cam, o) {
    const r = this.r, { L, A } = this; r.setRenderTarget(this.a); r.clear(); r.render(cena, cam); const nf = [cam.near, cam.far], foco = o.foco || 5, abre = o.abre || 0, t = this.a.texture, z = this.a.depthTexture;
    this.passa(this.claro, { t, px: [1 / L, 1 / A] }, this.b1); for (let i = 0; i < 2; i++) { this.passa(this.borra, { t: this.b1.texture, d: [(1 + i) * 4 / L, 0] }, this.b2); this.passa(this.borra, { t: this.b2.texture, d: [0, (1 + i) * 4 / A] }, this.b1); }
    this.passa(this.borra, { t: this.b1.texture, d: [16 / L, 0] }, this.c1); this.passa(this.borra, { t: this.c1.texture, d: [0, 16 / A] }, this.c2); this.passa(this.borra, { t: this.c2.texture, d: [32 / L, 0] }, this.c1); this.passa(this.borra, { t: this.c1.texture, d: [0, 32 / A] }, this.c2);
    if (abre > .01) this.passa(this.lente, { t, z, nf, foco, abre, asp: L / A }, this.h);
    this.passa(this.fim, { t, z, nf, foco, abre, h: this.h.texture, b: this.b1.texture, c: this.c2.texture, sol: o.sol || [0, 0, 0], raios: o.raios || 0, f: o.f, esc: o.esc || 0, ganho: o.ganho || 1, clar: o.clarao || 0, asp: L / A, frio: o.frio || 0 }, null);
  }
}
