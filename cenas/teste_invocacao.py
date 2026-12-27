"""Plano de teste: figura encapuzada ergue um cristal no círculo de pedras.
blender -b -P cenas/teste_invocacao.py -- PASTA [MOTOR AMOSTRAS ESCALA INICIO FIM] [--hdri arquivo]"""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))
import bpy
from mathutils import Matrix, Vector, noise
import magia as m

a = m.argumentos()
hdri = None
if "--hdri" in a:
    i = a.index("--hdri"); hdri = pathlib.Path(a[i + 1]).resolve(); del a[i:i + 2]
Q = 72
s = m.nova_cena(Q)
m.ceu(hdri, .12 if hdri else 1)
CIANO, VIOLETA = (.08, .55, 1), (.45, .12, 1)
pedra = m.material("M_pedra", (.10, .11, .13), .8, relevo=.8, escala=3)
chao = m.material("M_chao", (.035, .045, .04), .75, relevo=.7, escala=5)
pano = m.material("M_manto", (.16, .07, .26), .8, relevo=.25, escala=14)
madeira = m.material("M_madeira", (.12, .06, .03), .7, relevo=.5)
ouro = m.material("M_ouro", (.8, .45, .12), .3, 1)
magico = m.material("M_magia", (0, 0, 0), emissao=CIANO, forca=9)
runas = m.material("M_runas", (0, 0, 0), emissao=VIOLETA, forca=7)
cristal = m.material("M_cristal", (.2, .6, 1), .08, emissao=CIANO, forca=.35)

def malha(nome, verts, faces, mat, suave=True):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    if suave: me.shade_smooth()
    o = bpy.data.objects.new(nome, me)
    s.collection.objects.link(o)
    return o

# terreno: plano no centro, colinas no horizonte
N, T = 160, 80
alt = lambda x, y: noise.noise(Vector((x * .5, y * .5, 0))) * .10 + max(0, math.hypot(x, y) - 9) * .13 * (1 + noise.noise(Vector((x * .09, y * .09, 5))) * 1.8)
vs = [((i / N - .5) * T, (j / N - .5) * T) for j in range(N + 1) for i in range(N + 1)]
malha("ENV_chao", [(x, y, alt(x, y)) for x, y in vs],
      [(j*(N+1)+i, j*(N+1)+i+1, (j+1)*(N+1)+i+1, (j+1)*(N+1)+i) for j in range(N) for i in range(N)], chao)

rnd = random.Random(11)
for i in range(9):  # menires com runas voltadas para o centro
    ang = 2 * math.pi * i / 9 + .17
    if math.sin(ang) < -.75: continue  # abre espaço para a câmera
    h = rnd.uniform(2.8, 4.4)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(5.4 * math.cos(ang), 5.4 * math.sin(ang), h / 2 - .2))
    o = bpy.context.object; o.name = "ENV_menir"
    o.scale = (.6, 1.25, h); o.rotation_euler = (rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), ang)
    bpy.ops.object.transform_apply(location=False, rotation=False)
    for v in o.data.vertices:
        if v.co.z > 0: v.co.x *= .7; v.co.y *= rnd.uniform(.6, .85); v.co.z += rnd.uniform(-.3, .2)
    b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .09, 3
    sd = o.modifiers.new("s", "SUBSURF"); sd.subdivision_type = "SIMPLE"; sd.levels = sd.render_levels = 4
    tx = bpy.data.textures.new("t", "CLOUDS"); tx.noise_scale = .5
    d = o.modifiers.new("d", "DISPLACE"); d.texture, d.strength = tx, .14
    o.data.materials.append(pedra); o.data.shade_smooth()
    for k in range(3):
        for traco in m.runa(rnd, .2):
            # (x, y) do glifo -> face interna do menir (eixo local -X)
            c = m.curva("FX_runa_pedra", [(-.40 + .06 * (k), p[0], p[1] + h * (.24 - .22 * k) ) for p in traco], .016, runas)
            c.data.transform(Matrix.Translation((-.03 * (3 - k) + .0, 0, 0)))
            c.location, c.rotation_euler = o.location, o.rotation_euler

