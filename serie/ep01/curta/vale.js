// O Vale do Murmúrio: vila no fundo, trilha na borda da encosta, a Roda no fim dela, ilha no céu.
import { Mundo } from '../../../estudio/motor/mundo.js';
import { sorteio, ruido2, hash, lim, suave, lerp } from '../../../estudio/motor/base.js';
export const H = 14, SINO = [-60, -33, 26.6], ILHA = [-78, 14, 46];
export const TRILHA = [[-12, -80], [-12, -28], [-9.5, -20], [-4, -11], [0, -3.4]];
const rio = y => -80 + 9 * Math.sin(y * .045) + 4 * Math.sin(y * .11);
const distSeg = (x, y, pts) => { let m = 1e9; for (let i = 1; i < pts.length; i++) { const [ax, ay] = pts[i - 1], [bx, by] = pts[i], u = lim(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)); m = Math.min(m, Math.hypot(x - ax - (bx - ax) * u, y - ay - (by - ay) * u)); } return m; };
function altura(x, y) {
  const n = ruido2(x * .05, y * .05, 2), n2 = ruido2(x * .13, y * .13, 5), borda = -21 + 3 * ruido2(3, y * .09, 7) + 2 * n2 + 6 * Math.exp(-(((y + 42) / 13) ** 2));
  if (x > borda) { const d = Math.hypot(x * .9, y); let h = H; if (x > 12) h += Math.max(0, (x - 12) * .42 * (.8 + n)); if (y > 16) h += Math.max(0, (y - 16) * .32 * (.9 + n)) * suave((x + 26) / 14); return d < 13 ? H : Math.round(h); }
  let h = 3 + 1.6 * n + n2 * .8; const enc = suave((x - borda + 17) / 17); h = lerp(h, H - 1.5, enc ** 1.5 + .09 * n2);
  const v = Math.hypot((x + 60) / 21, (y + 34) / 19); if (v < 1.25) h = lerp(3, h, suave((v - .95) / .3)); const r = Math.abs(x - rio(y)); if (r < 7) h = Math.min(h, r < 3.4 ? 0 : 1 + (r - 3.4) * .7);
  if (x < -100) h += (-100 - x) * .42 * (1 + n * .8); return Math.round(lim(h, 0, 44));
}
export function vale() {
  const w = new Mundo([-128, -100, -4], [44, 76, 76]), r = sorteio(8);
  for (let x = -128; x < 44; x++) for (let y = -100; y < 76; y++) { const h = altura(x + .5, y + .5), rr = Math.abs(x + .5 - rio(y + .5)); for (let z = Math.max(-4, h - 9); z < h; z++) w.por(x, y, z, z === h - 1 ? (rr < 6 ? 'areia' : 'grama') : z > h - 4 ? 'terra' : 'pedra'); }
  // trilha e Roda
  for (let x = -20; x < 8; x++) for (let y = -90; y < 2; y++) { const d = distSeg(x + .5, y + .5, TRILHA); if (d < 1.25 + .4 * hash(x, y) && w.topo(x, y) === H) w.por(x, y, H - 1, 'trilha'); }
  for (let x = -8; x < 8; x++) for (let y = -8; y < 8; y++) { const d = Math.hypot(x + .5, y + .5); if (d < 5.2 || (d < 6.2 && hash(x, y, 4) < .5)) w.por(x, y, H - 1, hash(x, y, 3) < .62 ? 'tijolo' : 'musgo'); }
  const pedras = []; for (let i = 0; i < 8; i++) { const a = Math.PI * 2 * (i + .5) / 8, x = Math.round(6.4 * Math.cos(a) - .5), y = Math.round(6.4 * Math.sin(a) - .5), h = [3, 4, 5, 5, 4, 3, 2, 3][i]; for (let z = 0; z < h; z++) w.por(x, y, H + z, hash(x, y, z) < .4 ? 'musgo' : 'pedra'); if (h > 3) w.por(x, y, H + h, 'tijolo'); pedras.push({ x: x + .5, y: y + .5, h, a: Math.atan2(y + .5, x + .5) }); }
  // lanternas da trilha
  for (const [x, y] of [[-15, -70], [-9, -63], [-15, -36], [-15, -28]]) { w.por(x, y, H, 'tronco'); w.por(x, y, H + 1, 'tronco'); w.por(x, y, H + 2, 'lanterna'); }
  // vila: casas em volta da praça e a torre do sino
  for (const [x, y, l, p, h] of [[-74, -48, 7, 5, 4], [-64, -50, 6, 5, 3], [-54, -49, 7, 5, 4], [-46, -41, 5, 6, 3], [-45, -30, 6, 5, 4], [-50, -21, 7, 5, 3], [-61, -19, 6, 5, 4], [-72, -22, 6, 6, 3], [-75, -37, 6, 5, 3], [-41, -52, 5, 5, 3], [-52, -60, 6, 5, 3], [-66, -61, 6, 5, 4]]) w.casa(x, y, l, p, h);
  for (let x = -68; x < -51; x++) for (let y = -42; y < -25; y++) if (Math.hypot(x + 60, y + 33.5) < 7 + hash(x, y)) w.por(x, y, w.topo(x, y) - 1, hash(x, y, 2) < .5 ? 'trilha' : 'tijolo');
  const [sx, sy] = [-62, -35], b = w.topo(sx, sy); w.caixa([sx, sy, b], [sx + 3, sy + 3, b + 18], 'tijolo', true); for (const z of [6, 12]) for (const [i, j] of [[0, 1], [3, 1], [1, 0], [1, 3]]) w.por(sx + i, sy + j, b + z, 'janela');
  w.caixa([sx - 1, sy - 1, b + 19], [sx + 4, sy + 4, b + 19], 'tabua'); for (const i of [-1, 4]) for (const j of [-1, 4]) w.caixa([sx + i, sy + j, b + 20], [sx + i, sy + j, b + 25], 'tronco'); for (let k = 0; k < 4; k++) w.caixa([sx - 2 + k, sy - 2 + k, b + 26 + k], [sx + 5 - k, sy + 5 - k, b + 26 + k], 'telha');
  for (const [x, y] of [[-66, -29], [-54, -29], [-66, -40], [-54, -40], [-60, -44]]) { const z = w.topo(x, y); w.por(x, y, z, 'tronco'); w.por(x, y, z + 1, 'tronco'); w.por(x, y, z + 2, 'lanterna'); }
  // árvores
  const cor = () => { const k = r(); return k < .62 ? 'folha_rosa' : k < .78 ? 'folha_clara' : k < .92 ? 'folha_vinho' : 'folha_verde'; }, postas = [];
  const planta = (x, y, a, c, min = 5) => { if (postas.some(p => Math.hypot(p[0] - x, p[1] - y) < min)) return; const z = w.topo(x, y); if (TIPO_GRAMA(w, x, y, z)) { postas.push([x, y]); w.arvore(x, y, c, a, postas.length, z); } };
  // corredor de árvores antes da Roda
  for (const [x, y, a] of [[-15, -21, 6], [-7, -24, 7], [-13, -14, 7], [-9, -8, 6], [-11, 3, 7], [11, -4, 7], [-6, 11, 8], [6, 12, 7], [10, 5, 6], [0, 14, 7], [-17, -4, 6]]) planta(x, y, a, cor(), 0);
  for (let i = 0; i < 900; i++) { const x = Math.floor(-124 + r() * 164), y = Math.floor(-96 + r() * 168), cena = distSeg(x, y, TRILHA); if (cena < 5.5 || Math.hypot(x, y) < 12 || (x > -34 && x < -11 && y > -72 && y < -22) || Math.hypot((x + 60) / 25, (y + 34) / 24) < 1 || w.topo(x, y) < 3 || w.topo(x, y) > 34) continue; planta(x, y, 4 + Math.floor(r() * 4), cor(), x > -21 ? 5 : 7); }
  w.ilha(...ILHA, 15, 3); for (const [dx, dy, a, c] of [[-6, 4, 6, 'folha_rosa'], [5, 6, 5, 'folha_clara'], [7, -5, 6, 'folha_rosa'], [-8, -5, 5, 'folha_vinho']]) w.arvore(ILHA[0] + dx, ILHA[1] + dy, c, a, 7); w.casa(ILHA[0] - 2, ILHA[1] - 5, 5, 5, 3); // a casa de Odra: apagada
  for (let x = -6; x < 8; x++) for (let y = -8; y < 4; y++) for (let z = 1; z < 12; z++) if (TIPO(w, ILHA[0] + x, ILHA[1] + y, ILHA[2] + z) === 'janela') w.por(ILHA[0] + x, ILHA[1] + y, ILHA[2] + z, 'obsidiana');
  w.ilha(-104, 44, 56, 7, 8); w.ilha(-42, 58, 52, 6, 6); w.arvore(-104, 44, 'folha_rosa', 4, 1); w.arvore(-42, 58, 'folha_clara', 4, 2);
  return { w, pedras };
}
import { TIPOS } from '../../../estudio/motor/mundo.js';
const TIPO = (w, x, y, z) => TIPOS[w.ler(x, y, z)], TIPO_GRAMA = (w, x, y, z) => TIPO(w, x, y, z - 1) === 'grama';
