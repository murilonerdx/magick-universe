"""Prova do rig: anda em curva, corre, para, pula em bloco, anda furtivo; mede deslize. blender -b -P cenas/teste_rig.py [-- PASTA q1 q2 ...]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))
import bpy, magia as m, blocos, ator
a = m.argumentos(); Q = 440; s = m.nova_cena(Q, largura=960, altura=540)
w = blocos.Mundo(); w.terreno(12, lambda x, y: 0); w.caixa((-9, 6, 0), (-4, 9, 0), "tijolo"); w.construir(); blocos.ceu(forca=1.2)
pe = ator.pele((.40, .22, .58), (.42, .16, .12), (.93, .72, .58), (.25, .20, .34), (.33, .22, .16), (.92, .72, .32))
l = ator.Ator("Luma", pe, chapeu=(.10, .03, .20), capa=(.13, .03, .22), chao=w.topo).em(-6, -4, -90)
f = l.andar(10, [(-3, -4), (0, -2.5), (2, 0)]); f = l.andar(f + 8, [(3.6, 3), (1, 5.5), (-2.2, 5.6)], "correr")
f = l.pular(f + 8, (-4.6, 6.6)); l.gesto(f + 4, f + 40, "conjurar"); f = l.andar(f + 44, [(-6, 7), (-7.6, 7.4)], "furtivo"); print("fim", f)
l.falar(20, 60); l.gravar(1, Q)
ator.verificar(l, 1, Q)
if a:
    m.luz("sol", "SUN", (5, -6, 7), 3.5, (1, .85, .7), (0, 0, 0), 2)
    s.render.engine, s.cycles.samples, s.cycles.max_bounces = "CYCLES", 10, 2; s.cycles.use_denoising = True; s.render.resolution_percentage = 50
    for q in map(int, a[1:]):
        s.frame_set(q); h = l.arm.pose.bones["tronco"].matrix.translation; c = m.camera({1: (h.x + 2.6, h.y + 2.4, h.z + .9)}, (h.x, h.y, h.z + .05), 40); s.render.filepath = str(pathlib.Path(a[0]).resolve() / f"rig_{q:04d}.png"); bpy.ops.render.render(write_still=True)