# figura encapuzada, de costas, olhando para o cristal
FY = -2.55
perfil = [(.62,0),(.55,.25),(.44,.7),(.34,1.1),(.33,1.3),(.36,1.42),(.27,1.52),(.17,1.57),(.20,1.66),(.215,1.78),(.17,1.92),(.08,2.02),(.0,2.06)]
S = 64; vs = []
for r, z in perfil:
    for k in range(S):
        an = 2 * math.pi * k / S
        dobra = 1 + (.10 * math.sin(an * 9 + z * 1.5) + .04 * math.sin(an * 17)) * max(0, 1 - z / 1.35)
        vs.append((r * dobra * math.cos(an), r * dobra * math.sin(an) * .8 - max(0, z - 1.75) * .35, z))
manto = malha("PER_mago", vs, [(j*S+k, j*S+(k+1)%S, (j+1)*S+(k+1)%S, (j+1)*S+k) for j in range(len(perfil)-1) for k in range(S)], pano)
manto.location = (0, FY, .0)
sb = manto.modifiers.new("s", "SUBSURF"); sb.levels = sb.render_levels = 2
def manga(lado, mao):
    c = m.curva("PER_manga", [(lado * .27, FY, 1.42), (lado * .5, FY + .18, 1.3), mao], .11, pano)
    for p, r in zip(c.data.splines[0].points, (.9, 1.0, 1.25)): p.radius = r
    c.data.use_fill_caps = True
manga(1, (.66, FY + .45, 1.45)); manga(-1, (-.6, FY + .5, 1.6))
m.curva("PER_cajado", [(.68, FY + .5, 0), (.67, FY + .5, 1.2), (.69, FY + .5, 2.15)], .028, madeira)
m.curva("PER_aro", [(.69 + .13 * math.cos(t * .2618), FY + .5, 2.28 + .13 * math.sin(t * .2618)) for t in range(24)], .018, ouro, True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.06, location=(.69, FY + .5, 2.28)); bpy.context.object.data.materials.append(magico)

# cristal, círculos e fagulhas
v = [(.34 * math.cos(k * math.pi / 3), .34 * math.sin(k * math.pi / 3), z) for z in (-.25, .35) for k in range(6)] + [(0, 0, -1), (0, 0, .85)]
hero = malha("HERO_cristal", v, [(k, (k+1)%6, 6+(k+1)%6, 6+k) for k in range(6)] + [((k+1)%6, k, 12) for k in range(6)] + [(6+k, 6+(k+1)%6, 13) for k in range(6)], cristal, False)
bv = hero.modifiers.new("b", "BEVEL"); bv.width, bv.segments = .02, 2
m.animar(hero, "location", {1: (0, 0, 1.7), Q: (0, 0, 2.5)}); m.animar(hero, "rotation_euler", {1: 0, Q: 1.8}, "LINEAR", 2)
m.circulo_magico(2.1, magico, Q).location.z = .14
aro = m.circulo_magico(1.15, runas, Q, 21, 12); aro.rotation_euler = (math.radians(72), 0, 0); aro.location = (0, .5, 2.2)
m.fagulhas(140, magico, Q, 2.0, 4.5)

m.luz("LGT_recorte", "AREA", (-3.5, -1.8, 3), 160, CIANO, (0, FY, 1.3), 1.2)
# luzes: lua fria por trás + a própria magia
m.luz("LGT_lua", "SUN", (-6, 9, 9), 2.4, (.55, .7, 1), (0, 0, 0), 1)
nucleo = m.luz("LGT_cristal", "POINT", (0, 0, 2.2), 120, CIANO, tamanho=.4)
m.animar(nucleo.data, "energy", {1: 90, 36: 190, Q: 330})
m.luz("LGT_circulo", "POINT", (0, 0, .5), 45, CIANO, tamanho=.8)
m.luz("LGT_contorno", "AREA", (3.2, -3.6, 3.2), 260, (.75, .45, 1), (0, FY, 1.3), 1.2)
m.camera({1: (-3.6, -9.6, 1.7), Q: (-2.6, -8.4, 2.1)}, (.1, -.3, 1.75), 34, 4, hero)
m.brilho(.55, 1.5, .55)

p = pathlib.Path(a[0]).resolve() if a else pathlib.Path("renders/teste").resolve()
p.mkdir(parents=True, exist_ok=True)
motor, am, esc = (a[1:4] + ["BLENDER_EEVEE", "16", "50"][len(a[1:4]):])
m.renderizar(p, motor, int(am), int(esc), (int(a[4]), int(a[5])) if len(a) > 5 else None)
