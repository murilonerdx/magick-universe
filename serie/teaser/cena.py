"""Teaser / abertura fria do ep01: o cristal que canta."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib"))
import bpy, magia as m, blocos, ator
from mathutils import Vector, noise
from set import Set, flora
Q = 480; S = Set(Q, "magia"); rnd = random.Random(8)

# ----- mundo
w = blocos.Mundo()
def relevo(x, y):
    d = math.hypot(x * .9, y); n = noise.noise(Vector((x * .045, y * .045, 2)))
    return max(0, round((d - 25) * .34 * (.75 + n * 1.5))) if d < 66 else None
w.terreno(64, relevo)
trilha = [(-8, -12.5), (-5, -8), (-1.6, -5.4), (0, -3.4)]
longe = [(-34, 9), (-24, 2), (-17, -8), (-12, -14)] + trilha
def dist(x, y, pts=longe): return min((Vector((x, y)) - Vector(a).lerp(Vector(b), k / 12)).length for a, b in zip(pts, pts[1:]) for k in range(13))
for x in range(-40, 6):
    for y in range(-18, 14):
        if w.topo(x, y) == 0 and dist(x + .5, y + .5) < 1.15: w.por(x, y, -1, "trilha")
for x in range(-7, 7):
    for y in range(-7, 7):
        if math.hypot(x + .5, y + .5) < 4.2: w.por(x, y, -1, rnd.choice(("tijolo", "tijolo", "musgo")))
for i in range(8):
    a = 2 * math.pi * (i + .5) / 8; x, y = round(5.6 * math.cos(a) - .5), round(5.6 * math.sin(a) - .5); h = rnd.randint(2, 4)
    if dist(x + .5, y + .5) < 1.7: continue   # abre a passagem da trilha
    for z in range(h): w.por(x, y, z, "minerio" if z == h - 2 else "musgo" if rnd.random() < .5 else "tijolo")
for x, y in ((-10, -11), (-5, -11), (-30, 4), (-19, -4)): w.por(x, y, 0, "tronco"); w.por(x, y, 1, "lanterna")
for x, y in ((-34, 12), (-24, 9), (-38, 1), (-29, 18), (-20, 17)): w.casa(x, y, rnd.choice((5, 6, 7)), 5, rnd.choice((3, 4)))
for i in range(75):
    x, y = rnd.randint(-52, 50), rnd.randint(-46, 52)
    if math.hypot(x, y) > 11 and dist(x, y) > 5 and not (-42 < x < -11 and -3 < y < 26) and w.topo(x, y) < 9 and w.b.get((x, y, w.topo(x, y) - 1)) == "grama": w.arvore(x, y, S.t["folha"] if rnd.random() < .8 else "folha_verde", rnd.randint(4, 7), i)
w.ilha(13, 40, 25, 9, 3); w.arvore(13, 40, "folha_rosa", 6); w.arvore(17, 42, "folha_rosa", 5); w.arvore(9, 37, "folha_rosa", 4); w.ilha(-14, 52, 33, 5, 8); w.ilha(29, 50, 32, 4, 6)
w.construir(); blocos.nuvens(18, 46, 90)
flora(w, 1500, ((-26, 20), (-20, 20)))

# ----- elenco
luma = S.ator("Luma", ator.pele((.40,.22,.58), (.42,.16,.12), (.93,.72,.58), (.25,.20,.34), (.33,.22,.16), (.92,.72,.32)), chapeu=(.10,.03,.20), capa=(.13,.03,.22), chao=w.topo).em(*trilha[0], -34)
f = luma.andar(1, trilha[1:]); print("Luma chega", f)
CR = (0, 0, 2.05)
luma.olhar(120, 205, CR).olhar(205, 372, CR).olhar(376, Q, (0, 4.6, 1.5))
luma.expressao(208, 372, sobrancelha=.9); luma.expressao(376, Q, sobrancelha=1, boca=.35)
luma.gesto(292, 374, "erguer_mao").gesto(380, Q + 20, "susto")
vulto = S.ator("Vulto", ator.pele((.05,.03,.08), (.04,.02,.06), (.05,.03,.07), (.04,.03,.06), (.03,.02,.04), (.16,.06,.26), 3), tez=(.004,.002,.006), iris=(.36,.03,1), cabelo=(.004,.002,.006), olho_brilho=5, capa=(.008,.003,.015), chao=w.topo, semente=4)
vulto.em(.0, 7.6, 180); vulto.andar(404, [(0, 6.2), (0, 4.3)], velocidade=1.7); vulto.expressao(400, Q, raiva=1); vulto.olhar(400, Q, (0, -3.4, 1.6))

for o in vulto.arm.children:   # só existe depois que o portal abre
    for f, h in ((1, True), (396, False)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
b = vulto.rosto.data.materials[0].node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = (.02, .01, .04, 1); b["Emission Strength"].default_value = 0

# ----- cristal, magia, portal
mc = blocos.mat_bloco("cristal"); raiz = bpy.data.objects.new("HERO_cristal", None); S.cena.collection.objects.link(raiz)
for dz, t in ((-.52, .2), (-.3, .36), (0, .5), (.32, .36), (.54, .2), (.7, .1)): c = blocos.cubo("HERO_c", "cristal", t); c.parent = raiz; c.location.z = dz; c.rotation_euler.z = .785 * (abs(dz) > .4)
m.animar(raiz, "location", {k: (0, 0, 2.05 + .12 * math.sin(k / 24 * 2.2)) for k in range(1, Q + 13, 12)}); m.animar(raiz, "rotation_euler", {1: 0, 300: 5, Q: 16}, "LINEAR", 2)
CI, VI = (.12, .65, 1), (.45, .10, 1)
lc = m.luz("LGT_cristal", "POINT", (0, 0, 2.0), 45, CI, tamanho=.3); m.animar(lc.data, "energy", {1: 45, 298: 55, 312: 260, 340: 170, 372: 420, 378: 110})
mg = m.material("M_magia", (0, 0, 0), emissao=CI, forca=7); ci = m.circulo_magico(3.1, mg, Q); ci.location.z = .05
m.animar(ci, "scale", {1: (.001,) * 3, 299: (.001,) * 3, 322: (1.06,) * 3, 328: (1,) * 3})
mr = m.material("M_magia2", (0, 0, 0), emissao=VI, forca=6); c2 = m.circulo_magico(1.0, mr, Q, 21, 10); c2.rotation_euler.x = math.radians(90); c2.location = (0, .3, 2.05)
m.animar(c2, "scale", {1: (.001,) * 3, 312: (.001,) * 3, 332: (1.08,) * 3, 338: (1,) * 3, 372: (1,) * 3, 380: (3,) * 3, 381: (.001,) * 3})
fg = m.material("M_fagulha", (0, 0, 0), emissao=(.35, .8, 1), forca=10)
n0 = set(bpy.data.objects); m.fagulhas(70, fg, Q, 3.0, 5, .03)
for o in set(bpy.data.objects) - n0:
    for h, ate in ((True, 304),): o.hide_render = h; o.keyframe_insert("hide_render", frame=1); o.hide_render = False; o.keyframe_insert("hide_render", frame=ate)
vg = m.material("M_vagalume", (0, 0, 0), emissao=(1, .75, .25), forca=9)
for i in range(46):
    o = blocos.cubo("FX_vaga", "lanterna", .035); o.data = o.data.copy() if i == 0 else primeiro; primeiro = o.data
    if i == 0: o.data.materials.clear(); o.data.materials.append(vg); o.data.polygons.foreach_set("material_index", [0] * 6)
    c = (rnd.uniform(-14, 7), rnd.uniform(-14, 9), rnd.uniform(.5, 2.8)); fa = rnd.uniform(0, 6)
    m.animar(o, "location", {k: (c[0] + .7 * math.sin(k * .021 + fa), c[1] + .7 * math.cos(k * .017 + fa), c[2] + .35 * math.sin(k * .04 + fa)) for k in range(1, Q + 24, 24)})
for i in range(16):  # blocos arrancados do chão
    a = i * 2.4; r = 2.1 + (i % 4) * .75; t = rnd.uniform(.28, .62); o = blocos.cubo("FX_bloco", rnd.choice(("grama", "terra", "pedra", "tijolo", "minerio")), round(t, 1)); x, y = r * math.cos(a), r * math.sin(a)
    if y < -1.6 and abs(x) < 1.6: y = 2.2
    s0 = 312 + i * 2; alt = rnd.uniform(1.2, 3.8)
    m.animar(o, "location", {s0: (x, y, -.5), s0 + 30: (x * 1.05, y * 1.05, alt), s0 + 62: (x * 1.02, y * 1.05, alt + .22), Q: (x * 1.2, y * 1.15, alt + .6)}); m.animar(o, "rotation_euler", {s0: (0, 0, 0), Q: (rnd.uniform(-3, 3), rnd.uniform(-3, 3), rnd.uniform(-3, 3))})
PY = 5.4
borda = [(x, z) for x in range(-2, 3) for z in (0, 5)] + [(x, z) for z in range(1, 5) for x in (-2, 2)]
for i, (x, z) in enumerate(sorted(borda, key=lambda p: math.atan2(p[1] - 2.5, p[0]))):
    o = blocos.cubo("FX_moldura", "obsidiana", 1); o.location = (x, PY, z + .5 - (.98 if z == 0 else 0)); q = 374 + i; m.animar(o, "scale", {1: (.001,) * 3, q: (.001,) * 3, q + 5: (1.15,) * 3, q + 8: (1,) * 3})
p = blocos.portal("FX_portal", 3, 4.98, (.42, .06, 1), Q); p.location = (0, PY, .02); m.animar(p, "scale", {1: (.001,) * 3, 388: (.001,) * 3, 396: (1.0,) * 3})
lp = m.luz("LGT_portal", "AREA", (0, PY - .3, 2.6), 0, VI, (0, -3, 1), 3); m.animar(lp.data, "energy", {388: 0, 394: 700, 404: 300, Q: 340})
m.luz("LGT_recorte", "AREA", (4, -6.2, 3.2), 70, (1, .62, .45), (0, -3.4, 1.2), 1.5)

pc = blocos.cubo("FX_pista", "cristal", .16); pc.location = (.95, 5.33, 2.45)  # pista do ep. 6: um ponto ciano dentro do portal
m.animar(pc, "scale", {1: (.001,) * 3, 396: (.001,) * 3, 402: (1,) * 3})

# ----- planos (cortes)
S.plano(1, {1: (17, -37, 15), 96: (9, -31, 12)}, {1: (-6, 14, 9), 96: (-5, 14, 8.5)}, 26, vlente=30)
hp = lambda q: luma._estado(q)["p"]
S.plano(97, {k: (hp(k).x + 2.3, hp(k).y + 2.2, .85) for k in range(97, 205, 9)}, {k: (hp(k).x, hp(k).y, 1.12) for k in range(97, 205, 9)}, 34, 3.5, vlente=30)
S.plano(205, {205: (.75, -1.35, 1.62), 288: (.5, -1.62, 1.64)}, {205: (0, -3.35, 1.62), 288: (0, -3.35, 1.62)}, 48, 2.2, mao=.008, vlente=42)
S.plano(289, {289: (4.0, -4.7, 1.3), 372: (3.3, -4.4, 1.7)}, {289: (0, -1.4, 1.5), 372: (0, -1.0, 1.9)}, 27, vlente=24)
S.plano(373, {373: (1.5, -6.6, 1.5), 436: (1.1, -5.6, 1.7)}, {373: (0, 3, 2.2), 436: (0, 3, 2.0)}, 29, mao=.03, vlente=26)
S.plano(437, {437: (.35, 1.0, 1.35), Q: (.2, 1.75, 1.5)}, {437: (0, 4.6, 1.5), Q: (0, 4.35, 1.62)}, 45, 2.5, vlente=42)
for q, n, v in ((2, "vento", .5), (205, "sino", .5), (240, "sino", .4), (299, "carga", .8), (312, "impacto", .6), (373, "impacto", 1), (388, "portal", .9), (437, "grave", 1)): S.som(q, n, v)
S.fala(None, 14, "vozes/narracao.mp3", "Dizem que o mundo foi escrito em blocos... e que toda runa cobra um som de quem escreve.")
S.fala(luma, 226, "vozes/luma_01.mp3", "Ele está... cantando?")
S.rodar()
