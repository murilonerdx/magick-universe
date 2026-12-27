// Render final retomável: node estudio/renderizar.mjs <curta> <16x9|9x16> [--so plano1,plano2]
// Um arquivo por plano em renders/<nome>-<fmt>-partes/. Parou no meio? Rode de novo: continua de onde parou.
// Cada parte guarda a impressão digital do código: se a cena mudou, o plano é refeito. --so refaz só os planos citados e mantém os outros.
import { execFileSync, spawnSync } from 'node:child_process'; import { createHash } from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path';
const arg = process.argv.slice(2), i = arg.indexOf('--so'), so = i < 0 ? null : arg[i + 1].split(','), [curta, fmt = '16x9'] = arg, raiz = path.resolve(import.meta.dirname, '..'), rel = path.relative(raiz, path.resolve(curta)), nome = rel.replace(/[\\/]/g, '-').replace(/^serie-/, '') + '-' + fmt;
const env = { ...process.env, HYPERFRAMES_NO_TELEMETRY: '1', DO_NOT_TRACK: '1' }, node = (...a) => execFileSync('node', a, { cwd: raiz, stdio: 'inherit' }); node('estudio/montar.mjs', curta, fmt);
const proj = path.join(raiz, 'renders', nome), partes = proj + '-partes', saida = proj + '.mp4', { CORTES, FIM } = await import(path.join(raiz, rel, 'filme.js')); fs.mkdirSync(partes, { recursive: true });
const marca = createHash('sha1').update(fs.readFileSync(path.join(proj, 'app.js'))).update(fs.readFileSync(path.join(proj, 'index.html'))).digest('hex'), ks = Object.keys(CORTES), quadros = p => +(spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', p], { encoding: 'utf8' }).stdout || 0);
const lista = [], t0 = Date.now(); if (so) for (const k of so) if (!ks.includes(k)) throw Error('plano desconhecido: ' + k);
for (const [n, k] of ks.entries()) {
  const a = CORTES[k], b = n + 1 < ks.length ? CORTES[ks[n + 1]] : FIM, arq = path.join(partes, `${String(n).padStart(2, '0')}-${k}.mp4`), mk = arq + '.marca'; lista.push(arq); const pronto = fs.existsSync(arq) && fs.existsSync(mk) && quadros(arq) === b - a;
  if (so ? pronto && !so.includes(k) : pronto && fs.readFileSync(mk, 'utf8') === marca) { console.log(k, 'já pronto'); continue; }
  const tmp = arq + '.tmp.mp4'; for (let v = 1; ; v++) { const r = spawnSync(path.join(raiz, 'node_modules/.bin/hyperframes'), ['render', proj, '--output', tmp, '--fps', '24', '--quality', 'high', '--crf', '15', '--start', String(a / 24), '--end', String(b / 24), '--workers', '2'], { env, encoding: 'utf8', maxBuffer: 1 << 28 }), q = fs.existsSync(tmp) ? quadros(tmp) : 0; if (r.status === 0 && q === b - a) break; console.log(k, `tentativa ${v} falhou (${q}/${b - a} quadros)`, (r.stdout + r.stderr).slice(-800)); if (v === 2) process.exit(1); }
  fs.renameSync(tmp, arq); fs.writeFileSync(mk, marca); console.log(k, b - a, 'quadros |', ((Date.now() - t0) / 60000).toFixed(1), 'min');
}
const txt = path.join(partes, 'lista.txt'); fs.writeFileSync(txt, lista.map(x => `file '${x}'`).join('\n')); const mudo = path.join(partes, 'mudo.mp4');
execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', txt, '-map', '0:v', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-r', '24', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', mudo]);
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', mudo, '-i', path.join(raiz, 'renders/som-curta.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-t', String(FIM / 24), '-movflags', '+faststart', saida]); console.log('PRONTO', path.relative(raiz, saida), quadros(saida), 'quadros');
