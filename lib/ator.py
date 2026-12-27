"""Personagem de blocos com caminhada SEM DESLIZE por construção.

Como: a fase da passada depende da DISTÂNCIA percorrida (não do tempo) e, no apoio, a aresta da sola
que toca o chão (calcanhar -> ponta) fica fixa no mundo; a perna é resolvida por IK analítico a partir dela.
Pele no layout padrão 64x64 (serve qualquer skin autoral ou do usuário). Frente = +Y, direita = +X."""
import math, random
import bpy, numpy as np
from mathutils import Matrix, Vector
import blocos

P = 1.8 / 32               # 1 pixel de skin em blocos
COXA = CANELA = 6 * P
PERNA = COXA + CANELA
MEIA_SOLA = 2 * P
ESTILOS = {  # passada (2 passos), fração de apoio, quadril, oscilação, braço, cotovelo, inclinação, altura do pé
    "andar":    dict(passada=.96, apoio=.60, quadril=.628, osc=.016, braco=.55, cotovelo=.25, inclina=.05, pe=.10),
    "furtivo":  dict(passada=.80, apoio=.66, quadril=.570, osc=.008, braco=.25, cotovelo=.75, inclina=.32, pe=.13),
    "correr":   dict(passada=1.75, apoio=.36, quadril=.575, osc=-.030, braco=.95, cotovelo=1.35, inclina=.26, pe=.24),
}
R = Matrix.Rotation; T = Matrix.Translation
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))
lerp = lambda a, b, u: a + (b - a) * u
lerpt = lambda a, b, u: tuple(lerp(x, y, u) for x, y in zip(a, b))
frente = lambda y: Vector((-math.sin(y), math.cos(y), 0))
direita = lambda y: Vector((math.cos(y), math.sin(y), 0))

# braço: (frente/cima, abrir, cotovelo) em radianos; D/E = direito/esquerdo; tronco/cabeca = (inclinar, girar)
GESTOS = {
    "erguer_mao": [(0, {}), (.35, dict(D=(1.75, .1, .15), cabeca=(.12, 0))), (1, dict(D=(1.85, .1, .1), cabeca=(.15, 0)))],
    "conjurar":   [(0, {}), (.18, dict(D=(.5, .5, 1.6), E=(.5, .5, 1.6), tronco=(.15, 0))), (.35, dict(D=(2.1, .35, .25), E=(2.1, .35, .25), tronco=(-.15, 0), cabeca=(.25, 0))), (1, dict(D=(2.2, .4, .2), E=(2.2, .4, .2), tronco=(-.18, 0), cabeca=(.3, 0)))],
    "susto":      [(0, {}), (.2, dict(D=(1.1, .7, 1.2), E=(1.1, .7, 1.2), tronco=(-.28, 0), cabeca=(.1, 0))), (1, dict(D=(.9, .5, 1.3), E=(.9, .5, 1.3), tronco=(-.2, 0)))],
    "apontar":    [(0, {}), (.3, dict(D=(1.55, 0, 0), tronco=(.06, .12))), (1, dict(D=(1.55, 0, 0), tronco=(.06, .12)))],
    "acenar":     [(0, {}), (.2, dict(D=(2.6, .3, .5)))] + [(.3 + i * .1, dict(D=(2.6, .3 + .35 * (i % 2), .5))) for i in range(7)] + [(1, dict(D=(2.6, .3, .5)))],
    "explicar":   [(0, {}), (.25, dict(D=(.7, .25, 1.1), cabeca=(-.08, .1))), (.5, dict(D=(.45, .5, .8), E=(.5, .3, 1.0), cabeca=(.06, -.08))), (.75, dict(D=(.8, .3, 1.0), E=(.35, .2, .7), cabeca=(-.05, .05))), (1, dict(D=(.4, .2, .6)))],
    "comemorar":  [(0, {}), (.2, dict(D=(2.9, .3, .2), E=(2.9, .3, .2))), (.5, dict(D=(2.4, .5, .8), E=(2.4, .5, .8))), (.8, dict(D=(2.9, .3, .2), E=(2.9, .3, .2))), (1, {})],
    "pensar":     [(0, {}), (.3, dict(D=(.95, -.25, 1.9), E=(.7, -.35, 1.3), cabeca=(-.12, .15))), (1, dict(D=(.95, -.25, 1.9), E=(.7, -.35, 1.3), cabeca=(-.12, .15)))],
    "golpear":    [(0, {}), (.35, dict(D=(2.7, .1, 1.0), tronco=(-.1, -.3))), (.5, dict(D=(.7, -.1, 0), tronco=(.3, .35))), (1, {})],
}

