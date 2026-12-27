// Malha do ator: caixas de pixel com pele 64x64 original, deformadas em CPU pela pose (sem estado entre quadros).
import * as THREE from 'three';
import { P } from './ator.js'; import { sorteio, suave } from './base.js'; import { matLiso } from './luz.js';
export function pele({ roupa, cabelo, tez, calca, bota, detalhe }, sem = 3) {
  const a = new Uint8Array(64 * 64 * 4), r = sorteio(sem), p = (x, y, w, h, c, v = .05) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) { const k = 1 + v * (r() * 2 - 1), o = ((63 - j) * 64 + i) * 4; for (let n = 0; n < 3; n++) a[o + n] = Math.min(255, c[n] * k * 255); a[o + 3] = 255; } };
  p(0, 0, 32, 16, tez, .02); p(8, 0, 8, 8, cabelo, .14); p(0, 8, 8, 5, cabelo, .14); p(16, 8, 8, 5, cabelo, .14); p(24, 8, 8, 8, cabelo, .14); p(8, 8, 8, 2, cabelo, .14); p(8, 10, 1, 3, cabelo, .1); p(15, 10, 1, 3, cabelo, .1); p(0, 13, 4, 3, cabelo, .1); p(20, 13, 4, 3, cabelo, .1);
  p(16, 16, 24, 16, roupa); p(16, 28, 24, 1, detalhe); p(20, 20, 8, 1, detalhe); p(23, 21, 2, 7, roupa.map(x => x * 1.35)); p(23, 28, 2, 1, [1, .9, .55]);
  for (const [x, y] of [[40, 16], [32, 48]]) { p(x, y, 16, 16, roupa); p(x, y + 13, 16, 3, tez, .02); p(x, y + 12, 16, 1, detalhe); p(x + 8, y, 4, 4, tez); }
  for (const [x, y] of [[0, 16], [16, 48]]) { p(x, y, 16, 16, calca); p(x, y + 11, 16, 5, bota); p(x, y + 11, 16, 1, bota.map(k => k * 1.5)); p(x + 8, y, 4, 4, bota); }
  for (const [x, y] of [[0, 32], [0, 48]]) { p(x, y + 4, 16, 4, roupa); p(x, y + 8, 16, 1, detalhe); }
  p(40, 8, 8, 2, cabelo, .14); p(40, 10, 2, 1, cabelo, .1); p(43, 10, 1, 1, cabelo, .1); p(46, 10, 2, 1, cabelo, .1); p(32, 8, 8, 7, cabelo, .14); p(48, 8, 8, 7, cabelo, .14); p(56, 8, 8, 8, cabelo, .14);
  const t = new THREE.DataTexture(a, 64, 64); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = t.minFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}
