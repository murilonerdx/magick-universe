// Personagem de blocos com caminhada SEM DESLIZE por construção. Porte de lib/ator.py.
// Eixos: Z para cima, frente = +Y, direita = +X. Quadros a 24 por segundo (aceita fração).
import { Matrix4, Vector3 } from 'three';
import { suave, lerp, lerpv, lim, sorteio } from './base.js';
export const P = 1.8 / 32;
const COXA = 5 * P, PERNA = 10 * P, SOLA = 2 * P, TORN = 2 * P, ATRAS = -.5 * P, CALC = -2 * P, PONTA = 3 * P, OMB = 5.2, T0 = 2 * Math.PI;
const ESTILOS = {
  andar: { passada: .96, apoio: .60, quadril: .612, osc: .012, bate: .30, solta: .80, braco: .55, cotovelo: .25, inclina: .05, pe: .10, v: 1.5 },
  furtivo: { passada: .80, apoio: .66, quadril: .560, osc: .008, bate: -.10, solta: .55, braco: .25, cotovelo: .75, inclina: .32, pe: .13, v: .8 },
  correr: { passada: 1.75, apoio: .36, quadril: .580, osc: -.030, bate: .10, solta: .80, braco: .95, cotovelo: 1.35, inclina: .26, pe: .20, v: 4.6 },
};
// braço: (frente/cima, abrir, cotovelo); tronco/cabeca: (inclinar, girar) somados
const GESTOS = {
  erguer_mao: [[0, {}], [.12, { D: [-.25, .12, .5], tronco: [-.05, 0] }], [.42, { D: [1.62, .02, .22], cabeca: [.05, 0], tronco: [.10, .10] }], [1, { D: [1.68, .02, .12], cabeca: [.05, 0], tronco: [.10, .10] }]],
  susto: [[0, {}], [.16, { D: [1.35, .55, 1.3], E: [1.2, .7, 1.35], tronco: [-.30, 0], cabeca: [.1, 0] }], [1, { D: [1.0, .5, 1.4], E: [.95, .5, 1.45], tronco: [-.2, 0] }]],
  escutar: [[0, {}], [.3, { cabeca: [.02, .16], tronco: [.05, .04] }], [1, { cabeca: [.02, .16], tronco: [.05, .04] }]],
  aflita: [[0, {}], [.3, { D: [.55, -.12, 1.5], E: [.4, -.1, 1.2], tronco: [.03, 0] }], [1, { D: [.55, -.12, 1.5], E: [.4, -.1, 1.2], tronco: [.03, 0] }]],
};
const V = (x, y, z) => new Vector3(x, y, z);
const frente = y => V(-Math.sin(y), Math.cos(y), 0), direita = y => V(Math.cos(y), Math.sin(y), 0);
const RX = a => new Matrix4().makeRotationX(a), RY = a => new Matrix4().makeRotationY(a), RZ = a => new Matrix4().makeRotationZ(a);
const T = (x, y, z) => x.isVector3 ? new Matrix4().makeTranslation(x.x, x.y, x.z) : new Matrix4().makeTranslation(x, y, z);
const mul = (...m) => m.reduce((a, b) => a.clone().multiply(b));

