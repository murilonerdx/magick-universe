import { criar } from './cena.js';
import { LEGENDAS, CORTES } from './filme.js';
const h = window.__hf = window.__hf || {}; h.buildReady = h.buildReady || {}; let ok, ruim; h.buildReady.vale = new Promise((a, b) => { ok = a; ruim = b; });
try {
  const c = document.getElementById('cena'), q = new URLSearchParams(location.search), e = +(q.get('escala') || 1), L = Math.round(+c.dataset.l * e), A = Math.round(+c.dataset.a * e); c.width = L; c.height = A;
  const f = criar(c, L, A, { amostras: +(q.get('msaa') || 4) }); window.filme = f; window.__desenhar = f.desenhar; let ult; window.__pedidos = 0; window.addEventListener('hf-seek', e => { window.__pedidos++; const t = e.detail.time; if (t === ult) return; ult = t; f.desenhar(t); }); f.desenhar(0); ult = 0; ok();
} catch (x) { console.error(x); ruim(x); }
