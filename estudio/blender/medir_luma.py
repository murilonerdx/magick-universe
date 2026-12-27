# Mede a cena da Luma sem renderizar: deslize do pé de apoio, altura da sola e maior passo dos ossos por quadro.
# uso: FAIXA=0-204 blender -b assets/baixados/ellie/arq.blend -P estudio/blender/medir_luma.py -- /tmp/x 1
# Medidas em metros. Para ir mais rápido, rode faixas em paralelo: 0-38, 37-72, 74-140, 139-204.
import os
os.environ['SO_MEDIR']='1'; __file__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cena_luma.py'); exec(open(__file__).read())
ob=bpy.data.objects['GEO-ellie_boots']; pr=None; pior=(0,);fundo=(9,);alto=(-9,);salto=(0,); pq=None; ossos=('DEF-Head','DEF-Wrist.L','DEF-Wrist.R','DEF-Knee1.L','DEF-Knee1.R','DEF-Foot.L','DEF-Foot.R'); mx={}
for o in bpy.data.objects:
    if o.type=='MESH' and o.name!='GEO-ellie_boots' and not o.name.startswith('LTC'): o.hide_viewport=True
qa,qb=map(int,os.environ['FAIXA'].split('-'))
for q in range(qa,qb):
    atua(q); e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); W=e.matrix_world; V=[W@v.co for v in m.vertices]; z=min(v.z for v in V)
    if z<fundo[0]: fundo=(round(z,4),q)
    if z>alto[0]: alto=(round(z,4),q)
    if pr: # ponto mais baixo de cada pé: o que toca o chão nos dois quadros não pode andar
        for sd in(1,-1):
            I=[i for i in range(len(V)) if V[i].x*sd>0 and V[i].z<z+.0025 and pr[i].z<zp+.0025]
            if len(I)>6:
                k=min((V[i]-pr[i]).xy.length for i in I)
                if k>pior[0]: pior=(round(k,4),q,sd,len(I))
    pr=[v.copy() for v in V]; zp=z; e.to_mesh_clear()
    H=RIG.matrix_world; n={b:(H@P[b].head).copy() for b in ossos}
    if pq and q!=CORTE:
        for b in ossos: k=(n[b]-pq[b]).length; mx[b]=max(mx.get(b,(0,)),(round(k,3),q))
    pq=n
print('MED deslize',pior,'mais fundo',fundo,'mais alto',alto); print('MED maior passo por quadro',mx)
