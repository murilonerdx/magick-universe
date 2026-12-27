// Direção do curta "O Cristal que Canta" (cenas 1 e 2 do ep01). Tudo em quadros a 24 por segundo.
import { Ator } from '../../../estudio/motor/ator.js';
import { suave, lerp, lerpv, lim, rampa, mola, hash } from '../../../estudio/motor/base.js';
import { H, SINO, ILHA } from './vale.js';
import bocas from './bocas.js';
export const QPS = 24, FIM = 1440;
export const CORTES = { vale: 0, ilha: 132, botas: 216, chamado: 276, sino: 428, notas: 480, corrida: 624, roda: 696, chega: 780, cantando: 852, mao: 960, runas: 1044, blocos: 1116, portal: 1188, olhos: 1248, titulo: 1344 };
const C = CORTES, z = h => H + h;

export function elenco(w) {
  const luma = new Ator('Luma', (x, y) => w.chao(x, y, 30), 7); let f;
  luma.em(0, -12, -57, 0); f = luma.andar(196, [[-12, -49.6]]); // termina ~q322
  f = luma.girar(328, 82, 22); f = luma.girar(442, 0, 20); luma.andar(463, [[-12, -46]]);
  luma.em(480, -12, -45.2, 0); luma.andar(481, [[-12, -41.8]], 'andar', 1.25);
  luma.em(624, -12, -31.5, 0); luma.andar(625, [[-12, -27], [-9.5, -20], [-5.6, -13.4]], 'correr', 4.9);
  luma.em(696, -2.2, -8.6, -22); luma.em(776, -1.15, -6.4, -20); luma.andar(777, [[-.1, -3.9], [0, -3.1]], 'andar', 1.45);
  luma.em(852, 0, -2.9, 0); luma.em(1344, 60, 60, 0);
  // olhares chegam antes do corpo
  luma.olhar(302, 380, [SINO[0], SINO[1], 24]).olhar(386, 426, [-13, -40, z(1.8)]).olhar(429, 444, [SINO[0], SINO[1], 24]).olhar(480, 622, [-3, -20, z(3)]);
  luma.olhar(792, 852, cristal).olhar(852, 1050, cristal).olhar(1050, 1116, [0, 0, z(.2)]);
  luma.olhar(1116, 1146, [-2.2, -1.2, z(2.6)]).olhar(1150, 1184, [2.4, -.6, z(3.2)]).olhar(1192, 1344, [0, 5.4, z(2)]);
  luma.gesto(488, 600, 'escutar').gesto(972, 1062, 'erguer_mao').gesto(1200, 1240, 'susto').gesto(1238, 1350, 'aflita');
  luma.falar(336, bocas.tia).falar(510, bocas.falta).falar(896, bocas.cantando);
  luma.expressao(296, 336, { sobrancelha: .8 }).expressao(336, 428, { sobrancelha: .35, sorriso: .5 }).expressao(484, 510, { sorriso: .8, sobrancelha: .3 }).expressao(510, 602, { sobrancelha: -.35 }).expressao(602, 624, { sobrancelha: 1, sorriso: .9, arregalar: .8 });
  luma.expressao(780, 852, { sobrancelha: .7, arregalar: .6 }).expressao(852, 960, { sobrancelha: .85, arregalar: .5 }).expressao(960, 1050, { sorriso: .9, sobrancelha: .6 }).expressao(1116, 1190, { sobrancelha: 1, arregalar: 1, boca: .25 }).expressao(1190, 1344, { sobrancelha: 1, arregalar: 1, boca: .4 });
  luma.pisca = luma.pisca.filter(p => (p < 780 && Math.abs(p - 345) > 9) || p > 1300).concat([818, 830, 905, 952, 1010, 1080]);
  return { luma };
}
// três notas ascendentes: instantes em que o cristal canta
export const CANTOS = [150, 486, 602, 706, 756, 862, 975];
export const brilhoCanto = f => { let b = 0; for (const c of CANTOS) for (let i = 0; i < 3; i++) { const d = f - c - i * 9; if (d >= 0) b += Math.exp(-d / 8); } return Math.min(1.3, b); };
export const BADALOS = [24, 42, 60, 78, 284, 300, 316, 332, 440];
export const RUNAS = i => 1050 + i * 7 + (i === 7 ? 7 : 0); // a última hesita
export const PORTAL = 1204, OLHOS = 1290, TITULO = 1344;
export function cristal(f) { // foge para trás de Luma quando o portal abre
  const u = suave((f - PORTAL) / 26), b = .11 * Math.sin(f * .09), incl = rampa(f, 985, 1012) * (1 - rampa(f, 1050, 1066));
  return [lerp(0, -1.25, u), lerp(-.35 * incl, -2.5, u), z(lerp(2.0, 1.75, u)) + b + .5 * Math.sin(Math.PI * u)];
}
export const inclina = f => .5 * rampa(f, 985, 1012) * (1 - rampa(f, 1050, 1066));

