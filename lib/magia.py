"""Blocos reutilizáveis para as cenas da série (Blender 5.2, headless)."""
import math, random, sys
import bpy
from mathutils import Vector

def argumentos():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

def nova_cena(quadros=72, fps=24, largura=1280, altura=720):
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.render.fps = 1, quadros, fps
    s.render.resolution_x, s.render.resolution_y = largura, altura
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("Mundo")
    return s

def ceu(hdri=None, forca=0.3, tinta=(0.02, 0.035, 0.09)):
    w = bpy.context.scene.world
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    bg, out = n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld")
    bg.inputs["Strength"].default_value = forca
    bg.inputs["Color"].default_value = (*tinta, 1)
    if hdri:
        t = n.new("ShaderNodeTexEnvironment")
        t.image = bpy.data.images.load(str(hdri))
        l.new(t.outputs["Color"], bg.inputs["Color"])
    l.new(bg.outputs[0], out.inputs["Surface"])

def material(nome, cor, rugosidade=0.7, metal=0.0, emissao=None, forca=0.0, relevo=0.0, escala=6):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*cor, 1)
    p.inputs["Roughness"].default_value = rugosidade
    p.inputs["Metallic"].default_value = metal
    if emissao:
        p.inputs["Emission Color"].default_value = (*emissao, 1)
        p.inputs["Emission Strength"].default_value = forca
    if relevo:
        co, t, b = (n.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        t.inputs["Scale"].default_value = escala
        t.inputs["Detail"].default_value = 10
        b.inputs["Strength"].default_value = relevo
        l.new(co.outputs["Object"], t.inputs["Vector"])
        l.new(t.outputs["Fac"], b.inputs["Height"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    return m

def brilho(forca=0.6, limiar=1.2, tamanho=0.6):
    """Bloom no compositor (vale para Cycles e EEVEE; o bloom do EEVEE não existe mais)."""
    s = bpy.context.scene
    g = bpy.data.node_groups.new("Brilho", "CompositorNodeTree")
    s.compositing_node_group = g
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl, gl, out = g.nodes.new("CompositorNodeRLayers"), g.nodes.new("CompositorNodeGlare"), g.nodes.new("NodeGroupOutput")
    gl.inputs["Type"].default_value = "Bloom"
    for k, v in (("Threshold", limiar), ("Strength", forca), ("Size", tamanho)):
        gl.inputs[k].default_value = v
    g.links.new(rl.outputs["Image"], gl.inputs["Image"])
    g.links.new(gl.outputs["Image"], out.inputs[0])

def curva(nome, pontos, espessura, mat, ciclica=False):
    c = bpy.data.curves.new(nome, "CURVE")
    c.dimensions, c.bevel_depth = "3D", espessura
    s = c.splines.new("POLY")
    s.points.add(len(pontos) - 1)
    for p, co in zip(s.points, pontos):
        p.co = (*co, 1)
    s.use_cyclic_u = ciclica
    c.materials.append(mat)
    o = bpy.data.objects.new(nome, c)
    bpy.context.scene.collection.objects.link(o)
    return o

def animar(obj, caminho, chaves, interp="BEZIER", indice=-1):
    """chaves: {quadro: valor}"""
    for f, v in chaves.items():
        bloco, _, prop = caminho.rpartition(".")
        alvo = obj.path_resolve(bloco) if bloco else obj
        setattr(alvo, prop, v) if indice < 0 else getattr(alvo, prop).__setitem__(indice, v)
        obj.keyframe_insert(caminho, index=indice, frame=f)
    ad = obj.animation_data
    for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
        if fc.data_path == caminho:
            for k in fc.keyframe_points:
                k.interpolation = interp

def runa(rnd, tam):
    """Glifo original: haste + 2 a 3 traços."""
    h = [[(0, -tam, 0), (0, tam, 0)]]
    for _ in range(rnd.randint(2, 3)):
        a, b = rnd.uniform(-.8, .8), rnd.uniform(-.8, .8)
        h.append([(0, a * tam, 0), (rnd.choice((-1, 1)) * tam * .7, b * tam, 0)])
    return h

def circulo_magico(raio, mat, quadros, semente=7, n_runas=16):
    """Círculo de invocação: três camadas girando em sentidos opostos. Devolve o empty raiz."""
    rnd = random.Random(semente)
    raiz = bpy.data.objects.new("FX_circulo", None)
    bpy.context.scene.collection.objects.link(raiz)
    anel = lambda r, n=96: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0) for i in range(n)]
    ext, meio, inte = [], [], []
    for r in (1, .8):
        ext.append(curva("FX_anel", anel(raio * r), .012 * raio / 2, mat, True))
    for i in range(n_runas):
        a = 2 * math.pi * i / n_runas
        for traco in runa(rnd, raio * .06):
            o = curva("FX_runa", traco, .008 * raio / 2, mat)
            o.location, o.rotation_euler.z = (.9 * raio * math.cos(a), .9 * raio * math.sin(a), 0), a - math.pi / 2
            ext.append(o)
    for desl in (0, math.pi / 4):
        meio.append(curva("FX_quadrado", [(.78 * raio * math.cos(desl + i * math.pi / 2), .78 * raio * math.sin(desl + i * math.pi / 2), 0) for i in range(4)], .008 * raio / 2, mat, True))
    inte.append(curva("FX_anel", anel(raio * .42), .01 * raio / 2, mat, True))
    for desl in (0, math.pi):
        inte.append(curva("FX_triangulo", [(.42 * raio * math.cos(desl + i * 2 * math.pi / 3), .42 * raio * math.sin(desl + i * 2 * math.pi / 3), 0) for i in range(3)], .008 * raio / 2, mat, True))
    for objs, voltas in ((ext, .12), (meio, -.2), (inte, .35)):
        e = bpy.data.objects.new("FX_giro", None)
        bpy.context.scene.collection.objects.link(e)
        e.parent = raiz
        for o in objs:
            o.parent = e
        animar(e, "rotation_euler", {1: 0, quadros: voltas * 2 * math.pi}, "LINEAR", 2)
    return raiz

def fagulhas(n, mat, quadros, raio=1.6, altura=4, tam=.018, semente=3):
    """Fagulhas subindo em espiral; determinístico, sem simulação para gravar."""
    rnd = random.Random(semente)
    me = bpy.data.meshes.new("FX_fagulha")
    t = tam
    me.from_pydata([(t,0,0),(-t,0,0),(0,t,0),(0,-t,0),(0,0,t*2),(0,0,-t*2)], [],
                   [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    me.materials.append(mat)
    for _ in range(n):
        o = bpy.data.objects.new("FX_fagulha", me)
        bpy.context.scene.collection.objects.link(o)
        fase, ang, r0, v = rnd.random(), rnd.uniform(0, 6.283), raio * rnd.uniform(.35, 1), rnd.uniform(.5, 1.1)
        for f in range(1, quadros + 5, 4):
            u = (fase + v * f / quadros) % 1
            r = r0 * (1 - .65 * u)
            o.location = (r * math.cos(ang + 5 * u), r * math.sin(ang + 5 * u), u * altura)
            o.scale = (math.sin(math.pi * u) ** .5 * rnd.uniform(.6, 1.2),) * 3
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)

def luz(nome, tipo, pos, energia, cor, alvo=None, tamanho=1):
    d = bpy.data.lights.new(nome, tipo)
    d.energy, d.color = energia, cor
    if tipo == "AREA": d.size = tamanho
    elif tipo == "SUN": d.angle = math.radians(tamanho)
    else: d.shadow_soft_size = tamanho
    o = bpy.data.objects.new(nome, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    if alvo is not None:
        o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o

def camera(chaves, alvo, lente=35, fstop=None, foco=None):
    """chaves: {quadro: posição}; a câmera sempre mira `alvo`."""
    s = bpy.context.scene
    d = bpy.data.cameras.new("CAM_principal")
    d.lens = lente
    c, t = bpy.data.objects.new("CAM_principal", d), bpy.data.objects.new("CAM_alvo", None)
    for o in (c, t): s.collection.objects.link(o)
    t.location = alvo
    k = c.constraints.new("TRACK_TO")
    k.target, k.track_axis, k.up_axis = t, "TRACK_NEGATIVE_Z", "UP_Y"
    animar(c, "location", chaves)
    if fstop:
        d.dof.use_dof, d.dof.aperture_fstop, d.dof.focus_object = True, fstop, foco or t
    s.camera = c
    return c

def renderizar(pasta, motor="BLENDER_EEVEE", amostras=32, escala=100, quadros=None):
    """Grava PNGs. Quadros já existentes são pulados: dá para retomar e paralelizar."""
    s = bpy.context.scene
    r = s.render
    r.engine, r.resolution_percentage = motor, escala
    if motor == "CYCLES":
        s.cycles.samples, s.cycles.use_denoising = amostras, True
        s.cycles.max_bounces = 6
    else:
        s.eevee.taa_render_samples = amostras
    r.image_settings.media_type, r.image_settings.file_format = "IMAGE", "PNG"
    r.use_overwrite, r.use_placeholder = False, True
    r.filepath = f"{pasta}/q_"
    if quadros:
        s.frame_start, s.frame_end = quadros
    bpy.ops.render.render(animation=True)