export class Ator {
  constructor(nome, chao, semente = 1) { Object.assign(this, { nome, chao, seg: [], ges: [], olh: [], fal: [], exp: [] }); const r = sorteio(semente); this.fase0 = r() * 6; this.r = r; this.pisca = []; let f = 20; while (f < 4000) { this.pisca.push(f); f += 45 + r() * 65; } }
  em(a, x, y, graus = 0) { this.seg.push({ tipo: 'pose', a, b: a, p: V(x, y, 0), y: graus * Math.PI / 180 }); return this; }
  _fim() { const g = this.seg.at(-1); return g.tipo === 'andar' ? [g.pts.at(-1), g.yaws.at(-1)] : [g.p, g.tipo === 'giro' ? g.y1 : g.y]; }
  _livre(a) { if (a < this.seg.at(-1).b) throw Error(`${this.nome}: ação no quadro ${a} começa antes do fim da anterior (${this.seg.at(-1).b})`); }
  andar(a, pontos, estilo = 'andar', velocidade) {
    const [p0, y0] = this._fim(), pp = [p0, ...pontos.map(p => V(p[0], p[1], 0))]; this._livre(a);
    const ini = pp[0].clone().addScaledVector(frente(y0), -pp[1].distanceTo(pp[0])), n1 = pp.at(-1), q = [ini, ...pp, n1.clone().multiplyScalar(2).sub(pp.at(-2))], pts = [];
    for (let i = 1; i < q.length - 2; i++) for (let k = 0; k < 24; k++) {
      const [A, B, C, D] = q.slice(i - 1, i + 3), t = k / 24, c = (a, b, c, d) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3);
      pts.push(V(c(A.x, B.x, C.x, D.x), c(A.y, B.y, C.y, D.y), 0));
    }
    pts.push(n1); const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
    let ys = []; pts.forEach((_, i) => { const d = pts[Math.min(i + 1, pts.length - 1)].clone().sub(pts[Math.max(i - 1, 0)]), y = Math.atan2(-d.x, d.y), ref = ys.length ? ys.at(-1) : y0; ys.push(ref + ((y - ref + Math.PI) % T0 + T0) % T0 - Math.PI); });
    if (Math.abs(ys[0] - y0) > .62) throw Error(`${this.nome}: caminhada começa fora da direção; use girar()`);
    ys = ys.map((y, i) => lerp(y0, y, suave(cum[i] / Math.min(.5, cum.at(-1)))));
    const e = ESTILOS[estilo], v = velocidade || e.v, S = cum.at(-1), be = e.apoio > .5 ? .5 : .3, n = Math.max(2, Math.round(S / (e.passada / 2) + 2 - 2 * be)), dur = Math.max(8, Math.round((S / v + .35) * 24));
    this.seg.push({ tipo: 'andar', a, b: a + dur, pts, cum, yaws: ys, S, pas: 2 * S / (n - 2 + 2 * be), n, be, e, v }); return a + dur;
  }
  girar(a, graus, dur) { // gira no lugar trocando os pés: um apoia enquanto o outro pisa na nova direção
    this._livre(a); const [p, y0] = this._fim(), y1 = graus * Math.PI / 180, n = 2 * Math.max(1, Math.ceil(Math.abs(y1 - y0) / .8)), d = dur || n * 7;
    this.seg.push({ tipo: 'giro', a, b: a + d, p, y0, y1, n }); return a + d;
  }
  gesto(a, b, nome, forca = 1) { this.ges.push([a, b, GESTOS[nome], forca]); return this; }
  olhar(a, b, alvo) { this.olh.push([a, b, alvo]); return this; } // alvo: [x,y,z] ou f=>[x,y,z]
  falar(a, env) { this.fal.push([a, a + env.length, env]); return this; }
  expressao(a, b, k) { this.exp.push([a, b, k]); return this; }

  _caminho(g, d) { const c = g.cum; let i = 0; while (i < c.length - 2 && c[i + 1] <= d) i++; const u = lim((d - c[i]) / Math.max(1e-9, c[i + 1] - c[i])); return [g.pts[i].clone().lerp(g.pts[i + 1], u), lerp(g.yaws[i], g.yaws[i + 1], u)]; }
  estado(f) {
    let g = this.seg[0]; for (const k of this.seg) if (f >= k.a) g = k;
    if (g.tipo === 'andar' && f < g.b) return this._andando(g, (f - g.a) / (g.b - g.a));
    if (g.tipo === 'giro') return this._girando(g, lim((f - g.a) / (g.b - g.a)));
    const [p, y] = g.tipo === 'andar' ? [g.pts.at(-1), g.yaws.at(-1)] : [g.p, g.y]; return this._parado(p, y, this.chao(p.x, p.y));
  }
  _parado(p, y, z) {
    const pes = {}; for (const [l, k] of [['D', 1], ['E', -1]]) pes[l] = { c: p.clone().addScaledVector(direita(y), k * SOLA), y, z, apoio: true, alt: 0 };
    return { p: p.clone(), z, y, pes, act: 0, fase: 0, v: 0, e: ESTILOS.andar, h: PERNA * .998 + TORN, lean: 0 };
  }
  _girando(g, u) {
    const st = this._parado(g.p, lerp(g.y0, g.y1, suave(u)), this.chao(g.p.x, g.p.y)), s = u * g.n, prim = g.y1 > g.y0 ? 'E' : 'D';
    for (const [l, k] of [['D', 1], ['E', -1]]) {
      const of = l === prim ? 0 : 1, m = g.n / 2, i = Math.floor((s - of) / 2), w = lim(s - of - 2 * i), yy = j => lerp(g.y0, g.y1, lim((j + (of ? 0 : 0)) / m));
      const y = s < of ? g.y0 : i >= m ? g.y1 : lerp(yy(i), yy(i + 1), suave(w)), voa = s >= of && i < m && w > 0 && w < 1;
      st.pes[l] = { c: g.p.clone().addScaledVector(direita(y), k * SOLA), y, z: st.z, A: { c: null, y: yy(i), z: st.z }, B: { c: null, y: yy(i + 1), z: st.z }, h: suave(w), apoio: !voa, alt: voa ? .07 * Math.sin(Math.PI * w) : 0 };
      for (const q of [st.pes[l].A, st.pes[l].B]) q.c = g.p.clone().addScaledVector(direita(q.y), k * SOLA);
    }
    st.h -= .03 * Math.sin(Math.PI * u); return st;
  }
  _andando(g, u) {
    const { e, S, pas, n } = g, r = Math.min(.45, .28 * 24 / (g.b - g.a) * 1.6);
    const area = x => (x < r ? x * x / (2 * r) : x < 1 - r ? x - r / 2 : (1 - r) - (1 - x) ** 2 / (2 * r)) / (1 - r);
    const d = S * area(u), [p, y] = this._caminho(g, d), act = suave(Math.min(d, S - d) / .30), f0 = .05, pes = {}, m0 = pas / 2 * g.be;
    const meio = x => x < m0 ? x / m0 : x > S - m0 ? n - (S - x) / m0 : 1 + (x - m0) / (pas / 2), volta = h => h < 1 ? h * m0 : h > n - 1 ? S - (n - h) * m0 : m0 + (h - 1) * pas / 2;
    const ult = i => Math.floor(n / 2 + f0 + i * .5 + 1e-6), hd = meio(d) / 2, ap = (i, k) => e.apoio < .55 && (k <= 0 || k >= ult(i)) ? .60 : e.apoio;
    for (const [l, i, sx] of [['D', 0, 1], ['E', 1, -1]]) {
      const fi = hd + f0 + i * .5, k = Math.floor(fi + 1e-9), q = fi - k, D = ap(i, k);
      const planta = k => { const m = k <= 0 ? 0 : k >= ult(i) ? S : lim(volta(2 * (k + ap(i, k) / 2 - f0 - i * .5)), 0, S), [c, yy] = this._caminho(g, m); c.addScaledVector(direita(yy), sx * SOLA); return [c, yy, this.chao(c.x, c.y)]; };
      const [A, ya, za] = planta(k);
      const bate = k <= 0 ? 0 : e.bate * act, solta = k >= ult(i) ? 0 : e.solta * act, rola = u => bate * (1 - suave(u / .20)) - solta * lim((u - .52) / .48) ** 2;
      if (q <= D + 1e-9) pes[l] = { c: A, y: ya, z: za, apoio: true, alt: 0, rola: rola(q / D) };
      else {
        const w = (q - D) / (1 - D), [B, yb, zb] = planta(k + 1), h = suave(w), sobe = Math.abs(zb - za);
        const b1 = e.bate * act; pes[l] = { A: { c: A, y: ya, z: za, rola: -solta }, B: { c: B, y: yb, z: zb, rola: b1 }, rola: lerp(-solta, b1, suave(w * 1.05)) - .25 * solta * Math.sin(Math.PI * lim(w * 2.2)) * (w < .4545 ? 1 : 0), h, c: A.clone().lerp(B, h), y: lerp(ya, yb, h), z: lerp(za, zb, suave(zb > za ? w * 1.6 : w * 1.6 - .6)), apoio: false, alt: (e.pe + sobe * .35) * Math.max(0, Math.sin(Math.PI * w)) ** 1.2 };
      }
    }
    const fase = hd + f0; let zc = 0; for (let k = 0; k < 13; k++) { const c = this._caminho(g, lim(d - .3 + k * .05, 0, S))[0]; zc += this.chao(c.x, c.y) / 13; }
    return { p, z: zc, y, pes, act, fase, v: g.v * Math.min(1, act), e, h: lerp(PERNA * .998 + TORN, e.quadril + e.osc * Math.cos(4 * Math.PI * (fase - e.apoio / 2)), act), lean: e.inclina * act };
  }
  _osso(quadril, pt, F, X) { // IK analítico de dois ossos: tornozelo -> joelho e orientações
    const base = up => { const x = X.clone().addScaledVector(up, -X.dot(up)).normalize(); return new Matrix4().makeBasis(x, up.clone().cross(x), up); }; // pelo eixo lateral: não vira quando a canela fica na horizontal
    const v = pt.clone().sub(quadril), D = Math.min(v.length(), PERNA * .99995), dir = v.normalize(), a = Math.acos(lim(D / (2 * COXA), -1, 1)), eixo = X.clone().addScaledVector(dir, -X.dot(dir)).normalize();
    const jo = quadril.clone().addScaledVector(dir.clone().applyAxisAngle(eixo, a), COXA); return [jo, pt, base(quadril.clone().sub(jo).normalize()), base(jo.clone().sub(pt).normalize())];
  }
  _pe({ c, y, z, rola = 0 }) { // pé inteiro: gira no calcanhar (rola > 0) ou na ponta (rola < 0); o ponto de giro não sai do lugar
    const piv = rola > 0 ? CALC : PONTA; return mul(T(c.x, c.y, z), RZ(y), T(0, piv, 0), RX(rola), T(0, -piv, 0));
  }
  _perna(quadril, pe) {
    const F = frente(pe.y), X = direita(pe.y), torn = M => V(0, ATRAS, TORN).applyMatrix4(M); let M;
    if (pe.apoio) M = this._pe(pe);
    else { // no ar: o tornozelo vai de onde o pé soltou até onde vai pisar; a sola nunca entra no chão
      const a = torn(this._pe(pe.A)), b = torn(this._pe(pe.B)), t = a.lerp(b, pe.h); t.z = t.z - lerp(pe.A.z, pe.B.z, pe.h) + pe.z + pe.alt; const G = mul(RZ(pe.y), RX(pe.rola || 0)), o = V(0, ATRAS, TORN).applyMatrix4(G); M = mul(T(t.sub(o)), G);
      const baixo = Math.min(...[CALC, PONTA].map(k => V(0, k, 0).applyMatrix4(M).z)) - pe.z; if (baixo < 0) M = mul(T(0, 0, -baixo), M);
    }
    const pt = torn(M), d = pt.clone().sub(quadril), L = PERNA * .9997; if (d.length() > L) { const q2 = quadril.clone().add(d.setLength(L)); M = mul(T(q2.clone().sub(pt)), M); pt.copy(q2); }
    return [...this._osso(quadril, pt, F, X), M];
  }
  _camada(f, chave, neutro) {
    let v = neutro;
    for (const [a, b, ks, fo] of this.ges) {
      if (f < a || f > b) continue; const t = (f - a) / Math.max(1, b - a), w = fo * suave((f - a) / 5) * suave((b - f) / 7);
      let i = 0; ks.forEach((k, n) => { if (k[0] <= t) i = n; }); const j = Math.min(i + 1, ks.length - 1), u = j > i ? suave((t - ks[i][0]) / (ks[j][0] - ks[i][0])) : 0;
      const soma = chave === 'tronco' || chave === 'cabeca', z = soma ? [0, 0] : neutro, alvo = lerpv(ks[i][1][chave] || z, ks[j][1][chave] || z, u);
      v = soma ? v.map((x, n) => x + alvo[n] * w) : lerpv(v, alvo, w);
    }
    return v;
  }
  _corpo(f) { // raiz, tronco e cabeça (barato: usado também no passado, para atrasar capa e chapéu)
    const st = this.estado(f), { y, act, fase: fa } = st, resp = Math.sin(f / 24 * T0 * .28 + this.fase0), q = V(st.p.x, st.p.y, st.z + st.h).addScaledVector(direita(y), -.018 * Math.sin(T0 * fa) * act);
    for (const l of ['D', 'E']) { const pe = st.pes[l]; if (pe.apoio) { const hj = q.clone().addScaledVector(direita(y), l === 'D' ? SOLA : -SOLA), t = V(0, ATRAS, TORN).applyMatrix4(this._pe(pe)), dd = Math.hypot(t.x - hj.x, t.y - hj.y); q.z = Math.min(q.z, t.z + Math.sqrt(Math.max(.01, (PERNA * .9993) ** 2 - dd * dd))); } }
    const giro = .12 * Math.cos(T0 * fa) * act, [tp, ty] = this._camada(f, 'tronco', [st.lean, giro]), Rt = mul(RZ(y + ty), RX(-tp)), tronco = mul(T(q), Rt, T(0, 0, -12 * P));
    const pesc = V(0, 0, (24 + .06 * resp) * P).applyMatrix4(tronco); let [hp, hy] = this._camada(f, 'cabeca', [.03 * Math.cos(2 * T0 * fa) * act + .012 * resp, 0]); hy += y; hp -= tp * .15;
    for (const [a, b, al] of this.olh) if (f >= a && f <= b + 8) {
      const w = suave((f - a) / 9) * suave((b + 8 - f) / 8), A = typeof al === 'function' ? al(f) : al, v = V(...A).sub(pesc); v.z -= 4 * P;
      const dy = (((Math.atan2(-v.x, v.y) - y + Math.PI) % T0) + T0) % T0 - Math.PI; hy = lerp(hy, y + lim(dy, -1.2, 1.2), w); hp = lerp(hp, lim(Math.atan2(v.z, Math.hypot(v.x, v.y)), -.8, .8), w);
    }
    for (const [a, b] of this.fal) if (f >= a && f <= b) { const w = suave((f - a) / 6) * suave((b - f) / 6); hp += .06 * w * Math.sin(f * .45); hy += .045 * w * Math.sin(f * .27); }
    return { st, resp, q, Rt, tronco, pesc, hp, hy };
  }
  pose(f) {
    const { st, resp, q, Rt, tronco, pesc, hp, hy } = this._corpo(f), { e, y, act, fase: fa } = st, D = { tronco }, info = {}, gq = -.16 * Math.cos(T0 * fa) * act; D.quadril = mul(T(q), RZ(y + gq), RY(.05 * Math.sin(T0 * fa) * act), RX(-st.lean * .5), T(0, 0, -12 * P));
    for (const [k, sx] of [['D', 1], ['E', -1]]) {
      const hj = q.clone().addScaledVector(direita(y), sx * SOLA), [jo, pt, Rc, Rk, pe] = this._perna(hj, st.pes[k]);
      D['coxa_' + k] = mul(T(hj), Rc, T(-2 * sx * P, 0, -12 * P)); D['canela_' + k] = mul(T(jo), Rk, T(-2 * sx * P, 0, -7 * P)); D['pe_' + k] = mul(pe, T(-2 * sx * P, 0, 0)); info[k] = [st.pes[k].apoio, st.pes[k].z];
      const fs = k === 'D' ? 0 : .5, sw = -Math.cos(T0 * (fa + fs) - .15) * e.braco * act;
      const [bp, ba, bc] = this._camada(f, k, [sw + .03 * resp, .06 + .02 * resp, .10 + e.cotovelo * act * (1 + .3 * sw)]), om = V(OMB * sx * P, 0, 22 * P).applyMatrix4(tronco), Rb = mul(Rt, RY(-sx * ba), RX(bp));
      D['braco_' + k] = mul(T(om), Rb, T(-OMB * sx * P, 0, -22 * P)); const co = V(0, 0, -5 * P).applyMatrix4(Rb).add(om); D['antebraco_' + k] = mul(T(co), Rb, RX(bc), T(-OMB * sx * P, 0, -17 * P));
    }
    D.cabeca = mul(T(pesc), RZ(hy), RX(hp), T(0, 0, -24 * P));
    let corte = 0; for (const g of this.seg) if (g.tipo === 'pose' && f >= g.a) corte = g.a; const antes = at => Math.max(corte, f - at); // nunca olha para trás de um corte
    // sobreposição: a capa e a ponta do chapéu seguem o corpo com atraso
    let M = mul(tronco, T(0, -2.4 * P, 24 * P)); [1.5, 4, 7].forEach((at, i) => {
      const p = this.estado(antes(at)), a = i === 0 ? .09 + .36 * Math.tanh(.42 * p.v ** .8) : .03 + .16 * Math.tanh(.3 * p.v), o = Math.sin(2 * T0 * p.fase) * p.act * .06 + .03 * Math.sin(f * .11 - i * .9 + this.fase0), lado = lim(((p.y - y + Math.PI * 3) % T0) - Math.PI, -.5, .5) * .5;
      M = mul(M, RY(lado * (i === 0 ? 1 : .3)), RX(-Math.max(i ? -.06 : .06, a + o))); D['capa' + i] = mul(M, T(0, 2.4 * P, -(24 - i * 5.8) * P)); M = mul(M, T(0, 0, -5.8 * P));
    });
    let H = D.cabeca; [3, 6].forEach((at, i) => { const c = this._corpo(antes(at)), h0 = [36, 39][i], ay = lim((((c.hy - hy) % T0 + 3 * Math.PI) % T0) - Math.PI, -.8, .8), ap = lim(c.hp - hp, -.5, .5); H = mul(H, T(0, -.6 * P, h0 * P), RY(-ay * .45), RX(ap * .6 - .05 * st.v * .5 + .035 * Math.sin(f * .13 + i)), T(0, .6 * P, -h0 * P)); D['ponta' + i] = H; });
    return { D, info, st, cabeca: V(0, 0, 28 * P).applyMatrix4(D.cabeca), mao: V(OMB * P, .3 * P, 10.8 * P).applyMatrix4(D.antebraco_D) };
  }
  rosto(f) {
    const v = { piscar: 0, boca: 0, sorriso: 0, sobrancelha: 0, olhar_x: 0, olhar_z: 0, raiva: 0, arregalar: 0 };
    for (const p of this.pisca) { const d = Math.abs(f - p); if (d < 3) v.piscar = Math.max(v.piscar, suave(1.5 - d / 2)); }
    for (const [a, b, ks] of this.exp) if (f >= a && f <= b) for (const k in ks) v[k] = lerp(v[k], ks[k], suave((f - a) / 4) * suave((b - f) / 5));
    for (const [a, b, env] of this.fal) if (f >= a && f < b) { const i = Math.floor(f - a); v.boca = lerp(env[i] || 0, env[i + 1] || 0, f - a - i); }
    return v;
  }
  passos(a, b) { // instantes (quadros) em que cada pé toca o chão
    const r = []; let ant = null; for (let f = a; f < b; f += .25) { const s = this.estado(f), troca = this.seg.some(g => g.tipo === 'pose' && f - g.a >= 0 && f - g.a < .5); for (const l of ['D', 'E']) if (ant && !troca && s.pes[l].apoio && !ant[l].apoio) r.push({ q: f, pe: l, v: s.v }); ant = s.pes; } return r;
  }
}
export function verificar(ator, ini, fim, tol = .004) {
  const trocas = new Set(ator.seg.filter(g => g.tipo === 'pose').map(g => g.a)), ant = {}; let ar = [0, 0], desl = [0, 0], fundo = [0, 0], alto = [0, 0], salto = [0, 0], membro = [0, 0], pa;
  for (let f = ini; f < fim; f++) {
    const { D, info, cabeca } = ator.pose(f);
    for (const [k, sx] of [['D', 1], ['E', -1]]) {
      const c = [[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => V((2 * sx + 2 * a) * P, b > 0 ? PONTA : CALC, 0).applyMatrix4(D['pe_' + k])), [ap, z] = info[k], mz = Math.min(...c.map(v => v.z)), i = c.findIndex(v => v.z === mz);
      if (ap) { if (mz - z < fundo[0]) fundo = [mz - z, f]; if (mz - z > alto[0]) alto = [mz - z, f]; if (ant[k] && !trocas.has(f)) { const [q, c0] = ant[k]; if (c[q].z - mz < .002) { const d = Math.hypot(c[q].x - c0[q].x, c[q].y - c0[q].y); if (d > desl[0]) desl = [d, f]; } } }
      if (!ap && mz - z < ar[0]) ar = [mz - z, f];
      ant[k] = ap ? [i, c] : null;
    }
    if (pa && !trocas.has(f)) { const s = cabeca.distanceTo(pa.cabeca); if (s > salto[0]) salto = [s, f];  }
    pa = { cabeca, D };
  }
  // saltos de membro: amostra 4x por quadro e procura descontinuidade, não velocidade
  let invalido = null, pm; for (let f = ini; f < fim; f += .25) { const o = ator.pose(f), m = {}; for (const k in o.D) { if (invalido === null && o.D[k].elements.some(v => !Number.isFinite(v))) invalido = [f, k]; m[k] = V(0, 0, (k.startsWith('pe_') ? 1 : 14) * P).applyMatrix4(o.D[k]).sub(o.cabeca); if (pm && !trocas.has(f)) { const d = m[k].distanceTo(pm[k]); if (d > membro[0]) membro = [d, f, k]; } } pm = m; }
  const ok = invalido === null && desl[0] <= tol && fundo[0] >= -tol && alto[0] <= tol && salto[0] < .45 && membro[0] < .24;
  return { ok, invalido, desl, fundo, alto, salto, membro, ar };
}