# ---------- pele ----------
def pele(roupa, cabelo, tez, calca, bota, detalhe, sem=0):
    """Skin original 64x64 -> (rgb, alpha), linha 0 = topo."""
    a = np.zeros((64, 64, 3)); al = np.zeros((64, 64)); r = np.random.default_rng(sem)
    def pinta(x, y, w, h, c, v=.05): a[y:y+h, x:x+w] = np.clip(np.array(c) * (1 + v * r.uniform(-1, 1, (h, w, 1))), 0, 1); al[y:y+h, x:x+w] = 1
    pinta(0, 0, 32, 16, tez, .03); pinta(8, 0, 8, 8, cabelo, .12)
    pinta(0, 8, 8, 5, cabelo, .12); pinta(16, 8, 8, 5, cabelo, .12); pinta(24, 8, 8, 8, cabelo, .12); pinta(8, 8, 8, 2, cabelo, .12)
    pinta(8, 10, 1, 2, cabelo, .1); pinta(15, 10, 1, 2, cabelo, .1); pinta(0, 13, 4, 3, cabelo, .1); pinta(20, 13, 4, 3, cabelo, .1)
    pinta(16, 16, 24, 16, roupa); pinta(16, 28, 24, 1, detalhe); pinta(20, 20, 8, 1, detalhe); pinta(23, 21, 2, 7, np.array(roupa) * 1.3)
    for x, y in ((40, 16), (32, 48)): pinta(x, y, 16, 16, roupa); pinta(x, y + 13, 16, 3, tez, .03); pinta(x, y + 12, 16, 1, detalhe); pinta(x + 8, y, 4, 4, tez)
    for x, y in ((0, 16), (16, 48)): pinta(x, y, 16, 16, calca); pinta(x, y + 12, 16, 4, bota); pinta(x + 8, y, 4, 4, bota)
    # saia da túnica (camada externa das pernas) e franja
    for x, y in ((0, 32), (0, 48)): pinta(x, y + 4, 16, 4, roupa); pinta(x, y + 8, 16, 1, detalhe)
    pinta(40, 8, 8, 2, cabelo, .12); pinta(40, 10, 2, 1, cabelo, .1); pinta(46, 10, 2, 1, cabelo, .1); pinta(32, 8, 8, 6, cabelo, .12); pinta(48, 8, 8, 6, cabelo, .12); pinta(56, 8, 8, 8, cabelo, .12)
    return a, al

class _Malha:
    def __init__(self): self.v, self.f, self.uv, self.w, self.m = [], [], [], [], []
    def caixa(self, uv0, dim, centro, base, osso, junta=None, osso2=None, infla=0., mat=0):
        """dim (w,h,d) px; base z px; se junta, dobra suave entre osso (acima) e osso2 (abaixo)."""
        w, h, d = dim; u, v = uv0; g = infla
        zs = sorted({0., float(h)} | ({junta - base + k for k in (-1.2, -.4, .4, 1.2)} if junta else set()))
        X, Y = (w / 2 + g), (d / 2 + g)
        lados = {(1, 0): (((X, -Y), (X, Y)), u, d), (0, 1): (((X, Y), (-X, Y)), u + d, w), (-1, 0): (((-X, Y), (-X, -Y)), u + d + w, d), (0, -1): (((-X, -Y), (X, -Y)), u + 2 * d + w, w)}
        def peso(z):
            if junta is None: return {osso: 1.}
            k = suave((z - (junta - 1.2)) / 2.4); return {osso: k, osso2: 1 - k}
        def quad(pts, uvs):
            i = len(self.v)
            for (x, y, z) in pts: self.v.append(((centro[0] + x) * P, (centro[1] + y) * P, z * P)); self.w.append(peso(z))
            self.f.append((i, i + 1, i + 2, i + 3)); self.uv += [(a / 64, 1 - b / 64) for a, b in uvs]; self.m.append(mat)
        zz = lambda z: base + z + (g if z == h else -g if z == 0 else 0)
        for (p, q), uu, ww in lados.values():
            for z0, z1 in zip(zs, zs[1:]):
                a, b = zz(z0), zz(z1); va, vb = v + d + h - z0, v + d + h - z1
                quad(((*p, a), (*q, a), (*q, b), (*p, b)), ((uu, va), (uu + ww, va), (uu + ww, vb), (uu, vb)))
        t, b = zz(h), zz(0)
        quad(((X, Y, t), (-X, Y, t), (-X, -Y, t), (X, -Y, t)), ((u+d, v+d), (u+d+w, v+d), (u+d+w, v), (u+d, v)))
        quad(((X, -Y, b), (-X, -Y, b), (-X, Y, b), (X, Y, b)), ((u+d+w, v+d), (u+d+2*w, v+d), (u+d+2*w, v), (u+d+w, v)))
    def lisa(self, a, b, osso, mat):
        """Caixa de cor lisa entre cantos a e b (px)."""
        i = len(self.v)
        for z in (a[2], b[2]):
            for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])): self.v.append((x * P, y * P, z * P)); self.w.append({osso: 1.})
        for q in ((0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)): self.f.append(tuple(i + k for k in q)); self.uv += [(0, 0)] * 4; self.m.append(mat)
    def objeto(self, nome, arm, mats):
        me = bpy.data.meshes.new(nome); me.from_pydata(self.v, [], self.f)
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", self.m)
        me.uv_layers.new(name="UV").uv.foreach_set("vector", np.array(self.uv, np.float32).ravel())
        o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
        for i, w in enumerate(self.w):
            for k, x in w.items():
                if x > 0: (o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i], x, "REPLACE")
        o.parent = arm; md = o.modifiers.new("Rig", "ARMATURE"); md.object = arm
        return o

