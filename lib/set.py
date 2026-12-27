"""Set de filmagem: tema, cortes de câmera, foley automático e trava de qualidade."""
import json, math, pathlib, random, subprocess, sys
import bpy, numpy as np
from mathutils import Vector
import ator as _ator, blocos, magia as m
RAIZ = pathlib.Path(__file__).resolve().parent.parent

class Set:
    def __init__(s, quadros, tema="magia"):
        a = m.argumentos(); s.args = a; s.vertical = "--vertical" in a; s.Q = quadros
        s.saida = pathlib.Path(a[0]).resolve() if a and not a[0].startswith("--") else RAIZ / "renders/tmp"
        s.cena = m.nova_cena(quadros, largura=1080 if s.vertical else 1920, altura=1920 if s.vertical else 1080)
        s.t = t = json.loads((RAIZ / "estudio/temas.json").read_text())[tema]
        c, i, f, mx = t["nevoa"]; blocos.NEVOA.update(cor=c, inicio=i, fim=f, max=mx)
        blocos.ceu(t["ceu"], t["forca"], t["estrelas"])
        p, e, c = t["sol"]; m.luz("LGT_sol", "SUN", p, e, c, (0, 0, 0), 1.5)
        e, c = t["preenche"]; pr = m.luz("LGT_preenche", "SUN", (p[0] * -1, p[1] * -1, 12), e, c, (0, 0, 0), 40)
        s.atores, s.cams, s.sons = [], [], []
    def ator(s, *a, **k): x = _ator.Ator(*a, **k); s.atores.append(x); return x
    def som(s, quadro, nome, vol=1.): s.sons.append(dict(q=quadro, som=nome, vol=vol))
    def fala(s, quem, quadro, arquivo, texto=None, vol=1.):
        """Voz gravada: a boca segue o volume real do áudio. quem=None para narração. Devolve o quadro final."""
        arq = pathlib.Path(sys.argv[sys.argv.index("-P") + 1]).resolve().parent / arquivo
        pcm = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", "24000", "-f", "s16le", "-"], check=True, capture_output=True).stdout, np.int16) / 32768
        n = len(pcm) // 1000; e = np.sqrt((pcm[:n * 1000].reshape(n, 1000) ** 2).mean(1)); e = np.clip(e / (np.percentile(e, 95) + 1e-6), 0, 1) ** .7
        if quem: quem.falar(quadro, quadro + n, list(e))
        s.sons.append(dict(q=quadro, voz=str(arq.relative_to(RAIZ)), vol=vol, texto=texto, fim=quadro + n)); return quadro + n
    def plano(s, ini, pos, alvo, lente=35, fstop=None, mao=.0, vlente=None):
        """Corte de câmera em `ini`. pos/alvo: {quadro: (x,y,z)}; mao = tremor de câmera na mão (blocos)."""
        d = bpy.data.cameras.new(f"CAM_{ini:04d}"); c, t = bpy.data.objects.new(d.name, d), bpy.data.objects.new(f"ALVO_{ini:04d}", None)
        for o in (c, t): s.cena.collection.objects.link(o)
        d.sensor_fit = "VERTICAL" if s.vertical else "HORIZONTAL"; d.lens = (vlente or lente * .8) if s.vertical else lente; d.clip_end = 500
        k = c.constraints.new("TRACK_TO"); k.target, k.track_axis, k.up_axis = t, "TRACK_NEGATIVE_Z", "UP_Y"
        for o, kk in ((c, pos), (t, alvo)): m.animar(o, "location", kk) if len(kk) > 1 else setattr(o, "location", next(iter(kk.values())))
        if mao:
            for f in range(ini, ini + 200, 6):
                r = random.Random(ini * 7 + f); t.delta_location = [r.uniform(-mao, mao) for _ in range(3)]; t.keyframe_insert("delta_location", frame=f)
        if fstop: d.dof.use_dof, d.dof.aperture_fstop, d.dof.focus_object = True, fstop, t
        s.cena.timeline_markers.new(d.name, frame=ini).camera = c; s.cams.append((ini, c)); s.cena.camera = s.cena.camera or c
        return c
    def _visao(s):
        """Trava: nada pode tapar a lente (objeto a menos de 1,2 bloco e bem antes do alvo)."""
        ruins = []
        for (i, c), fim in zip(s.cams, [k for k, _ in s.cams[1:]] + [s.Q + 1]):
            for f in {i, (i + fim) // 2, fim - 1}:
                s.cena.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); o = c.evaluated_get(dg).matrix_world.translation; al = c.constraints[0].target.evaluated_get(dg).matrix_world.translation
                ok, p, _, _, ob, _ = s.cena.ray_cast(dg, o, (al - o).normalized(), distance=(al - o).length)
                if ok and (p - o).length < 1.2: ruins.append((f, ob.name))
        print("CÂMERA:", "REPROVADA " + str(ruins) if ruins else "APROVADA", flush=True)
        if ruins: raise SystemExit(4)
    def rodar(s):
        for a in s.atores: a.gravar(1, s.Q)
        for a in s.atores: _ator.verificar(a, 1, s.Q)
        s.saida.mkdir(parents=True, exist_ok=True)
        for a in s.atores:  # foley: um passo por contato real do pé
            for l in "DE":
                for f in range(2, s.Q + 1):
                    if a.info[f][l][0] and not a.info[f - 1][l][0]: s.som(f, "passo", .5)
        (s.saida / "sons.json").write_text(json.dumps(dict(quadros=s.Q, cortes=[i for i, _ in s.cams], sons=sorted(s.sons, key=lambda x: x["q"])), indent=1))
        s._visao(); a = s.args; op = lambda k, d: a[a.index(k) + 1] if k in a else d
        if "--verificar" in a: return
        m.brilho(.45, 1.4, .55); c = s.cena.cycles; r = s.cena.render; r.use_persistent_data = True
        r.engine = "CYCLES"; c.use_adaptive_sampling = True; c.use_fast_gi = False; c.caustics_reflective = c.caustics_refractive = False
        c.samples, c.use_denoising, c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = int(op("--amostras", 8)), True, 2, 2, 1, 6
        c.denoiser, c.denoising_input_passes, c.sample_clamp_indirect = "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL", 3
        r.resolution_percentage = int(op("--escala", 50)); r.image_settings.media_type, r.image_settings.file_format = "IMAGE", "PNG"
        r.use_overwrite, r.use_placeholder = False, True
        if "--gpu" in a:
            p = bpy.context.preferences.addons["cycles"].preferences
            for tipo in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
                try: p.compute_device_type = tipo; p.refresh_devices()
                except Exception: continue
                if any(d.type == tipo for d in p.devices):
                    for d in p.devices: d.use = True
                    c.device = "GPU"; print("GPU", tipo); break
        if "--quadros" in a:
            for f in map(int, op("--quadros", "").split(",")):
                s.cena.frame_set(f); s.cena.camera = [c for i, c in s.cams if i <= f][-1]
                r.filepath = str(s.saida / f"previa_{f:04d}.png"); r.use_overwrite = True; bpy.ops.render.render(write_still=True)
            return
        r.filepath = str(s.saida / "q_"); bpy.ops.render.render(animation=True)

