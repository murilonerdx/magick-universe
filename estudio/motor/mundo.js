// Mundo de blocos: grade densa, só faces visíveis, oclusão por canto e luz de lanterna espalhada por inundação.
import { hash, sorteio, ruido2 } from './base.js';
import { camada, BRILHO, FACES_TEX, NOMES } from './texturas.js';
export const TIPOS = [null, 'grama', 'terra', 'pedra', 'tijolo', 'musgo', 'tabua', 'tronco', 'folha_rosa', 'folha_clara', 'folha_vinho', 'folha_verde', 'trilha', 'telha', 'reboco', 'janela', 'lanterna', 'cristal', 'obsidiana', 'areia', 'sino'];
const ID = Object.fromEntries(TIPOS.map((t, i) => [t, i])), FOLHA = new Set([8, 9, 10, 11]);
const LUZ = { janela: 11, lanterna: 14 };
// direção, u, v (u × v = direção) e canto de origem
const F = [[[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 0, 0]], [[-1, 0, 0], [0, -1, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [-1, 0, 0], [0, 0, 1], [1, 1, 0]], [[0, -1, 0], [1, 0, 0], [0, 0, 1], [0, 0, 0]], [[0, 0, 1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], [[0, 0, -1], [1, 0, 0], [0, -1, 0], [0, 1, 0]]];
export class Mundo {
  constructor(a, b) { this.a = a; this.d = b.map((x, i) => x - a[i]); const [X, Y, Z] = this.d; this.g = new Uint8Array(X * Y * Z); this.X = X; this.XY = X * Y; }
  i(x, y, z) { x -= this.a[0]; y -= this.a[1]; z -= this.a[2]; return x < 0 || y < 0 || z < 0 || x >= this.d[0] || y >= this.d[1] || z >= this.d[2] ? -1 : x + y * this.X + z * this.XY; }
  ler(x, y, z) { const i = this.i(x, y, z); return i < 0 ? 0 : this.g[i]; }
  por(x, y, z, t) { const i = this.i(x, y, z); if (i >= 0) this.g[i] = t ? ID[t] : 0; }
  porSe(x, y, z, t) { const i = this.i(x, y, z); if (i >= 0 && !this.g[i]) this.g[i] = ID[t]; }
  caixa(a, b, t, oca) { for (let x = a[0]; x <= b[0]; x++) for (let y = a[1]; y <= b[1]; y++) for (let z = a[2]; z <= b[2]; z++) if (!oca || x === a[0] || x === b[0] || y === a[1] || y === b[1]) this.por(x, y, z, t); }
  topo(x, y) { x = Math.floor(x); y = Math.floor(y); for (let z = this.a[2] + this.d[2] - 1; z >= this.a[2]; z--) { const t = this.ler(x, y, z); if (t && !FOLHA.has(t)) return z + 1; } return this.a[2]; }
  chao(x, y, max = 60) { x = Math.floor(x); y = Math.floor(y); for (let z = max; z >= this.a[2]; z--) { const t = this.ler(x, y, z); if (t && !FOLHA.has(t)) return z + 1; } return this.a[2]; }
  arvore(x, y, folha, alt, s, z0 = this.topo(x, y)) {
    const r = sorteio(s * 991 + x * 31 + y), bola = (cx, cy, cz, R, ach) => { for (let dz = -Math.ceil(R * ach); dz <= R * ach; dz++) for (let dx = -4; dx <= 4; dx++) for (let dy = -4; dy <= 4; dy++) if (Math.hypot(dx, dy, dz / ach) <= R - r() * .75) this.porSe(cx + dx, cy + dy, cz + dz, r() < .10 ? (folha === 'folha_rosa' ? 'folha_clara' : folha) : folha); };
    for (let z = z0; z < z0 + alt; z++) this.por(x, y, z, 'tronco');
    bola(x, y, z0 + alt, 3.2 + r() * .5, .72); if (alt > 5) { const a = r() * 6.28; bola(Math.round(x + 2.4 * Math.cos(a)), Math.round(y + 2.4 * Math.sin(a)), z0 + alt - 2, 2.3, .7); bola(x, y, z0 + alt + 2, 2.1, .8); }
  }
  casa(x, y, l, p, h, telha = 'telha') {
    const z = this.topo(x + (l >> 1), y + (p >> 1)); this.caixa([x, y, z - 4], [x + l, y + p, z - 1], 'tijolo'); this.caixa([x, y, z], [x + l, y + p, z + h + 6], null);
    this.caixa([x, y, z], [x + l, y + p, z + h - 1], 'reboco', true); for (const a of [x, x + l]) for (const b of [y, y + p]) this.caixa([a, b, z], [a, b, z + h - 1], 'tronco'); this.caixa([x, y, z + h - 1], [x + l, y + p, z + h - 1], 'tabua', true);
    for (const a of [y, y + p]) for (let xx = x + 2; xx < x + l - 1; xx += 2) this.por(xx, a, z + 1, 'janela');
    for (const a of [x, x + l]) for (let yy = y + 2; yy < y + p - 1; yy += 2) this.por(a, yy, z + 1, 'janela');
    for (let i = 0; i <= (p + 2) / 2; i++) { this.caixa([x - 1, y - 1 + i, z + h + i], [x + l + 1, y - 1 + i, z + h + i], telha); this.caixa([x - 1, y + p + 1 - i, z + h + i], [x + l + 1, y + p + 1 - i, z + h + i], telha); if (y + i <= y + p - i) for (const a of [x, x + l]) this.caixa([a, y + i, z + h + i], [a, y + p - i, z + h + i], 'tabua'); }
    this.caixa([x + l - 1, y + 1, z + h + 1], [x + l - 1, y + 1, z + h + 4], 'tijolo');
  }
  ilha(cx, cy, cz, r, s) {
    for (let x = -r; x <= r; x++) for (let y = -r; y <= r; y++) { const d = Math.hypot(x, y) + ruido2(x * .3, y * .3, s) * 2.2; if (d > r) continue; const f = Math.floor((r - d) * 1.25 + Math.abs(ruido2(x * .45, y * .45, s + 9)) * 7) + 1; for (let z = -f; z <= 0; z++) this.por(cx + x, cy + y, cz + z, z === 0 ? 'grama' : z > -3 ? 'terra' : 'pedra'); }
  }
  iluminar() { // inundação: 14 níveis, perde 1 por bloco, não atravessa sólido
    const L = this.L = new Uint8Array(this.g.length); let fila = [];
    this.g.forEach((t, i) => { const v = LUZ[TIPOS[t]]; if (v) { L[i] = v; fila.push(i); } });
    const viz = [1, -1, this.X, -this.X, this.XY, -this.XY];
    while (fila.length) { const nova = []; for (const i of fila) for (const v of viz) { const j = i + v; if (j < 0 || j >= L.length || (this.g[j] && !FOLHA.has(this.g[j])) || L[j] >= L[i] - 1) continue; L[j] = L[i] - 1; if (L[j] > 1) nova.push(j); } fila = nova; }
  }
  malhas(lado = 28) { // -> lista de pedaços {pos,nor,uv,dado(camada,oclusão,luz,brilho),idx}
    this.iluminar(); const ped = new Map(), [ax, ay, az] = this.a, [X, Y, Z] = this.d;
    for (let z = az; z < az + Z; z++) for (let y = ay; y < ay + Y; y++) for (let x = ax; x < ax + X; x++) {
      const t = this.ler(x, y, z); if (!t) continue; const nome = TIPOS[t], br = BRILHO[nome] || 0, k = Math.floor((x - ax) / lado) + 1000 * Math.floor((y - ay) / lado); let P;
      for (let f = 0; f < 6; f++) {
        const [d, u, v, o] = F[f], nx = x + d[0], ny = y + d[1], nz = z + d[2]; if (this.ler(nx, ny, nz) || nz < az || nx < ax || ny < ay || nx >= ax + X || ny >= ay + Y) continue;
        P ??= ped.get(k) || (ped.set(k, { pos: [], nor: [], uv: [], dado: [], idx: [] }), ped.get(k)); const c = camada(nome, f === 4 ? 0 : f === 5 ? 2 : 1), q = P.pos.length / 3, ao = [];
        for (const [s, w] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
          const a = s ? 1 : -1, b = w ? 1 : -1, cel = (i, j) => [nx + u[0] * i + v[0] * j, ny + u[1] * i + v[1] * j, nz + u[2] * i + v[2] * j], l1 = cel(a, 0), l2 = cel(0, b), l3 = cel(a, b), s1 = !!this.ler(...l1), s2 = !!this.ler(...l2), s3 = !!this.ler(...l3), oc = s1 && s2 ? 0 : 3 - s1 - s2 - s3;
          let luz = 0, n = 0; for (const [cc, sol] of [[[nx, ny, nz], false], [l1, s1], [l2, s2], [l3, s3 || (s1 && s2)]]) if (!sol) { const i = this.i(...cc); luz += i < 0 ? 0 : this.L[i]; n++; }
          ao.push(oc); P.pos.push(x + o[0] + u[0] * s + v[0] * w, y + o[1] + u[1] * s + v[1] * w, z + o[2] + u[2] * s + v[2] * w); P.nor.push(...d); P.uv.push(s, w); P.dado.push(c + (FOLHA.has(t) ? 100 : 0), [.42, .62, .82, 1][oc], luz / n / 14, br);
        }
        P.idx.push(...(ao[0] + ao[2] >= ao[1] + ao[3] ? [0, 1, 2, 0, 2, 3] : [1, 2, 3, 1, 3, 0]).map(i => i + q));
      }
    }
    return [...ped.values()];
  }
}
export function cuboDados(tipo, tam = 1) { const P = { pos: [], nor: [], uv: [], dado: [], idx: [] }, br = BRILHO[tipo] || 0; F.forEach(([d, u, v, o], f) => { const q = P.pos.length / 3; for (const [s, w] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { for (let k = 0; k < 3; k++) P.pos.push((o[k] + u[k] * s + v[k] * w - .5) * tam); P.nor.push(...d); P.uv.push(s, w); P.dado.push(camada(tipo, f === 4 ? 0 : f === 5 ? 2 : 1), 1, 0, br); } P.idx.push(...[0, 1, 2, 0, 2, 3].map(i => i + q)); }); return P; }