def _liso(nome, cor, brilho=0., rug=.8):
    m = bpy.data.materials.new(nome); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*cor, 1); p.inputs["Roughness"].default_value = rug
    if brilho: p.inputs["Emission Color"].default_value = (*cor, 1); p.inputs["Emission Strength"].default_value = brilho
    return m

OSSOS = {"tronco": ((0,0,12), (0,0,24)), "cabeca": ((0,0,24), (0,0,32)), "capa": ((0,-2,24), (0,-2,10))}
for _l, _s in (("D", 1), ("E", -1)):
    OSSOS |= {f"braco_{_l}": ((6*_s,0,22), (6*_s,0,18)), f"antebraco_{_l}": ((6*_s,0,18), (6*_s,0,12)), f"coxa_{_l}": ((2*_s,0,12), (2*_s,0,6)), f"canela_{_l}": ((2*_s,0,6), (2*_s,0,0))}

class Ator:
    def __init__(self, nome, skin, tez=(.72,.45,.32), iris=(.03,.30,.10), cabelo=(.16,.035,.02), chapeu=None, capa=None, olho_brilho=0., chao=None, semente=1):
        """skin: (rgb, alpha) de pele() ou caminho de PNG 64x64. chapeu/capa: cor linear ou None."""
        self.nome, self.seg, self.ges, self.olh, self.fal, self.exp = nome, [], [], [], [], []
        self.chao = chao or (lambda x, y: 0.); self.rnd = random.Random(semente); self.info = {}
        ad = bpy.data.armatures.new(nome); self.arm = arm = bpy.data.objects.new(f"PER_{nome}", ad)
        bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for k, (a, b) in OSSOS.items(): e = ad.edit_bones.new(k); e.head, e.tail = Vector(a) * P, Vector(b) * P
        bpy.ops.object.mode_set(mode="OBJECT")
        self.repouso = {b.name: b.matrix_local.copy() for b in ad.bones}
        if isinstance(skin, tuple): im = blocos.imagem(f"skin_{nome}", *skin)
        else: im = bpy.data.images.load(str(skin))
        g = _Malha()
        for of, inf in (((0, 0), 0), ((32, 0), .5)): g.caixa(of, (8, 8, 8), (0, 0), 24, "cabeca", infla=inf)
        g.caixa((16, 16), (8, 12, 4), (0, 0), 12, "tronco"); g.caixa((16, 32), (8, 12, 4), (0, 0), 12, "tronco", infla=.25)
        for l, s, b, b2, p, p2 in (("D", 1, (40,16), (40,32), (0,16), (0,32)), ("E", -1, (32,48), (48,48), (16,48), (0,48))):
            for of, inf in ((b, 0), (b2, .25)): g.caixa(of, (4, 12, 4), (6 * s, 0), 12, f"braco_{l}", 18, f"antebraco_{l}", inf - .01)
            for of, inf in ((p, 0), (p2, .22)): g.caixa(of, (4, 12, 4), (2 * s, 0), 0, f"coxa_{l}", 6, f"canela_{l}", inf if inf else -.0)
        self.corpo = g.objeto(f"PER_{nome}_corpo", arm, [blocos.mat_pixel(f"M_{nome}", im, alpha=True, nevoa=False)])
        x = _Malha(); mats = [_liso(f"M_{nome}_x{i}", c) for i, c in enumerate((chapeu or (0,0,0), tuple(min(1, k * 3.2) for k in (chapeu or (0,0,0))), capa or (0,0,0)))]
        if chapeu:
            for a, b, m in (((-7,-7,30.6),(7,7,31.8),0), ((-4.7,-4.7,31.8),(4.7,4.7,33.6),1), ((-4.4,-4.4,33.6),(4.4,4.4,36),0), ((-3.2,-3.8,36),(3.2,2.6,39),0), ((-2,-3.6,39),(2,.4,42),0), ((-1,-3.8,42),(1,-1.8,44.5),0)): x.lisa(a, b, "cabeca", m)
        if capa: x.lisa((-5, -3.2, 7), (5, -2.4, 24.2), "capa", 2)
        if x.v: x.objeto(f"PER_{nome}_extra", arm, mats)
        self._rosto(tez, iris, cabelo, olho_brilho)
    def _rosto(s, tez, iris, cabelo, br):
        """Olhos, pálpebras, sobrancelhas e boca com shape keys, para atuação de verdade."""
        g = _Malha(); Y = 4.0
        def placa(x, z, w, h, y, m): g.lisa((x - w/2, Y, z - h/2), (x + w/2, Y + y, z + h/2), "cabeca", m)
        grupos = {}
        def marca(k, f): i = len(g.v); f(); grupos.setdefault(k, []).append((i, len(g.v)))
        for sx in (1, -1):
            placa(sx * 2, 27.6, 2, 2.1, .06, 0)
            marca("iris", lambda: placa(sx * 1.55, 27.55, 1.1, 1.9, .10, 1)); marca("iris", lambda: placa(sx * 1.55 + .28, 28.15, .42, .42, .13, 0))
            marca("palp", lambda: placa(sx * 2, 28.72, 2.06, .12, .16, 2))
            marca("sobr", lambda: placa(sx * 2, 29.3, 2.2, .5, .22, 3))
        marca("boca", lambda: placa(0, 25.4, 1.9, .28, .08, 4))
        m = [_liso(f"M_{s.nome}_olho", (.9, .9, .92), .15), _liso(f"M_{s.nome}_iris", iris, br or .12, .2), _liso(f"M_{s.nome}_palp", tez), _liso(f"M_{s.nome}_sobr", cabelo), _liso(f"M_{s.nome}_boca", (.16, .03, .03))]
        o = s.rosto = g.objeto(f"PER_{s.nome}_rosto", s.arm, m); base = np.array(g.v); o.shape_key_add(name="base")
        def chave(n, k, fn):
            sk = o.shape_key_add(name=n); sk.slider_min, sk.slider_max = -1, 1; c = base.copy()
            for a, b in grupos[k]: c[a:b] = fn(c[a:b].copy())
            sk.data.foreach_set("co", c.astype(np.float32).ravel())
        def fecha(v): v[v[:, 2] < v[:, 2].mean(), 2] = 26.5 * P; return v
        def abre(v): b = v[:, 2] < v[:, 2].mean(); v[b, 2] -= 1.25 * P; v[:, 0] *= .8; return v
        chave("piscar", "palp", fecha); chave("boca", "boca", abre)
        chave("sorriso", "boca", lambda v: v * (1.45, 1, 1))
        chave("sobrancelha", "sobr", lambda v: v + (0, 0, .75 * P))
        chave("olhar_x", "iris", lambda v: v + (.42 * P, 0, 0))
        def irrita(v): v[:, 2] -= (.9 - abs(v[:, 0] / P) * .3) * P; return v
        chave("raiva", "sobr", irrita)

    # ---------- direção (API do roteiro; quadros) ----------
    def em(s, x, y, olhando=0.):
        s.seg.append(dict(tipo="pose", a=1, b=1, p=Vector((x, y)), y=math.radians(olhando))); return s
    def _fim(s): g = s.seg[-1]; return (g["p"], g["y"]) if g["tipo"] == "pose" else ((g["fim"], g["yaw"]) if g["tipo"] == "pulo" else (g["pts"][-1], g["yaws"][-1]))
    def andar(s, a, pontos, estilo="andar", velocidade=None):
        """Percorre os pontos (x,y) a partir de onde está. Devolve o quadro final."""
        p0, y0 = s._fim(); pp = [Vector(p0)] + [Vector(p) for p in pontos]
        ini, fim = pp[0] - Vector(frente(y0).xy) * (pp[1] - pp[0]).length, pp[-1] * 2 - pp[-2]
        q = [ini] + pp + [fim]; pts = []
        for i in range(1, len(q) - 2):
            A, B, C, D = q[i-1:i+3]
            for k in range(24):
                t = k / 24; pts.append(.5 * ((2*B) + (C - A)*t + (2*A - 5*B + 4*C - D)*t*t + (3*B - A - 3*C + D)*t**3))
        pts.append(pp[-1]); cum = [0.]
        for u, v in zip(pts, pts[1:]): cum.append(cum[-1] + (v - u).length)
        ys = []
        for i in range(len(pts)):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; y = math.atan2(-d.x, d.y)
            ref = ys[-1] if ys else y0; ys.append(ref + (y - ref + math.pi) % (2 * math.pi) - math.pi)
        dif = abs(ys[0] - y0)
        if dif > math.radians(35): raise ValueError(f"{s.nome}: início da caminhada exige girar {math.degrees(dif):.0f}° no lugar; curve o caminho ou use pular(olhando=)")
        ys = [lerp(y0, y, suave(c / min(.5, cum[-1]))) for y, c in zip(ys, cum)]
        e = ESTILOS[estilo]; v = velocidade or {"andar": 1.5, "furtivo": .8, "correr": 4.6}[estilo]
        S = cum[-1]; be = .5 if e["apoio"] > .5 else .3; n = max(2, round(S / (e["passada"] / 2) + 2 - 2 * be)); fps = bpy.context.scene.render.fps
        dur = max(8, round((S / v + .35) * fps))
        s._livre(a)
        s.seg.append(dict(tipo="andar", a=a, b=a + dur, pts=pts, cum=cum, yaws=ys, S=S, pas=2 * S / (n - 2 + 2 * be), n=n, be=be, e=e, v=v)); return a + dur
    def pular(s, a, destino=None, altura=.55, olhando=None):
        """Salto (também sobe/desce blocos inteiros e gira no ar). Devolve o quadro final."""
        s._livre(a); p, y = s._fim(); d = Vector(destino) if destino else Vector(p)
        z0, z1 = s.chao(*p), s.chao(*d); voo = round(24 * (.28 + .5 * math.sqrt(max(altura, z1 - z0 + .3))))
        y1 = math.radians(olhando) if olhando is not None else y
        s.seg.append(dict(tipo="pulo", a=a, b=a + 14 + voo, voo=voo, ini=Vector(p), fim=d, z0=z0, z1=z1, h=max(altura, z1 - z0 + .3), y0=y, yaw=y1)); return a + 14 + voo
    def _livre(s, a):
        if a < s.seg[-1]["b"]: raise ValueError(f"{s.nome}: ação no quadro {a} começa antes do fim da anterior ({s.seg[-1]['b']})")
    def gesto(s, a, b, nome, forca=1.): s.ges.append((a, b, GESTOS[nome], forca)); return s
    def olhar(s, a, b, alvo): s.olh.append((a, b, alvo)); return s      # alvo: (x,y,z) ou objeto
    def falar(s, a, b, envelope=None): s.fal.append((a, b, envelope)); return s  # envelope: volume 0..1 por quadro
    def expressao(s, a, b, **k): s.exp.append((a, b, k)); return s     # sorriso, sobrancelha, raiva, olhar_x, piscar

    # ---------- solução por quadro ----------
    def _caminho(s, g, d):
        c = g["cum"]; i = min(len(c) - 2, max(0, int(np.searchsorted(c, d, "right")) - 1)); u = (d - c[i]) / max(1e-9, c[i+1] - c[i]); u = min(1, max(0, u))
        return g["pts"][i].lerp(g["pts"][i+1], u), lerp(g["yaws"][i], g["yaws"][i+1], u)
    def _estado(s, f):
        """-> dict(pos, z, yaw, pes{l:(ponto,yaw,z,sinal,apoio,altura)}, act, fase, v, e, extra)"""
        g = s.seg[0]
        for k in s.seg:
            if f >= k["a"]: g = k
        if g["tipo"] == "andar" and f < g["b"]: return s._andando(g, (f - g["a"]) / (g["b"] - g["a"]))
        if g["tipo"] == "pulo" and f < g["b"]: return s._pulando(g, f - g["a"])
        p, y = (g["p"], g["y"]) if g["tipo"] == "pose" else ((g["fim"], g["yaw"]) if g["tipo"] == "pulo" else (g["pts"][-1], g["yaws"][-1]))
        return s._parado(p, y, s.chao(*p))
    def _parado(s, p, y, z, baixo=0.):
        pes = {l: (Vector(p) + (direita(y) * k * 2 * P).xy, y, z, None, True, 0.) for l, k in (("D", 1), ("E", -1))}
        return dict(p=Vector(p), z=z, y=y, pes=pes, act=0., fase=0., v=0., e=ESTILOS["andar"], h=PERNA * .9992 - baixo, lean=baixo * 1.1, ar=0.)
    def _pulando(s, g, t):
        v = g["voo"]
        if t < 8: return s._parado(g["ini"], g["y0"], g["z0"], .20 * (suave(t / 5) if t < 5.5 else 1 - suave((t - 5.5) / 2.5)))
        if t >= 8 + v: k = (t - 8 - v) / 6; return s._parado(g["fim"], g["yaw"], g["z1"], .19 * math.sin(math.pi * min(1, .12 + k * .88)) )
        u = (t - 8) / v; p = g["ini"].lerp(g["fim"], u); y = lerp(g["y0"], g["yaw"], suave(u))
        base = lerp(g["z0"], g["z1"], u); d = g["h"] - max(0, g["z1"] - g["z0"]) * .5; z = base + 4 * d * u * (1 - u)
        st = s._parado(p, y, z, .09 * math.sin(math.pi * u)); enc = .16 * math.sin(math.pi * u)
        st["pes"] = {l: (a, b, z + enc * (1 if l == "D" else .45), 0, False, 0.) for l, (a, b, *_) in st["pes"].items()}; st["ar"] = math.sin(math.pi * u); return st
    def _andando(s, g, u):
        e, S, pas = g["e"], g["S"], g["pas"]; r = min(.45, .28 * g["v"] * 24 / (g["b"] - g["a"]) / max(g["v"], .1) * 1.6)
        area = lambda x: (x * x / (2 * r) if x < r else x - r / 2 if x < 1 - r else (1 - r) - (1 - x) ** 2 / (2 * r)) / (1 - r)
        d = S * area(u); p, y = s._caminho(g, d); f0 = .05; pes = {}
        n, m0 = g["n"], pas / 2 * g["be"]   # primeira e última meia-passada são mais curtas (arranque/freada)
        meio = lambda x: x / m0 if x < m0 else n - (S - x) / m0 if x > S - m0 else 1 + (x - m0) / (pas / 2)
        volta = lambda h: h * m0 if h < 1 else S - (n - h) * m0 if h > n - 1 else m0 + (h - 1) * pas / 2
        ult = lambda i: math.floor(n / 2 + f0 + i * .5 + 1e-6); hd = meio(d) / 2
        ap = lambda i, k: .60 if e["apoio"] < .55 and (k <= 0 or k >= ult(i)) else e["apoio"]
        for l, i, sx in (("D", 0, 1), ("E", 1, -1)):
            fi = hd + f0 + i * .5; k = math.floor(fi + 1e-9); q = fi - k; D = ap(i, k)
            def planta(k):
                m = 0 if k <= 0 else S if k >= ult(i) else min(S, max(0, volta(2 * (k + ap(i, k) / 2 - f0 - i * .5)))); c, yy = s._caminho(g, m); c = c + (direita(yy) * sx * 2 * P).xy; return c, yy, s.chao(*c)
            A, ya, za = planta(k)
            if q <= D + 1e-9: pes[l] = (A, ya, za, None, True, 0.)
            else:
                w = (q - D) / (1 - D); B, yb, zb = planta(k + 1); h = suave(w)
                sobe = max(0, zb - za, za - zb); pes[l] = (A.lerp(B, h), lerp(ya, yb, h), lerp(za, zb, suave(w * 1.6 if zb > za else w * 1.6 - .6)), 1 - 2 * w, False, (e["pe"] + sobe * .35) * math.sin(math.pi * w) ** 1.2)
        act = suave(min(d, S - d) / .30); fase = hd + f0
        zc = sum(s.chao(*s._caminho(g, min(S, max(0, d + o)))[0]) for o in np.linspace(-.3, .3, 13)) / 13
        h = lerp(PERNA * .9992, e["quadril"] + e["osc"] * math.cos(4 * math.pi * (fase - e["apoio"] / 2)), act)
        return dict(p=p, z=zc, y=y, pes=pes, act=act, fase=fase, v=g["v"] * min(1, act), e=e, h=h, lean=e["inclina"] * act, ar=0.)
    def _perna(s, quadril, pe):
        """IK de dois ossos + rolamento da sola. -> (joelho, tornozelo, R coxa, R canela)"""
        c, y, z, sinal, apoio, alt = pe; F, X = frente(y), direita(y); m = MEIA_SOLA
        def base(up, fw): x = (X - up * X.dot(up)).normalized(); return Matrix((x, up.cross(x), up)).transposed()
        chao = Vector((c.x, c.y, z + alt)); bx, by = X, F
        for _ in range(60):
            sx = -1 if bx.z > 0 else 1; sy = (-1 if by.z > 0 else 1) if sinal is None else sinal
            pt = chao + (X - bx) * m * sx + (F - by) * m * sy     # o canto mais baixo da sola fica no seu lugar no chão
            pt.z = z + alt + m * (abs(bx.z) + abs(by.z))
            v = pt - quadril; D = min(v.length, PERNA * .99995); dirr = v.normalized()
            a = math.acos(min(1, max(-1, D / (2 * COXA)))); eixo = (X - dirr * X.dot(dirr)).normalized()
            jo = quadril + Matrix.Rotation(a, 3, eixo) @ dirr * COXA; Rk = base((jo - pt).normalized(), F)
            nx, ny = Rk.col[0], Rk.col[1]; err = (nx - bx).length + (ny - by).length
            if err < 1e-6: break
            bx, by = bx.lerp(nx, .7), by.lerp(ny, .7)
        return jo, pt, base((quadril - jo).normalized(), F), Rk
    def _camada(s, f, chave, neutro):
        """Mistura gestos ativos sobre o valor neutro."""
        v = neutro
        for a, b, ks, fo in s.ges:
            if not a <= f <= b: continue
            t = (f - a) / max(1, b - a); w = fo * suave((f - a) / 5) * suave((b - f) / 7)
            i = max(k for k in range(len(ks)) if ks[k][0] <= t); j = min(i + 1, len(ks) - 1)
            u = suave((t - ks[i][0]) / max(1e-6, ks[j][0] - ks[i][0])) if j > i else 0
            soma = chave in ("tronco", "cabeca"); z = (0, 0) if soma else neutro
            alvo = lerpt(ks[i][1].get(chave, z), ks[j][1].get(chave, z), u)
            v = tuple(x + y * w for x, y in zip(v, alvo)) if soma else lerpt(v, alvo, w)
        return v
    def pose(s, f):
        st = s._estado(f); e, y, act, fa = st["e"], st["y"], st["act"], st["fase"]; T0 = 2 * math.pi
        resp = math.sin(f / 24 * T0 * .28 + s.fase0); q = Vector((st["p"].x, st["p"].y, st["z"] + st["h"]))
        q += direita(y) * .018 * math.sin(T0 * fa) * act * -1
        for k, pe in st["pes"].items():   # o quadril nunca estica a perna além do alcance
            if pe[4]:
                hj = q + direita(y) * (2 * P if k == "D" else -2 * P); dd = Vector((pe[0].x - hj.x, pe[0].y - hj.y)).length
                q.z = min(q.z, pe[2] + math.sqrt(max(.01, (PERNA * .9993) ** 2 - dd * dd)))
        D, info = {}, {}
        for k, sx in (("D", 1), ("E", -1)):
            hj = q + direita(y) * sx * 2 * P; jo, pt, Rc, Rk = s._perna(hj, st["pes"][k])
            D[f"coxa_{k}"] = T(hj) @ Rc.to_4x4() @ T((-2*sx*P, 0, -12*P)); D[f"canela_{k}"] = T(jo) @ Rk.to_4x4() @ T((-2*sx*P, 0, -6*P)); info[k] = (st["pes"][k][4], st["pes"][k][2])
        giro = .12 * math.cos(T0 * fa) * act; tp, ty = s._camada(f, "tronco", (st["lean"], giro))
        Rt = R(y + ty, 4, "Z") @ R(-tp, 4, "X"); D["tronco"] = T(q) @ Rt @ T((0, 0, -12*P))
        pesc = D["tronco"] @ Vector((0, 0, (24 + .06 * resp) * P)); hp, hy = s._camada(f, "cabeca", (.03 * math.cos(2 * T0 * fa) * act + .012 * resp, 0))
        hy += y; hp -= tp * .15
        for a, b, al in s.olh:
            if a <= f <= b + 8:
                w = suave((f - a) / 9) * suave((b + 8 - f) / 8); al = al.matrix_world.translation if hasattr(al, "matrix_world") else Vector(al); v = al - (pesc + Vector((0, 0, 4 * P)))
                dy = (math.atan2(-v.x, v.y) - y + math.pi) % T0 - math.pi; hy = lerp(hy, y + max(-1.2, min(1.2, dy)), w); hp = lerp(hp, max(-.8, min(.8, math.atan2(v.z, v.xy.length))), w)
        for a, b, _ in s.fal:
            if a <= f <= b: w = suave((f - a) / 6) * suave((b - f) / 6); hp += .07 * w * math.sin(f * .55); hy += .05 * w * math.sin(f * .31)
        D["cabeca"] = T(pesc) @ R(hy, 4, "Z") @ R(hp, 4, "X") @ T((0, 0, -24*P))
        for k, sx, fs in (("D", 1, 0), ("E", -1, .5)):
            sw = -math.cos(T0 * (fa + fs) - .15) * e["braco"] * act; n = (sw + .03 * resp + st["ar"] * .5, .06 + .02 * resp + st["ar"] * .9, .10 + e["cotovelo"] * act * (1 + .3 * sw) + st["ar"] * .4)
            bp, ba, bc = s._camada(f, k, n); om = D["tronco"] @ Vector((6 * sx * P, 0, 22 * P)); Rb = Rt @ R(-sx * ba, 4, "Y") @ R(bp, 4, "X")
            D[f"braco_{k}"] = T(om) @ Rb @ T((-6*sx*P, 0, -22*P)); co = om + Rb.to_3x3() @ Vector((0, 0, -4 * P)); D[f"antebraco_{k}"] = T(co) @ Rb @ R(bc, 4, "X") @ T((-6*sx*P, 0, -18*P))
        ca = .10 + .16 * st["v"] ** .8 + .05 * act * math.sin(2 * T0 * fa) + .025 * resp + st["ar"] * .5
        D["capa"] = D["tronco"] @ T((0, -2.4*P, 24*P)) @ R(-ca, 4, "X") @ T((0, 2.4*P, -24*P))
        return D, info
    def gravar(s, ini, fim):
        s.fase0 = s.rnd.uniform(0, 6); pb = s.arm.pose.bones; ant = {}
        for b in pb: b.rotation_mode = "QUATERNION"
        dados = {k: [] for k in OSSOS}
        for f in range(ini, fim + 1):
            D, s.info[f] = s.pose(f)
            for k, m in D.items():
                l, r, _ = (s.repouso[k].inverted() @ m @ s.repouso[k]).decompose()
                if k in ant and ant[k].dot(r) < 0: r.negate()
                ant[k] = r.copy(); dados[k].append((*l, *r))
        q = np.arange(ini, fim + 1, dtype=np.float32)
        for b in pb: b.keyframe_insert("location", frame=ini); b.keyframe_insert("rotation_quaternion", frame=ini)
        ad = s.arm.animation_data; bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
        def enche(fc, vs):
            fc.keyframe_points.add(len(vs) - len(fc.keyframe_points)); fc.keyframe_points.foreach_set("co", np.column_stack((q, np.array(vs, np.float32))).ravel())
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
            fc.update()
        for fc in bag.fcurves:
            k = fc.data_path.split('"')[1]; enche(fc, [v[fc.array_index + (3 if "quat" in fc.data_path else 0)] for v in dados[k]])
        s._gravar_rosto(ini, fim, q, enche)
    def _gravar_rosto(s, ini, fim, q, enche):
        N = fim - ini + 1; v = {k: np.zeros(N) for k in ("piscar", "boca", "sorriso", "sobrancelha", "olhar_x", "raiva")}
        f = ini + s.rnd.randint(15, 50)
        while f < fim:
            for o, x in ((-2, .5), (-1, 1), (0, 1), (1, .5)):
                if 0 <= f + o - ini < N: v["piscar"][f + o - ini] = x
            f += s.rnd.randint(45, 110)
        for a, b, ks in s.exp:
            for k, x in ks.items():
                for i in range(max(a, ini), min(b, fim) + 1): v[k][i - ini] = lerp(v[k][i - ini], x, suave((i - a) / 4) * suave((b - i) / 5))
        for a, b, env in s.fal:
            for i in range(max(a, ini), min(b, fim) + 1):
                x = env[min(i - a, len(env) - 1)] if env is not None else max(0, .5 + .5 * math.sin(i * 1.9) * math.sin(i * .7 + 1)); v["boca"][i - ini] = x * suave((b - i) / 2)
        kb = s.rosto.data.shape_keys
        for k in v: kb.key_blocks[k].keyframe_insert("value", frame=ini)
        ad = kb.animation_data
        for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves: enche(fc, v[fc.data_path.split('"')[1]])

