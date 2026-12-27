// Texturas 16x16 ORIGINAIS, geradas por código (porte de lib/blocos.py). Sem canvas: funciona em Node e no navegador.
import { sorteio, hash } from './base.js';
const N = 16, novo = () => Array.from({ length: N * N }, () => [0, 0, 0]);
function ruido(c, v, s) { const r = sorteio(s * 7919 + 1), k = [-1, -.45, -.45, 0, 0, 0, .45, .45, 1]; return novo().map(() => { const m = 1 + v * k[Math.floor(r() * 9)]; return c.map(x => Math.min(1, Math.max(0, x * m))); }); }
const pinta = (a, f) => { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const c = f(x, y, a[y * N + x]); if (c) a[y * N + x] = c; } return a; };
const esc = (c, k) => c.map(x => Math.min(1, x * k));
function tijolo(c, j, s) { return pinta(ruido(c, .13, s), (x, y, p) => y % 8 === 0 || (x + ((y >> 3) % 2 ? 8 : 0)) % 16 === 0 ? j : (y % 8 === 1 ? esc(p, 1.18) : null)); }
export function texturas() {
  const t = {}, g = [.33, .56, .30], te = [.47, .33, .24];
  t.grama_topo = ruido(g, .15, 1); t.terra = ruido(te, .20, 2);
  t.grama_lado = pinta(ruido(te, .20, 2), (x, y) => y < 3 + Math.floor(hash(x, 5) * 4) ? esc(g, .85 + .3 * hash(x, y, 3)) : null);
  t.pedra = pinta(ruido([.45, .46, .52], .11, 4), (x, y, p) => hash(x >> 2, y >> 1, 9) > .82 ? esc(p, .82) : null);
  t.tijolo = tijolo([.52, .51, .58], [.29, .29, .37], 5);
  t.musgo = pinta(tijolo([.50, .50, .57], [.29, .29, .37], 5), (x, y) => hash(x >> 1, y >> 1, 6) < .34 ? esc([.30, .50, .28], .8 + .4 * hash(x, y, 7)) : null);
  t.tabua = pinta(ruido([.60, .42, .27], .06, 7), (x, y, p) => y % 4 === 0 ? esc(p, .64) : (x + (y >> 2) * 5) % 16 === 0 ? esc(p, .7) : null);
  t.tronco = pinta(ruido([.37, .26, .23], .09, 8), (x, y, p) => (x + Math.floor(hash(x, y >> 2) * 1.4)) % 3 === 0 ? esc(p, .68) : null);
  t.tronco_topo = pinta(ruido([.66, .50, .34], .06, 9), (x, y, p) => { const d = Math.max(Math.abs(x - 7.5), Math.abs(y - 7.5)); return d > 7 ? [.33, .23, .20] : Math.floor(d) % 2 ? esc(p, .78) : null; });
  const folha = (c, s) => pinta(ruido(c, .10, s), (x, y, p) => { const h = hash(x >> 1, y, s); return h < .15 ? esc(p, .74) : h > .9 ? esc(p, 1.14) : null; });
  t.folha_rosa = folha([.90, .50, .66], 10); t.folha_clara = folha([.97, .70, .76], 11); t.folha_vinho = folha([.66, .27, .47], 12); t.folha_verde = folha([.25, .46, .36], 13);
  t.trilha = pinta(ruido([.60, .50, .38], .10, 14), (x, y, p) => hash(x >> 1, y >> 1, 15) > .86 ? [.52, .50, .50] : null);
  t.telha = pinta(ruido([.38, .27, .54], .10, 16), (x, y, p) => y % 4 === 0 ? esc(p, .58) : (x + (y >> 2) * 4) % 8 === 0 ? esc(p, .75) : null);
  t.reboco = ruido([.84, .76, .66], .045, 17);
  t.janela = pinta(ruido([1, .70, .30], .06, 18), (x, y) => [0, 7, 8, 15].includes(y) || [0, 7, 8, 15].includes(x) ? [.30, .19, .13] : null);
  t.lanterna = pinta(ruido([1, .74, .34], .10, 19), (x, y) => y === 0 || y === 15 || x === 0 || x === 15 ? [.18, .14, .15] : null);
  t.cristal = pinta(ruido([.36, .86, 1], .16, 20), (x, y, p) => x === 0 || y === 15 ? [.80, .98, 1] : esc([.34, .80, 1], .68 + .5 * hash((x + (y >> 2)) >> 2, y >> 2, 3)));
  t.obsidiana = pinta(ruido([.20, .15, .32], .26, 21), (x, y) => hash(x, y, 22) > .95 ? [.62, .30, .95] : null);
  t.areia = ruido([.76, .67, .52], .07, 23); t.sino = pinta(ruido([.95, .72, .28], .08, 24), (x, y, p) => y % 5 === 0 ? esc(p, .8) : null);
  return t;
}
export const NOMES = Object.keys(texturas());
export const FACES_TEX = { grama: ['grama_topo', 'grama_lado', 'terra'], tronco: ['tronco_topo', 'tronco', 'tronco_topo'], janela: ['tabua', 'janela', 'tabua'] };
export const BRILHO = { janela: 1.5, lanterna: 2.6, cristal: 1.1 };
export const camada = (tipo, face) => NOMES.indexOf((FACES_TEX[tipo] || [tipo, tipo, tipo])[face]);
export function dadosArray() { const t = texturas(), d = new Uint8Array(N * N * 4 * NOMES.length); NOMES.forEach((n, l) => { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const c = t[n][(N - 1 - y) * N + x], i = (l * N * N + y * N + x) * 4; d[i] = c[0] * 255; d[i + 1] = c[1] * 255; d[i + 2] = c[2] * 255; d[i + 3] = 255; } }); return d; }