def flora(mundo, n, area, evitar=lambda x, y: False, sem=5):
    """Tufos de capim e flores em cruz, numa malha só."""
    r = random.Random(sem); vs, fs, mi = [], [], []; mats = []
    for nome, talo, flor in (("capim", (.30, .55, .28), None), ("flor_a", (.28, .50, .28), (.98, .85, .40)), ("flor_b", (.28, .50, .28), (.75, .50, 1))):
        a = np.zeros((16, 16, 3)); al = np.zeros((16, 16)); rr = random.Random(nome)
        for x in (range(1, 15) if not flor else (7, 8)):
            h = rr.randint(4, 12) if not flor else 9; a[16-h:, x] = np.array(talo) * rr.uniform(.75, 1.2); al[16-h:, x] = 1
        if flor: a[3:8, 5:11] = flor; al[3:8, 6:10] = 1; al[4:7, 5:11] = 1; a[5, 7:9] = (1, .6, .2)
        mats.append(blocos.mat_pixel(f"M_{nome}", blocos.imagem(nome, a, al), alpha=True))
    for _ in range(n):
        x, y = r.uniform(*area[0]), r.uniform(*area[1]); fx, fy = math.floor(x), math.floor(y)
        if evitar(x, y): continue
        z = mundo.topo(x, y)
        if mundo.b.get((fx, fy, z - 1)) != "grama": continue
        k = r.choices((0, 1, 2), (8, 1, 1))[0]; h = r.uniform(.5, .8)
        for ang in (.785, 2.356):
            dx, dy = math.cos(ang) * .4, math.sin(ang) * .4; i = len(vs)
            vs += [(x-dx, y-dy, z), (x+dx, y+dy, z), (x+dx, y+dy, z+h), (x-dx, y-dy, z+h)]; fs.append((i, i+1, i+2, i+3)); mi.append(k)
    me = bpy.data.meshes.new("ENV_flora"); me.from_pydata(vs, [], fs); [me.materials.append(x) for x in mats]; me.polygons.foreach_set("material_index", mi)
    me.uv_layers.new(name="UV").uv.foreach_set("vector", np.tile(np.array([0,0,1,0,1,1,0,1], np.float32), len(fs))); o = bpy.data.objects.new("ENV_flora", me); bpy.context.scene.collection.objects.link(o)