def verificar(ator, ini, fim, tolerancia=.004):
    """Mede no Blender (pose avaliada, não na matemática) deslize da sola, afundamento e saltos. Lança erro se reprovar."""
    log = []; s = bpy.context.scene; ant, pior, fundo, salto, alto = {}, (0, 0), (0, 0), (0, 0), (0, 0); trocas = {g["a"] for g in ator.seg if g["tipo"] == "pose"}
    inv = {k: ator.repouso[k].inverted() for k in OSSOS}; pa = {}
    for f in range(ini, fim + 1):
        s.frame_set(f); pb = ator.arm.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones
        for k, sx in (("D", 1), ("E", -1)):
            M = pb[f"canela_{k}"].matrix @ inv[f"canela_{k}"]; c = {(a, b): M @ Vector(((2*sx + 2*a) * P, 2*b * P, 0)) for a in (1, -1) for b in (1, -1)}
            ap, z = ator.info[f][k]; mz = min(v.z for v in c.values()); fundo = min(fundo, (mz - z, f)) if ap else fundo
            if ap: alto = max(alto, (mz - z, f))
            canto = min(c, key=lambda q: c[q].z)
            if ap and ant.get(k) and f not in trocas:   # o canto que tocava o chão não pode ter andado
                q0, c0 = ant[k]
                if c[q0].z - mz < .002: log += [(round((c[q0].xy - c0[q0].xy).length, 4), "desliza", k, f)]; pior = max(pior, ((c[q0].xy - c0[q0].xy).length, f))
            if ap: log += [(round(z - mz, 4), "fundo", k, f)]
            ant[k] = (canto, c) if ap else None
            h = pb["cabeca"].matrix.translation.copy()
        if "h" in pa and f not in trocas: salto = max(salto, ((h - pa["h"]).length, f))
        pa["h"] = h
    if "-v" in __import__("sys").argv: print(sorted(log, reverse=True)[:12])
    ok = pior[0] <= tolerancia and fundo[0] >= -tolerancia and alto[0] <= tolerancia and salto[0] < .45
    print(f"VERIFICA {ator.nome}: {'APROVADO' if ok else 'REPROVADO'} | deslize máx {pior[0]:.4f} (q{pior[1]}) | afunda {fundo[0]:.4f} (q{fundo[1]}) | flutua {alto[0]:.4f} (q{alto[1]}) | maior passo da cabeça {salto[0]:.3f} (q{salto[1]})", flush=True)
    if not ok: raise SystemExit(3)