class Malha { // cada vértice: posição de repouso + até 2 ossos
  constructor() { this.v = []; this.uv = []; this.cor = []; this.idx = []; this.g = {}; }
  quad(pts, uvs, peso, cor = [1, 1, 1]) { const i = this.v.length; pts.forEach((p, k) => { this.v.push({ p, w: peso(p[2] / P) }); this.uv.push(...uvs[k]); this.cor.push(...cor); }); this.idx.push(i, i + 1, i + 2, i, i + 2, i + 3); }
  caixa([u, v], [w, h, d], [cx, cy], base, osso, junta, osso2, inf = 0) {
    const X = w / 2 + inf, Y = d / 2 + inf, zs = junta ? [0, ...[-1.2, -.4, .4, 1.2].map(k => junta - base + k), h] : [0, h], peso = junta ? z => { const k = suave((z - (junta - 1.2)) / 2.4); return [[osso, k], [osso2, 1 - k]]; } : () => [[osso, 1]];
    const lados = [[[X, -Y], [X, Y], u, d], [[X, Y], [-X, Y], u + d, w], [[-X, Y], [-X, -Y], u + d + w, d], [[-X, -Y], [X, -Y], u + 2 * d + w, w]], zz = z => base + z + (z === h ? inf : z === 0 ? -inf : 0), q = (pts, uvs) => this.quad(pts.map(([x, y, z]) => [(cx + x) * P, (cy + y) * P, z * P]), uvs.map(([a, b]) => [a / 64, 1 - b / 64]), peso);
    for (const [p, r, uu, ww] of lados) for (let i = 0; i < zs.length - 1; i++) { const a = zz(zs[i]), b = zz(zs[i + 1]), va = v + d + h - zs[i], vb = v + d + h - zs[i + 1]; q([[...p, a], [...r, a], [...r, b], [...p, b]], [[uu, va], [uu + ww, va], [uu + ww, vb], [uu, vb]]); }
    const t = zz(h), b = zz(0); q([[X, Y, t], [-X, Y, t], [-X, -Y, t], [X, -Y, t]], [[u + d, v + d], [u + d + w, v + d], [u + d + w, v], [u + d, v]]); q([[X, -Y, b], [-X, -Y, b], [-X, Y, b], [X, Y, b]], [[u + d + w, v + d], [u + d + 2 * w, v + d], [u + d + 2 * w, v], [u + d + w, v]]);
  }
  lisa(a, b, osso, cor, grupo) { const i0 = this.v.length, [x0, y0, z0] = a, [x1, y1, z1] = b, c = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]].map(p => p.map(k => k * P)); for (const q of [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]) this.quad(q.map(k => c[k]), [[0, 0], [0, 0], [0, 0], [0, 0]], () => [[osso, 1]], cor); if (grupo) (this.g[grupo] ||= []).push([i0, this.v.length]); }
  malha(mat) { const g = new THREE.BufferGeometry(), n = this.v.length; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(this.uv), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.cor), 3)); g.setIndex(this.idx); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; this.o = m; return m; }
  deformar(D, forma) { const a = this.o.geometry.attributes.position.array, t = new THREE.Vector3(), s = new THREE.Vector3(); for (let i = 0; i < this.v.length; i++) { const { p, w } = this.v[i], q = forma ? forma(i, p) : p; s.set(0, 0, 0); for (const [o, k] of w) if (k > 0) s.addScaledVector(t.set(...q).applyMatrix4(D[o]), k); a[i * 3] = s.x; a[i * 3 + 1] = s.y; a[i * 3 + 2] = s.z; } this.o.geometry.attributes.position.needsUpdate = true; }
}
export class Corpo {
  constructor(ator, c) {
    this.ator = ator; this.obj = new THREE.Group(); const g = this.corpo = new Malha(); for (const [of, inf] of [[[0, 0], 0], [[32, 0], .5]]) g.caixa(of, [8, 8, 8], [0, 0], 24, 'cabeca', 0, '', inf);
    g.caixa([16, 16], [8, 12, 4], [0, 0], 12, 'tronco');
    for (const [l, s, b, p, p2] of [['D', 1, [40, 16], [0, 16], [0, 32]], ['E', -1, [32, 48], [16, 48], [0, 48]]]) { g.caixa(b, [4, 12, 4], [6 * s, 0], 12, 'braco_' + l, 18, 'antebraco_' + l, -.02); g.caixa(p, [4, 12, 4], [2 * s, 0], 0, 'coxa_' + l, 6, 'canela_' + l, 0); g.caixa(p2, [4, 12, 4], [2 * s, 0], 0, 'coxa_' + l, 6, 'canela_' + l, .24); }
    this.obj.add(g.malha(matLiso([1, 1, 1], { map: pele(c), ator: true })));
    const x = this.extra = new Malha(), e = (k, m) => k.map(v => Math.min(1, v * m)), h = c.chapeu, fa = c.fita;
    x.lisa([-7.2, -7.2, 30.7], [7.2, 7.2, 31.8], 'cabeca', h); x.lisa([-4.8, -4.8, 31.8], [4.8, 4.8, 33.5], 'cabeca', fa); x.lisa([-1, 4.8, 31.9], [1, 5.1, 33.4], 'cabeca', [1, .75, .22]); x.lisa([-4.5, -4.5, 33.5], [4.5, 4.5, 36], 'cabeca', h); x.lisa([-3.3, -3.9, 35.9], [3.3, 2.6, 39], 'ponta0', e(h, 1.1)); x.lisa([-2.1, -3.8, 38.8], [2.1, .4, 41.8], 'ponta1', h); x.lisa([-1.1, -4.2, 41.6], [1.1, -2, 44], 'ponta1', fa);
    for (const s of [-1, 1]) { x.lisa([s * 4.05 - .75, -1.5, 20.5], [s * 4.05 + .75, 1.2, 26], 'cabeca', c.mecha); x.lisa([s * 4.05 - .55, -1.2, 18.6], [s * 4.05 + .55, .8, 20.5], 'cabeca', e(c.mecha, .8)); }
    x.lisa([-3.6, -5, 19.5], [3.6, -4, 27], 'cabeca', c.mecha);
    for (let i = 0; i < 3; i++) x.lisa([-4.6 - i * .45, -5.6, 24.2 - (i + 1) * 5.8], [4.6 + i * .45, -4.9, 24.4 - i * 5.8], 'capa' + i, i === 2 ? e(c.capa, 1) : c.capa); x.lisa([-5.6, -5.65, 6.6], [5.6, -4.85, 7.5], 'capa2', fa); x.lisa([-4.6, -5.4, 23], [4.6, -1.8, 24.6], 'tronco', fa);
    this.obj.add(x.malha(matLiso([1, 1, 1], { vc: true, ator: true })));
    const r = this.r = new Malha(), Y = 4, pl = (cx, cz, w, hh, y0, cor, gr, y = y0 * .55) => r.lisa([cx - w / 2, Y - .2, cz - hh / 2], [cx + w / 2, Y + y, cz + hh / 2], 'cabeca', cor, gr), cl = k => k.map(v => v ** 2.2);
    for (const s of [1, -1]) { pl(s * 2, 27.45, 2.1, 2.5, .06, [.86, .86, .92], 'olho'); pl(s * 1.62, 27.4, 1.25, 2.2, .10, c.iris, 'iris'); pl(s * 1.62, 27.3, .7, 1.3, .12, [.004, .02, .015], 'iris'); pl(s * 1.62 + .3, 28.0, .5, .5, .15, [1, 1, 1], 'iris'); pl(s * 2, 28.78, 2.2, .18, .20, e(cl(c.tez), .82), 'palp'); pl(s * 2, 29.45, 2.3, .5, .28, cl(c.cabelo), 'sobr'); pl(s * 3.05, 25.9, 1.1, .55, .05, [.86, .36, .27]); }
    pl(0, 25.15, 1.9, .3, .08, [.22, .035, .04], 'boca'); pl(0, 26.35, .9, .5, .5, e(cl(c.tez), .93)); this.obj.add(r.malha(matLiso([1, 1, 1], { vc: true, ator: true })));
    this.qual = {}; for (const k in r.g) for (const [a, b] of r.g[k]) { let m = 0; for (let i = a; i < b; i++) m += r.v[i].p[2] / (b - a); for (let i = a; i < b; i++) this.qual[i] = [k, m, Math.sign(r.v[a].p[0] + r.v[a + 2].p[0])]; }
  }
  atualizar(f) {
    const q = this.ator.pose(f), v = this.ator.rosto(f); this.corpo.deformar(q.D); this.extra.deformar(q.D);
    this.r.deformar(q.D, (i, p) => { const k = this.qual[i]; if (!k) return p; let [x, y, z] = p; const [g, m, s] = k, baixo = z < m;
      if (g === 'olho' || g === 'iris') { z = m + (z - m) * (1 + .13 * v.arregalar); if (g === 'iris') { x += .4 * P * v.olhar_x; z += .35 * P * v.olhar_z; } }
      if (g === 'palp' && baixo) z = z + (26.15 * P - z) * v.piscar; if (g === 'palp') z += .25 * P * v.arregalar;
      if (g === 'sobr') { z += .7 * P * v.sobrancelha - (.9 - Math.abs(x / P) * .3) * P * v.raiva + .22 * P * Math.max(0, v.sobrancelha) * (Math.abs(x / P) < 2 ? 1 : -1); }
      if (g === 'boca') { x *= (1 + .4 * v.sorriso) * (1 - .22 * v.boca); if (baixo) z -= 1.35 * P * v.boca; else z += .12 * P * v.sorriso; } return [x, y, z]; });
    return q;
  }
}
