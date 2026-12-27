// Corpo estilizado: formas arredondadas feitas de anéis, juntas contínuas, normais suaves. Deformado em CPU pela pose (sem estado entre quadros).
import * as THREE from 'three';
import { P } from './ator.js'; import { suave, lerp, lim, hash } from './base.js'; import { matLiso } from './luz.js';
const N = 20, lin = k => k.map(v => v ** 2.2), esc = (k, m) => k.map(v => Math.min(1, v * m)), mist = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
// contorno de um anel: elipse "cheia" (exp 2 = oval; 5 = quase caixa)
const volta = (x, y, exp) => [...Array(N).keys()].map(i => { const a = (i + .5) / N * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); return [x * Math.sign(c) * Math.abs(c) ** (2 / exp), y * Math.sign(s) * Math.abs(s) ** (2 / exp)]; });
class Malha {
  constructor() { this.v = []; this.cor = []; this.idx = []; this.g = {}; }
  vert(p, w, c) { this.v.push({ p: p.map(k => k * P), w }); this.cor.push(...c); return this.v.length - 1; }
  // anéis [{z, x, y, cx, cy, e, cor, curva}] de baixo para cima (ou de trás para a frente com eixo 'y'); osso(z, x, y) -> [[nome, peso]]
  corpo(an, osso, { eixo = 'z', grupo, tampa = 1 } = {}) {
    const i0 = this.v.length, sub = []; an.forEach((a, i) => { sub.push(a); }); const T = (a, [x, y]) => { const X = (a.cx || 0) + x, Y = (a.cy || 0) + y + (a.curva || 0) * (x / Math.max(.01, a.x)) ** 2; return eixo === 'z' ? [X, Y, a.z] : [X, a.z, Y]; }, W = typeof osso === 'function' ? osso : () => [[osso, 1]];
    const l = sub.map(a => volta(a.x, a.y, a.e || 3).map(q => { const p = T(a, q); return this.vert(p, W(p[2], p[0], p[1]), a.cor); })), vira = eixo === 'z';
    for (let i = 0; i < l.length - 1; i++) for (let k = 0; k < N; k++) { const a = l[i][k], b = l[i][(k + 1) % N], c = l[i + 1][(k + 1) % N], d = l[i + 1][k]; this.idx.push(...(vira ? [a, b, c, a, c, d] : [a, c, b, a, d, c])); }
    if (tampa) for (const [q, a, inv] of [[l[0], sub[0], vira], [l.at(-1), sub.at(-1), !vira]]) { const p = T(a, [0, 0]), c = this.vert(p, W(p[2], p[0], p[1]), a.cor); for (let k = 0; k < N; k++) this.idx.push(...(inv ? [c, q[(k + 1) % N], q[k]] : [c, q[k], q[(k + 1) % N]])); }
    if (grupo) (this.g[grupo] ||= []).push([i0, this.v.length, an.reduce((t, a) => t + (a.cx || 0), 0) / an.length, an.reduce((t, a) => t + (a.cy || 0), 0) / an.length]);
  }
  bola([x, y, z], [rx, ry, rz], osso, cor, op = {}) { const an = []; for (let i = 0; i <= 8; i++) { const a = -Math.PI / 2 + Math.PI * i / 8, c = Math.max(.02, Math.cos(a)); an.push({ z: z + rz * Math.sin(a), x: rx * c, y: ry * c, cx: x, cy: y, e: op.e || 2, cor }); } this.corpo(an, osso, op); }
  mecha(pts, osso, cor, chato = .6) { const an = pts.map(([x, y, z, r], i) => ({ z, x: r, y: r * chato, cx: x, cy: y, e: 2.4, cor: esc(cor, .82 + .3 * i / pts.length) })).sort((a, b) => a.z - b.z); this.corpo(an, osso); }
  placa(cx, cz, w, h, y0, fundo, cor, grupo, e = 3) { this.corpo([{ z: y0 - .5, x: w / 2, y: h / 2, cx, cy: cz, e, cor }, { z: y0 + fundo * .6, x: w / 2, y: h / 2, cx, cy: cz, e, cor }, { z: y0 + fundo, x: w / 2 * .82, y: h / 2 * .82, cx, cy: cz, e, cor }], 'cabeca', { eixo: 'y', grupo }); }
  malha() { const g = new THREE.BufferGeometry(), n = this.v.length; for (const k of ['position', 'normal']) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.cor), 3)); g.setIndex(this.idx); const m = new THREE.Mesh(g, matLiso([1, 1, 1], { vc: true, ator: true, macio: true })); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; this.o = m; return m; }
  deformar(D, forma) {
    const g = this.o.geometry, a = g.attributes.position.array; for (let i = 0; i < this.v.length; i++) { const { p, w } = this.v[i], q = forma ? forma(i, p) : p; let X = 0, Y = 0, Z = 0; for (const [o, k] of w) if (k > 0) { const e = D[o].elements; X += k * (e[0] * q[0] + e[4] * q[1] + e[8] * q[2] + e[12]); Y += k * (e[1] * q[0] + e[5] * q[1] + e[9] * q[2] + e[13]); Z += k * (e[2] * q[0] + e[6] * q[1] + e[10] * q[2] + e[14]); } a[i * 3] = X; a[i * 3 + 1] = Y; a[i * 3 + 2] = Z; }
    g.attributes.position.needsUpdate = true; g.computeVertexNormals();
  }
}
const junta = (z0, m, a, b) => z => { const k = suave((z - z0 + m) / (2 * m)); return [[a, k], [b, 1 - k]]; };
export class Corpo {
  constructor(ator, c) {
    this.ator = ator; this.obj = new THREE.Group(); const g = this.corpo = new Malha(), R = lin(c.roupa), R2 = esc(R, .62), ouro = lin(c.detalhe), tez = lin(c.tez), cab = lin(c.cabelo), calca = lin(c.calca), bota = lin(c.bota), h = c.chapeu, fa = c.fita;
    const an = (lista, cor) => lista.map(([z, x, y, cy = 0, e = 3, k]) => ({ z, x, y, cy, e, cor: k || cor }));
    // tronco: cintura fina, peito, ombros caídos
    const cint = z => { const k = suave((z - 12) / 4); return [['tronco', k], ['quadril', 1 - k]]; };
    g.corpo(an([[10.6, 3.5, 2.5], [12, 3.45, 2.35], [13.5, 3.2, 2.15], [15.5, 3.35, 2.25], [18, 3.75, 2.45, .05], [20.5, 3.95, 2.45], [22.4, 3.7, 2.2], [23.4, 2.6, 1.7], [23.9, 1.5, 1.3]], R), cint); g.corpo(an([[23.2, 1.35, 1.25], [25, 1.3, 1.25]], esc(tez, .82)), z => [['cabeca', suave((z - 23) / 2)], ['tronco', 1 - suave((z - 23) / 2)]]);
    // faixa clara no peito, cinto e fivela
    g.corpo(an([[13.6, .9, .35, 2.02], [16, .95, .35, 2.18], [19, 1.05, .35, 2.32], [22, 1.0, .35, 2.05]], esc(R, 1.75)), cint); g.corpo(an([[12.9, 3.5, 2.42, 0, 3, ouro], [13.1, 3.62, 2.55, 0, 3, ouro], [14.1, 3.5, 2.48, 0, 3, ouro], [14.3, 3.35, 2.35, 0, 3, ouro]], ouro), cint); g.bola([0, 2.55, 13.6], [.95, .35, .85], z => cint(z), esc(ouro, 1.35), { e: 4 });
    // saia da túnica: acompanha quadril e coxas
    const saia = (z, x) => { const d = lim((13 - z) / 6), l = suave((x + 1.6) / 3.2), k = .96 * suave(d * 1.25); return [['quadril', 1 - k], ['coxa_D', k * l], ['coxa_E', k * (1 - l)]]; };
    g.corpo(an([[7.05, 4.35, 3.25, 0, 2.5, R2], [6.9, 4.75, 3.65, 0, 2.5, ouro], [7.7, 4.72, 3.6, 0, 2.5, ouro], [7.75, 4.62, 3.5, 0, 2.5, esc(R, .85)], [9.5, 4.25, 3.1, 0, 2.6, R], [11.5, 3.75, 2.65, 0, 2.8, R], [13.2, 3.4, 2.35, 0, 3, R]], R), saia, { tampa: 0 }); g.corpo(an([[7.1, 4.3, 3.2, 0, 2.5], [7.4, 4.2, 3.1, 0, 2.5]], R2), saia);
    for (const [l, s] of [['D', 1], ['E', -1]]) {
      const A = 5.2 * s, L = 2 * s, no = (lista, cx, cor) => an(lista, cor).map(q => ({ ...q, cx }));
      // braço: manga que abre no punho, mão com polegar
      const bc = junta(17, 1.7, 'braco_' + l, 'antebraco_' + l);
      g.corpo(no([[12.75, 1.55, 1.5, 0, 2.3, R2], [12.55, 1.95, 1.95, 0, 2.3, ouro], [13.3, 1.95, 1.95, 0, 2.3, ouro], [13.4, 1.86, 1.86, 0, 2.3], [14.8, 1.62, 1.65, 0, 2.3], [16.2, 1.45, 1.5, 0, 2.3], [17, 1.42, 1.5, 0, 2.3], [17.8, 1.45, 1.52, 0, 2.3], [19.5, 1.55, 1.6, 0, 2.3], [21.4, 1.65, 1.7, 0, 2.3], [22.6, 1.45, 1.5, 0, 2.2], [23.3, .8, .9, 0, 2]], A, R), bc);
      const an_ = 'antebraco_' + l; g.corpo(no([[13.2, .85, .9, 0, 2.3], [12.4, .92, 1.0, .05, 2.4], [11.4, 1.02, 1.25, .12, 2.6], [10.4, .92, 1.15, .15, 2.6], [9.75, .55, .8, .15, 2.3]].reverse(), A, tez), an_); g.mecha([[A - .55 * s, .95, 12.0, .42], [A - .6 * s, 1.45, 11.3, .42], [A - .6 * s, 1.6, 10.7, .34]], an_, tez, 1);
      // perna, bota com cano, sola e biqueira
      const pn = junta(7, 1.6, 'coxa_' + l, 'canela_' + l); g.corpo(no([[2, 1.15, 1.2, -.4, 2.3], [4.5, 1.3, 1.4, -.3, 2.3], [6.2, 1.42, 1.5, -.1, 2.3], [7, 1.45, 1.55, 0, 2.3], [7.8, 1.45, 1.5, 0, 2.3], [9.2, 1.3, 1.3, 0, 2.3], [10.4, .9, .9, 0, 2.3], [11.2, .4, .4, 0, 2.3]], L, calca), pn);
      const tb = z => { const k = suave((z - 1.7) / 1.6); return [['canela_' + l, k], ['pe_' + l, 1 - k]]; }, sola = esc(bota, .42), cano = esc(bota, 1.7);
      g.corpo(no([[2.4, 1.62, 1.75, -.35, 2.6], [3.6, 1.6, 1.7, -.4, 2.5], [4.8, 1.72, 1.82, -.35, 2.5], [5.0, 1.98, 2.08, -.35, 2.5, cano], [5.9, 2.02, 2.12, -.35, 2.5, cano], [6.1, 1.6, 1.7, -.35, 2.5, cano]], L, bota), tb);
      g.corpo(no([[0, 1.72, 2.5, .5, 3, sola], [.08, 1.86, 2.5, .5, 3, sola], [.62, 1.9, 2.52, .5, 3, sola], [.66, 1.78, 2.42, .48, 3], [1.4, 1.8, 2.36, .42, 2.8], [2.1, 1.72, 2.05, .1, 2.6], [2.9, 1.6, 1.75, -.3, 2.5], [3.4, 1.4, 1.5, -.38, 2.4]], L, bota), tb);
    }
    this.obj.add(g.malha());
    // cabeça, orelhas, cabelo, chapéu, capa
    const x = this.extra = new Malha(); x.corpo(an([[23.75, 1.5, 1.5, .5, 2.4], [24.1, 2.55, 2.5, .65, 2.6], [24.8, 3.35, 3.2, .45, 2.8], [25.9, 3.85, 3.72, .22, 3.1], [27.4, 4.08, 3.92, .08, 3.3], [29.4, 4.08, 3.9, 0, 3.3], [31, 3.8, 3.6, 0, 3], [32, 2.9, 2.7, 0, 2.6]], tez), 'cabeca'); for (const s of [1, -1]) { x.bola([s * 4.1, -.1, 27.1], [.5, .75, .95], 'cabeca', esc(tez, .92)); x.bola([s * 2.3, 3.33, 25.75], [.68, .42, .40], 'cabeca', mist(tez, [.85, .22, .18], .42)); }
    const nuca = z => { const k = suave((24.5 - z) / 5); return [['cabeca', 1 - k * .55], ['tronco', k * .55]]; };
    x.corpo(an([[17.8, 1.3, .8, -3.3, 2.3, esc(cab, .62)], [19, 2.7, 1.3, -3.3, 2.3, esc(cab, .72)], [21.5, 3.9, 1.9, -3.05, 2.4, esc(cab, .85)], [24.5, 4.45, 2.6, -2.2, 2.6], [27.5, 4.6, 3.0, -1.6, 2.8], [30, 4.55, 3.4, -1.1, 2.8], [31.4, 4.3, 3.9, -.3, 2.7], [32.2, 3.3, 3.0, -.3, 2.5]], cab), nuca);
    // franja em mechas, cada uma com um tom
    [[-3.55, 28.2, .95], [-2.45, 29.35, .95], [-1.2, 29.75, .9], [.1, 29.2, 1.0], [1.35, 29.85, .85], [2.5, 29.45, .95], [3.55, 28.0, .95]].forEach(([cx, z, r], i) => { const o = .5 * (i % 2 ? 1 : -1), Y = 3.95 - Math.abs(cx) * .13 - (Math.abs(cx) > 3 ? .45 : 0); x.mecha([[cx + o * .7, Y, z - .5, .1], [cx + o * .4, Y + .12, z, .5], [cx, Y + .1, z + .9, r], [cx * .95, Y - .1, 31.2, r * 1.05], [cx * .8, Y - .9, 32, r * .7]], 'cabeca', esc(cab, .9 + .3 * hash(i, 5)), .55); });
    for (const s of [-1, 1]) { const fr = z => { const k = suave((25 - z) / 5); return [['cabeca', 1 - k * .5], ['tronco', k * .5]]; }; x.mecha([[s * 3.5, 2.0, 18.3, .12], [s * 3.65, 2.05, 19.6, .62], [s * 3.95, 1.9, 21.8, .92], [s * 4.15, 1.5, 24.5, 1.0], [s * 4.15, 1.6, 27.5, .95], [s * 4.0, 1.7, 30.6, .9]], fr, esc(cab, 1.1), .9); x.corpo([{ z: 19.7, x: .72, y: .66, cx: s * 3.68, cy: 2.03, e: 2.3, cor: fa }, { z: 20.4, x: .86, y: .78, cx: s * 3.78, cy: 2, e: 2.3, cor: fa }], fr); }
    const dobra = z => { const a = suave((z - 34.5) / 3), b = suave((z - 38) / 3); return [['cabeca', 1 - a], ['ponta0', a * (1 - b)], ['ponta1', a * b]]; };
    x.corpo([[30.55, 4.4, 4.3], [30.15, 7.7, 7.4], [30.45, 8.1, 7.8], [31.0, 7.6, 7.3], [31.5, 5.2, 5.1], [32, 4.75, 4.65]].map(([z, a, b], i) => ({ z, x: a, y: b, cy: -.2, e: 2.1, cor: i < 2 ? esc(h, .55) : i === 2 ? esc(h, 1.5) : h })), (z, X, Y) => [['cabeca', 1]]);
    x.corpo(an([[31.4, 4.7, 4.6, -.2, 2.1, h], [33.4, 4.45, 4.35, -.25, 2.1, h], [35.5, 3.7, 3.55, -.5, 2.1, esc(h, 1.08)], [37.5, 2.95, 2.8, -.9, 2.1, h], [39.5, 2.2, 2.05, -1.4, 2.1, esc(h, 1.08)], [41.5, 1.45, 1.35, -2.0, 2.1, h], [43.4, .75, .7, -2.5, 2.1, esc(h, 1.15)], [44, .35, .3, -2.6, 2.1, h]], h), dobra); x.bola([0, -2.75, 44.4], [.85, .85, .85], 'ponta1', esc(fa, 1.2));
    x.corpo(an([[31.75, 4.78, 4.68, -.2, 2.1], [32, 4.92, 4.82, -.2, 2.1], [33.3, 4.78, 4.68, -.22, 2.1], [33.5, 4.55, 4.45, -.25, 2.1]], fa), 'cabeca'); x.bola([0, 4.6, 32.65], [1.0, .32, .95], 'cabeca', [1, .75, .22], { e: 4 });
    // capa macia: abraça as costas e abre embaixo; gola sobre os ombros
    const pano = z => { const u = lim((24 - z) / 5.8, 0, 2.999), i = Math.min(1, Math.floor(Math.max(0, u - .5))), k = suave(lim(u - .5 - i)); return [['capa' + i, 1 - k], ['capa' + (i + 1), k]]; }, dentro = esc(c.capa, 1.0); const ab = []; for (let i = 0; i <= 14; i++) { const u = i / 14, z = lerp(5.4, 23.6, u), f = 1 - u; ab.push({ z, x: lerp(3.7, 6.3, f ** .8), y: .24, cy: -2.75 - 1.15 * suave(f * 2.2), curva: lerp(1.9, 1.5, f), e: 2.6, cor: i < 1 ? fa : dentro }); } x.corpo(ab, pano);
    x.corpo(an([[20.9, 4.9, 3.0, -.1, 2.3, fa], [20.75, 5.35, 3.35, -.1, 2.3, fa], [21.35, 5.3, 3.3, -.1, 2.3, fa], [21.45, 5.15, 3.18, -.1, 2.3], [22.6, 4.5, 2.8, -.1, 2.3], [23.6, 3.1, 2.25, -.1, 2.3], [24.2, 2.1, 1.85, -.1, 2.3], [24.6, 2.0, 1.8, -.15, 2.3]], esc(c.capa, 1.25)), 'tronco'); x.bola([0, 2.6, 22.6], [.75, .4, .75], 'tronco', [1, .75, .22]);
    this.obj.add(x.malha());
    // rosto: olhos grandes com pálpebra, íris em dois tons, brilho, sobrancelha e boca com dentes e língua
    const r = this.r = new Malha(), Y = 3.86; for (const s of [1, -1]) {
      r.placa(s * 1.85, 27.35, 2.1, 2.75, Y - .12, .16, [.90, .90, .95], 'olho', 2.6); r.placa(s * 1.68, 27.25, 1.55, 2.25, Y + .03, .06, esc(c.iris, .45), 'iris', 2.3); r.placa(s * 1.68, 26.98, 1.28, 1.6, Y + .07, .05, esc(c.iris, 1.5), 'iris', 2.3); r.placa(s * 1.68, 27.25, .72, 1.25, Y + .10, .05, [.006, .012, .02], 'iris', 2.3); r.placa(s * 1.68 + .34, 27.85, .52, .6, Y + .14, .05, [1, 1, 1], 'iris', 2.2); r.placa(s * 1.68 - .32, 26.65, .26, .3, Y + .14, .05, [.85, .95, 1], 'iris', 2.2);
      r.placa(s * 1.87, 28.72, 2.45, .34, Y + .02, .34, [.05, .014, .012], 'palp', 2.6); r.placa(s * 1.9, 29.55, 1.95, .42, Y - .02, .34, esc(cab, .8), 'sobr', 2.4);
    }
    r.placa(0, 25.05, 1.75, .34, Y - .1, .12, [.16, .018, .025], 'boca', 2.3); r.placa(0, 25.13, 1.3, .16, Y + .0, .06, [.92, .9, .88], 'dente', 3); r.placa(0, 24.96, .9, .12, Y + .0, .05, [.72, .16, .17], 'lingua', 2.2); r.bola([0, Y + .05, 26.1], [.42, .42, .36], 'cabeca', mist(tez, [.8, .25, .2], .16)); this.obj.add(r.malha());
    this.qual = {}; for (const k in r.g) for (const [a, b, mx, mz] of r.g[k]) for (let i = a; i < b; i++) this.qual[i] = [k, mz * P, Math.sign(mx), mx * P];
  }
  atualizar(f) {
    const q = this.ator.pose(f), v = this.ator.rosto(f); this.corpo.deformar(q.D); this.extra.deformar(q.D);
    this.r.deformar(q.D, (i, p) => { const k = this.qual[i]; if (!k) return p; let [x, y, z] = p; const [g, m, s, mx] = k, fecha = v.piscar;
      if (g === 'olho' || g === 'iris') { const c0 = 27.35 * P, am = 1 + .14 * v.arregalar - .10 * v.sorriso; z = c0 + (z - c0) * am; if (g === 'iris') { x += .38 * P * v.olhar_x; z += .32 * P * v.olhar_z; } const piso = 26.15 * P; z = lerp(z, piso + (z - piso) * .06, fecha); }
      if (g === 'palp') { const lado = Math.abs(x) - Math.abs(mx); z += .19 * P * v.arregalar - .14 * P * v.sorriso - Math.max(0, lado) * .30 * (1 - fecha) + (26.2 - 28.6) * P * fecha; z -= Math.max(0, -lado) * .10 * (1 - fecha); }
      if (g === 'sobr') { const u = (Math.abs(x) - Math.abs(mx)) / P; z += .62 * P * v.sobrancelha - (.55 - u * .5) * P * v.raiva - (u * u * .22) * P - u * (.13 + .24 * Math.max(0, v.sobrancelha)) * P; }
      if (g === 'boca' || g === 'dente' || g === 'lingua') { const ab = Math.max(0, v.boca - .04), lar = (1 + .34 * v.sorriso) * (1 - .20 * ab), u = x / (.875 * P); x *= lar; const canto = u * u * (.42 * v.sorriso - .10) * P, topo = 25.2 * P + .10 * P * v.sorriso;
        if (g === 'boca') z = z > m ? topo + canto : topo - (.30 + 1.30 * ab) * P * Math.sqrt(Math.max(.05, 1 - .75 * u * u)) + canto; else if (g === 'dente') { z = topo - .06 * P + (z - m) * (.3 + 1.2 * Math.min(1, ab * 2)) - .05 * P + canto * .6; if (ab < .12) y -= .4 * P; } else { z = topo - (.20 + 1.12 * ab) * P + (z - m) * (1 + 3 * ab) + .12 * P; if (ab < .25) y -= .4 * P; } } return [x, y, z]; });
    return q;
  }
}
