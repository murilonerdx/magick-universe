"""Mundo de blocos: texturas 16x16 ORIGINAIS geradas por código, malha só com faces visíveis, névoa e céu por shader."""
import math, random
import bpy, numpy as np
from mathutils import Vector, noise

# ---------- texturas ----------
def _ruido(cor, var, sem, n=16):
    r = np.random.default_rng(sem)
    k = r.choice([-1, -.45, 0, .45, 1], (n, n), p=[.12, .24, .3, .24, .1])[..., None]
    return np.clip(np.array(cor)[None, None] * (1 + var * k), 0, 1)

def _tijolo(cor, junta, sem):
    a = _ruido(cor, .13, sem)
    for y in range(16):
        for x in range(16):
            if y % 8 == 0 or (x + (8 if (y // 8) % 2 else 0)) % 16 == 0: a[y, x] = np.array(junta)
    return a

def texturas():
    """Arrays RGB (linha 0 = topo). Cores em sRGB."""
    t = {}
    r = np.random.default_rng(1)
    t["grama_topo"] = _ruido((.36, .60, .30), .16, 1)
    t["terra"] = _ruido((.47, .33, .22), .20, 2)
    g = _ruido((.47, .33, .22), .20, 2); topo = _ruido((.36, .60, .30), .16, 3)
    for x in range(16): h = int(r.integers(3, 6)); g[:h, x] = topo[:h, x]
    t["grama_lado"] = g
    t["pedra"] = _ruido((.47, .48, .53), .13, 4)
    t["tijolo"] = _tijolo((.50, .50, .57), (.30, .30, .37), 5)
    m = _tijolo((.50, .50, .57), (.30, .30, .37), 5); v = _ruido((.30, .48, .28), .2, 6); k = r.random((16, 16)) < .35; m[k] = v[k]
    t["musgo"] = m
    p = _ruido((.62, .45, .28), .07, 7); p[::4] *= .68; p[1:4, 5] *= .7; p[9:12, 11] *= .7
    t["tabua"] = p
    c = _ruido((.36, .25, .21), .08, 8); c[:, ::3] *= .75; c[:, 7] *= .8
    t["tronco"] = c
    yy, xx = np.mgrid[:16, :16]; d = np.maximum(abs(xx - 7.5), abs(yy - 7.5))
    o = _ruido((.66, .50, .33), .06, 9); o[(d.astype(int) % 2) == 1] *= .8; o[d > 7] = (.33, .23, .19)
    t["tronco_topo"] = o
    t["folha_rosa"] = _ruido((.88, .50, .68), .22, 10)
    t["folha_verde"] = _ruido((.24, .47, .32), .28, 11)
    t["trilha"] = _ruido((.62, .53, .38), .12, 12)
    t["telha"] = _ruido((.35, .25, .50), .12, 13); t["telha"][::4] *= .65
    t["reboco"] = _ruido((.83, .77, .67), .05, 14)
    j = np.ones((16, 16, 3)) * (1, .72, .30); j[[0, 7, 8, 15]] = (.32, .21, .13); j[:, [0, 7, 8, 15]] = (.32, .21, .13)
    t["janela"] = j
    l = _ruido((1, .75, .35), .10, 15); l[[0, 15]] = .16; l[:, [0, 15]] = .16
    t["lanterna"] = l
    t["cristal"] = _ruido((.30, .85, 1), .22, 16)
    q = _ruido((.24, .20, .34), .22, 17); t["obsidiana"] = q
    e = _ruido((.47, .48, .53), .13, 4)
    for x, y in ((3, 3), (4, 3), (4, 4), (10, 6), (11, 6), (11, 7), (6, 11), (7, 11), (7, 12), (13, 13)): e[y, x] = (.35, .95, 1)
    t["minerio"] = e
    return t

# bloco -> (topo, lado, base)
BLOCOS = {"grama": ("grama_topo", "grama_lado", "terra"), "tronco": ("tronco_topo", "tronco", "tronco_topo"),
          "janela": ("tabua", "janela", "tabua")}
BRILHO = {"janela": 3.0, "lanterna": 4.0, "cristal": 2.5}
NEVOA = {"cor": (.33, .20, .34), "inicio": 26., "fim": 120., "max": .85}

def imagem(nome, arr, alpha=None):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(nome, w, h, alpha=alpha is not None)
    px = np.ones((h, w, 4), np.float32); px[..., :3] = arr
    if alpha is not None: px[..., 3] = alpha
    im.pixels.foreach_set(px[::-1].ravel()); im.pack()
    return im

def _grupo_nevoa():
    """Névoa por distância no próprio shader: quase de graça, ao contrário de volume."""
    if g := bpy.data.node_groups.get("Nevoa"): return g
    g = bpy.data.node_groups.new("Nevoa", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    i, o, c, m, e, x, lp, mu = (n.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeCameraData", "ShaderNodeMapRange",
        "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeLightPath", "ShaderNodeMath"))
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = NEVOA["inicio"], NEVOA["fim"]
    m.inputs["To Max"].default_value = NEVOA["max"]
    e.inputs["Color"].default_value = (*NEVOA["cor"], 1)
    mu.operation = "MULTIPLY"
    l.new(c.outputs["View Distance"], m.inputs["Value"])
    l.new(m.outputs["Result"], mu.inputs[0]); l.new(lp.outputs["Is Camera Ray"], mu.inputs[1])
    l.new(mu.outputs[0], x.inputs[0]); l.new(i.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    return g

def mat_pixel(nome, im, brilho=0., rug=.85, alpha=False, nevoa=True):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED"); out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    t = n.new("ShaderNodeTexImage"); t.image, t.interpolation = im, "Closest"
    l.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rug; p.inputs["Specular IOR Level"].default_value = .25
    if brilho:
        l.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = brilho
    if alpha: l.new(t.outputs["Alpha"], p.inputs["Alpha"])
    if nevoa:
        g = n.new("ShaderNodeGroup"); g.node_tree = _grupo_nevoa()
        l.new(p.outputs[0], g.inputs[0]); l.new(g.outputs[0], out.inputs["Surface"])
    return m

_cache = {}
def mat_bloco(tex):
    k = f"B_{tex}"
    if k not in bpy.data.materials:
        if not _cache: _cache.update(texturas())
        mat_pixel(k, imagem(k, _cache[tex]), BRILHO.get(tex, 0))
    return bpy.data.materials[k]

FACES = (((1,0,0),((1,0,0),(1,1,0),(1,1,1),(1,0,1))), ((-1,0,0),((0,1,0),(0,0,0),(0,0,1),(0,1,1))),
         ((0,1,0),((1,1,0),(0,1,0),(0,1,1),(1,1,1))), ((0,-1,0),((0,0,0),(1,0,0),(1,0,1),(0,0,1))),
         ((0,0,1),((0,0,1),(1,0,1),(1,1,1),(0,1,1))), ((0,0,-1),((0,1,0),(1,1,0),(1,0,0),(0,0,0))))

class Mundo:
    """Grade de blocos: o bloco (x,y,z) ocupa [x,x+1]x[y,y+1]x[z,z+1]."""
    def __init__(self): self.b = {}
    def por(self, x, y, z, tipo): self.b[(x, y, z)] = tipo
    def tirar(self, x, y, z): self.b.pop((x, y, z), None)
    def caixa(self, a, b, tipo, oca=False):
        for x in range(a[0], b[0] + 1):
            for y in range(a[1], b[1] + 1):
                for z in range(a[2], b[2] + 1):
                    if not oca or x in (a[0], b[0]) or y in (a[1], b[1]): self.por(x, y, z, tipo)
    def topo(self, x, y):
        """Altura do chão (face de cima) na posição do mundo; ignora folhas."""
        x, y = math.floor(x), math.floor(y)
        return max((z + 1 for (a, b, z), t in self._col().get((x, y), ()) if not t.startswith("folha")), default=0)
    def _col(self):
        if getattr(self, "_n", -1) != len(self.b):
            self._c, self._n = {}, len(self.b)
            for k, t in self.b.items(): self._c.setdefault(k[:2], []).append((k, t))
        return self._c
    def terreno(self, raio, altura, fundo=3):
        for x in range(-raio, raio):
            for y in range(-raio, raio):
                h = altura(x + .5, y + .5)
                if h is None: continue
                for z in range(h - fundo, h): self.por(x, y, z, "grama" if z == h - 1 else "terra" if z > h - 4 else "pedra")
    def arvore(self, x, y, folha="folha_rosa", alt=5, sem=0):
        r = random.Random(sem * 991 + x * 31 + y); z0 = self.topo(x, y)
        for dz in range(-2, 3):
            R = (2.4, 3.1, 3.0, 2.3, 1.3)[dz + 2]
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    if math.hypot(dx, dy) <= R - r.random() * .7: self.b.setdefault((x + dx, y + dy, z0 + alt + dz), folha)
        for z in range(z0, z0 + alt): self.por(x, y, z, "tronco")
    def casa(self, x, y, l=6, p=5, h=4):
        z = self.topo(x + l // 2, y + p // 2)
        self.caixa((x, y, z - 3), (x + l, y + p, z - 1), "tijolo")
        for zz in range(z, z + h):
            for xx in range(x, x + l + 1):
                for yy in range(y, y + p + 1): self.tirar(xx, yy, zz)
        self.caixa((x, y, z), (x + l, y + p, z + h - 1), "reboco", True)
        for a in (x, x + l):
            for b in (y, y + p): self.caixa((a, b, z), (a, b, z + h - 1), "tronco")
        for a in (y, y + p):
            for xx in (x + 1, x + l - 1): self.por(xx, a, z + 1, "janela"); self.por(xx, a, z + 2, "janela")
        for a in (x, x + l): self.por(a, y + p // 2, z + 1, "janela"); self.por(a, y + p // 2, z + 2, "janela")
        self.caixa((x + l // 2, y, z), (x + l // 2, y, z + 1), "tabua")
        for i in range((p + 4) // 2):  # telhado de duas águas
            self.caixa((x - 1, y - 1 + i, z + h + i), (x + l + 1, y - 1 + i, z + h + i), "telha")
            self.caixa((x - 1, y + p + 1 - i, z + h + i), (x + l + 1, y + p + 1 - i, z + h + i), "telha")
            if y + i <= y + p - i:
                for a in (x, x + l): self.caixa((a, y + i, z + h + i), (a, y + p - i, z + h + i), "tabua")
    def ilha(self, cx, cy, cz, r, sem=0):
        for x in range(-r, r + 1):
            for y in range(-r, r + 1):
                d = math.hypot(x, y) + noise.noise(Vector((x * .3, y * .3, sem))) * 2
                if d > r: continue
                f = int((r - d) * 1.3 + abs(noise.noise(Vector((x * .5, y * .5, sem + 9)))) * 5) + 1
                for z in range(-f, 1): self.por(cx + x, cy + y, cz + z, "grama" if z == 0 else "terra" if z > -3 else ("minerio" if (x*7+y*13+z*5) % 23 == 0 else "pedra"))
    def construir(self, nome="ENV_mundo"):
        vs, fs, ms, nomes = [], [], [], {}
        for (x, y, z), t in self.b.items():
            tx = BLOCOS.get(t, (t, t, t))
            for i, (d, q) in enumerate(FACES):
                if (x + d[0], y + d[1], z + d[2]) in self.b: continue
                k = len(vs); vs += [(x + a, y + b, z + c) for a, b, c in q]
                fs.append((k, k + 1, k + 2, k + 3)); ms.append(nomes.setdefault(tx[0 if i == 4 else 2 if i == 5 else 1], len(nomes)))
        me = bpy.data.meshes.new(nome); me.from_pydata(vs, [], fs)
        for n in nomes: me.materials.append(mat_bloco(n))
        me.polygons.foreach_set("material_index", ms)
        me.uv_layers.new(name="UV").uv.foreach_set("vector", np.tile(np.array([0,0,1,0,1,1,0,1], np.float32), len(fs)))
        o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
        return o

def cubo(nome, tex, tam=1.):
    """Bloco solto (origem no centro), para blocos levitando ou explodindo."""
    k = f"cubo_{tex}_{tam}"
    if not (me := bpy.data.meshes.get(k)):
        me = bpy.data.meshes.new(k); vs, fs, mi = [], [], []; tx = BLOCOS.get(tex, (tex,) * 3); us = list(dict.fromkeys(tx))
        for i, (_, q) in enumerate(FACES):
            fs.append(tuple(range(len(vs), len(vs) + 4))); vs += [tuple((c - .5) * tam for c in v) for v in q]; mi.append(us.index(tx[0 if i == 4 else 2 if i == 5 else 1]))
        me.from_pydata(vs, [], fs)
        for u in us: me.materials.append(mat_bloco(u))
        me.polygons.foreach_set("material_index", mi)
        me.uv_layers.new(name="UV").uv.foreach_set("vector", np.tile(np.array([0,0,1,0,1,1,0,1], np.float32), 6))
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    return o

def ceu(cores=((.0, (.95, .42, .22)), (.10, (.72, .26, .36)), (.30, (.20, .13, .38)), (.75, (.03, .035, .13))), forca=.75, estrelas=1.2):
    """Céu em degradê com estrelas quadradas."""
    w = bpy.context.scene.world; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    N = lambda k, **p: (lambda x: ([setattr(x, a, b) for a, b in p.items()], x)[1])(n.new(k))
    co, sep, rp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    while len(e) < len(cores): e.new(.5)
    for el, (p, c) in zip(e, cores): el.position, el.color = p, (*c, 1)
    l.new(co.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs["Z"], rp.inputs[0])
    sn = N("ShaderNodeVectorMath", operation="SNAP"); sn.inputs[1].default_value = (.006,) * 3
    wn = N("ShaderNodeTexWhiteNoise"); gt = N("ShaderNodeMath", operation="GREATER_THAN"); gt.inputs[1].default_value = .9985
    mr = N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .12, .5
    mu = N("ShaderNodeMath", operation="MULTIPLY"); mu2 = N("ShaderNodeMath", operation="MULTIPLY"); mu2.inputs[1].default_value = estrelas
    ad = N("ShaderNodeMix", data_type="RGBA", blend_type="ADD"); ad.inputs[0].default_value = 1
    bg, out = N("ShaderNodeBackground"), N("ShaderNodeOutputWorld"); bg.inputs["Strength"].default_value = forca
    l.new(co.outputs["Generated"], sn.inputs[0]); l.new(sn.outputs[0], wn.inputs["Vector"]); l.new(wn.outputs["Value"], gt.inputs[0])
    l.new(sep.outputs["Z"], mr.inputs["Value"]); l.new(gt.outputs[0], mu.inputs[0]); l.new(mr.outputs[0], mu.inputs[1]); l.new(mu.outputs[0], mu2.inputs[0])
    l.new(rp.outputs[0], ad.inputs[6]); l.new(mu2.outputs[0], ad.inputs[7]); l.new(ad.outputs[2], bg.inputs["Color"]); l.new(bg.outputs[0], out.inputs[0])

def nuvens(n=16, z=34, raio=80, sem=4):
    r = random.Random(sem); m = bpy.data.materials.new("M_nuvem"); m.use_nodes = True
    p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (.9, .75, .85, 1); p.inputs["Emission Color"].default_value = (.75, .33, .42, 1); p.inputs["Emission Strength"].default_value = .22
    for i in range(n):
        cx, cy = r.uniform(-raio, raio), r.uniform(-raio, raio)
        for _ in range(r.randint(2, 5)):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + r.randint(-6, 6), cy + r.randint(-4, 4), z + r.randint(0, 1)))
            o = bpy.context.object; o.name = "ENV_nuvem"; o.scale = (r.randint(6, 14), r.randint(4, 9), 1.5); o.data.materials.append(m)

def portal(nome, larg=3, alt=4.5, cor=(.5, .1, 1), quadros=100):
    """Superfície de portal: redemoinho pixelado animado no shader."""
    me = bpy.data.meshes.new(nome); x, z = larg / 2, alt
    me.from_pydata([(-x, 0, 0), (x, 0, 0), (x, 0, z), (-x, 0, z)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UV").uv.foreach_set("vector", [0, 0, 1, 0, 1, 1, 0, 1])
    m = bpy.data.materials.new("M_portal"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    uv, sn, no, rp, em, out = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeVectorMath", "ShaderNodeTexNoise", "ShaderNodeValToRGB", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    sn.operation = "SNAP"; sn.inputs[1].default_value = (1 / 16 / larg * 1.5, 1 / 16 / alt * 1.5, 1)
    no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 4; no.inputs["Distortion"].default_value = 2.5
    e = rp.color_ramp.elements; e[0].position, e[0].color = .35, (*(c * .06 for c in cor), 1); e[1].position, e[1].color = .72, (.80, .32, 1, 1)
    k = e.new(.55); k.color = (*cor, 1); em.inputs["Strength"].default_value = 1.15
    l.new(uv.outputs["UV"], sn.inputs[0]); l.new(sn.outputs[0], no.inputs["Vector"]); l.new(no.outputs["Fac"], rp.inputs[0]); l.new(rp.outputs[0], em.inputs[0]); l.new(em.outputs[0], out.inputs[0])
    w = no.inputs["W"]
    for f, v in ((1, 0), (quadros, quadros / 24 * .45)): w.default_value = v; w.keyframe_insert("default_value", frame=f)
    me.materials.append(m); o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    return o
