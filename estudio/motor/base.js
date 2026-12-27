// Utilidades puras: tudo é função do tempo ou de uma semente fixa.
export const suave = u => { const x = Math.min(1, Math.max(0, u)); return x * x * (3 - 2 * x); };
export const lerp = (a, b, u) => a + (b - a) * u;
export const lim = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const rampa = (f, a, b) => suave((f - a) / (b - a));
export const lerpv = (a, b, u) => a.map((x, i) => lerp(x, b[i], u));
export function sorteio(s) { // mulberry32
  return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
export const hash = (x, y = 0, z = 0) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(z | 0, 2147483647 ^ 1274126177) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export function ruido2(x, y, s = 0) { // ruído de valor suave, -1..1
  const i = Math.floor(x), j = Math.floor(y), u = suave(x - i), v = suave(y - j);
  return lerp(lerp(hash(i, j, s), hash(i + 1, j, s), u), lerp(hash(i, j + 1, s), hash(i + 1, j + 1, s), u), v) * 2 - 1;
}
// elástico: passa do alvo e assenta
export const mola = u => u <= 0 ? 0 : u >= 1 ? 1 : 1 - Math.exp(-6 * u) * Math.cos(9 * u);