// ---------- câmera: cada plano tem uma intenção. v: = enquadramento próprio para 9:16 ----------
const mao = (f, a) => [a * (Math.sin(f * .071) + .5 * Math.sin(f * .173 + 1)), a * (Math.cos(f * .063 + 2) + .5 * Math.sin(f * .149)), a * (Math.sin(f * .083 + 4) + .4 * Math.cos(f * .191))];
const LUZ = { tarde: { sol: [-.90, .30, .20], noite: 0 }, crepusculo: { sol: [-.86, .42, .15], noite: .55 }, noite: { sol: [-.55, -.60, .75], noite: 1 } };
export function plano(f, vert, E) {
  const nomes = Object.keys(C); let n = nomes[0]; for (const k of nomes) if (f >= C[k]) n = k;
  const i = nomes.indexOf(n), a = C[n], b = i + 1 < nomes.length ? C[nomes[i + 1]] : FIM, u = (f - a) / (b - a), s = lerp(u, suave(u), .7), L = E.luma, v = !!vert;
  const c = { nome: n, u, a, b, pos: [0, 0, 0], alvo: [0, 0, 0], fov: 35, foco: null, abre: 0, up: [0, 0, 1], sombra: 26, ...LUZ.tarde }, p = L.estado(f).p, m = lerpv; let k = 0;
  switch (n) {
    case 'vale': c.pos = m([4, -86, 40], [-9, -74, 34], s); c.alvo = v ? m([-64, -22, 22], [-66, -16, 24], s) : m([-66, -20, 21], [-70, -14, 23], s); c.fov = v ? 58 : 40; c.sombra = 95; c.raios = .5; break;
    case 'ilha': c.pos = m([-47, -27, 25], [-46, -25, 26.5], s); c.alvo = m([-77, 13, 37], [-77, 13, 21], suave((f - 158) / 46)); c.fov = v ? 54 : 38; c.sombra = 60; c.raios = .35; break;
    case 'botas': c.pos = [p.x + 2.7, p.y + .75, z(.42)]; c.alvo = [p.x, p.y + (v ? .1 : .38), z(v ? .62 : .42)]; c.fov = v ? 42 : 24; c.foco = 2.7; c.abre = .8; k = .006; c.sombra = 14; break;
    case 'chamado': { const g = rampa(f, 326, 352); c.pos = [p.x - lerp(1.35, 1.95, g), p.y + lerp(3.1, 1.75, g), z(lerp(1.45, 1.5, g))]; c.alvo = [p.x - lerp(v ? 0 : -.35, 0, g), p.y + lerp(0, v ? 0 : .42, g), z(v ? 1.25 : 1.32)]; c.fov = v ? 46 : 32; c.foco = Math.hypot(c.pos[0] - p.x, c.pos[1] - p.y); c.abre = .9; k = .012; c.sombra = 18; break; }
    case 'sino': c.pos = v ? m([-7.6, -50.2, z(2.3)], [-8.1, -50.2, z(2.25)], s) : m([-7.7, -48.7, z(2.2)], [-8.2, -48.7, z(2.15)], s); c.alvo = v ? [-60, -36.5, 20] : [-60, -41.5, 17.5]; c.fov = v ? 52 : 36; c.foco = 45; c.abre = .45; c.sombra = 60; k = .008; c.raios = .4; break;
    case 'notas': { const d = lerp(1.95, 1.55, s); c.pos = [p.x + d, p.y + .72, z(1.62)]; c.alvo = [p.x, p.y + (v ? .14 : .30), z(v ? 1.33 : 1.60)]; c.fov = v ? 62 : 30; c.foco = Math.hypot(d, .72); c.abre = 1; k = .008; c.sombra = 14; break; }
    case 'corrida': c.pos = m([-12.6, -36.4, z(1.15)], [-11.4, -30, z(1.9)], s); c.alvo = m([-11.4, -26, z(1.6)], [-4.5, -10, z(2.4)], s); c.fov = v ? 58 : 36; c.sombra = 44; k = .03; Object.assign(c, LUZ.crepusculo); c.raios = .3; break;
    case 'roda': c.pos = m([7, -11.5, z(9)], [.9, -8.9, z(2.5)], s); c.alvo = m([0, 0, z(.6)], [-.4, 0, z(2.0)], s); c.fov = v ? 58 : 38; c.sombra = 34; Object.assign(c, LUZ.noite); break;
    case 'chega': c.pos = m([1.35, .25, z(1.35)], [1.05, -.25, z(1.45)], s); c.alvo = m([-.35, -4.2, z(1.25)], [v ? 0 : -.18, -3.2, z(1.36)], s); c.fov = v ? 50 : 36; c.foco = Math.hypot(c.pos[0] - p.x, c.pos[1] - p.y); c.abre = .8; k = .008; c.sombra = 20; Object.assign(c, LUZ.noite); break;
    case 'cantando': c.pos = m([.62, -1.05, z(1.56)], [.42, -1.32, z(1.58)], s); c.alvo = [v ? 0 : -.16, -2.9, z(v ? 1.33 : 1.57)]; c.fov = v ? 56 : 31; c.foco = 1.75; c.abre = 1; k = .006; c.sombra = 14; Object.assign(c, LUZ.noite); break;
    case 'mao': c.pos = v ? m([1.75, -5.5, z(2.45)], [1.55, -5.1, z(2.4)], s) : m([4.1, -2.0, z(1.65)], [3.5, -1.95, z(1.72)], s); c.alvo = v ? [.05, -1.7, z(1.5)] : [0, -1.55, z(1.55)]; c.fov = v ? 56 : 36; c.foco = 3.8; c.abre = .6; k = .008; c.sombra = 20; Object.assign(c, LUZ.noite); break;
    case 'runas': c.pos = m([0, -.4, z(19)], [0, -.4, z(16.5)], s); c.alvo = [0, -.38, z(0)]; c.up = [Math.sin(.25 * s), Math.cos(.25 * s), 0]; c.fov = v ? 72 : 47; c.sombra = 34; Object.assign(c, LUZ.noite); break;
    case 'blocos': c.pos = m([1.75, -.95, z(.55)], [1.45, -1.1, z(.7)], s); c.alvo = m([v ? -.1 : -.5, -3.0, z(1.35)], [v ? -.1 : -.55, -3.0, z(1.95)], s); c.fov = v ? 72 : 52; c.sombra = 26; k = .02; Object.assign(c, LUZ.noite); break;
    case 'portal': c.pos = m([0, -9.6, z(1.7)], [0, -8.7, z(1.75)], s); c.alvo = [0, 5.4, z(2.5)]; c.fov = v ? 52 : 35; c.sombra = 34; k = .012 + .16 * Math.exp(-Math.max(0, f - PORTAL) / 7) * (f >= PORTAL); Object.assign(c, LUZ.noite); break;
    case 'olhos': c.pos = m([.95, -4.5, z(1.75)], [.62, -.2, z(1.95)], s); c.alvo = m([-.25, 5.4, z(2.05)], [0, 5.4, z(2.5)], s); c.fov = v ? 50 : 33; c.foco = lerp(6, 5.6, s) + 3; c.abre = .35; k = .01; c.sombra = 30; Object.assign(c, LUZ.noite); break;
    case 'titulo': c.pos = [60, lerp(28, 28.8, s), 111]; c.alvo = [60, 60, v ? 112.5 : 111.2]; c.fov = v ? 52 : 34; c.sombra = 34; Object.assign(c, LUZ.noite); break;
  }
  const t = mao(f, k); c.pos = c.pos.map((x, j) => x + t[j]); c.alvo = c.alvo.map((x, j) => x + t[(j + 1) % 3] * .35); return c;
}
export const LEGENDAS = [[338, 380, 'Já vou, tia!'], [383, 434, 'Só vou ver quem tá cantando.'], [514, 556, 'Ué... parou no meio?'], [564, 606, 'Falta uma nota.'], [896, 957, 'Era você que tava cantando?']];
// fala: quadro, arquivo; som: quadro, nome, volume, lado (-1 esquerda .. 1 direita)
export function sons(E) {
  const s = [], so = (q, som, vol = 1, pan = 0, x = {}) => s.push({ q, som, vol, pan, ...x });
  s.push({ q: 336, voz: 'serie/ep01/curta/assets/ja-vou-tia.mp3' }, { q: 510, voz: 'serie/ep01/curta/assets/falta-uma.mp3' }, { q: 896, voz: 'serie/ep01/curta/assets/era-voce.mp3' });
  for (const b of BADALOS) so(b, 'badalo', b < 200 ? .5 : b > 400 ? .8 : .55, b < 200 ? -.2 : b > 400 ? 0 : .35);
  CANTOS.forEach((c, i) => so(c, 'canto', [.35, .4, .7, .85, .9, .9, .8][i], [.2, .3, .4, 0, 0, -.3, .35][i], { longe: i < 3 }));
  so(C.ilha + 28, 'solta', .8); so(C.ilha + 34, 'queda', .5);
  for (const p of E.luma.passos(196, 852)) { const q = p.q; if ((q > 216 && q < 428) || (q > 440 && q < 624) || (q > 624 && q < 696) || q > 780) so(q, q > 780 ? 'passo_pedra' : 'passo_terra', q < 276 ? 1 : p.v > 3 ? .85 : .5, p.pe === 'D' ? .12 : -.12); }
  so(985, 'fio', .7, .1, { dur: 3 }); for (let i = 0; i < 8; i++) so(RUNAS(i), 'runa', .75, Math.cos(i) * .6, { i }); so(RUNAS(7) + 6, 'pulso', .8);
  so(1118, 'tremor', .8, 0, { dur: 3.4 }); for (let i = 0; i < 9; i++) so(1120 + i * 6, 'estalo', .5 + .3 * hash(i, 1), hash(i, 2) * 1.6 - .8);
  so(PORTAL - 14, 'carga', .7); so(PORTAL, 'estrondo', 1); so(PORTAL + 4, 'portal', .55, 0, { dur: 6 }); so(1262, 'respira', .8); so(OLHOS, 'olhos', .9);
  so(TITULO, 'titulo', 1); so(TITULO + 30, 'canto', 1); so(TITULO + 40, 'cintila', .5);
  return s.sort((a, b) => a.q - b.q);
}
