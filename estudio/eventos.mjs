// Exporta os sons marcados pela animação: node estudio/eventos.mjs <curta> <saida.json>
import fs from 'node:fs'; import path from 'node:path'; const d = path.resolve(process.argv[2]), { elenco, sons, FIM, CORTES } = await import(path.join(d, 'filme.js')), { vale } = await import(path.join(d, 'vale.js'));
fs.writeFileSync(process.argv[3], JSON.stringify({ fps: 24, quadros: FIM, cortes: CORTES, sons: sons(elenco(vale().w)) }));
