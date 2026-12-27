# Cena da Luma no bosque rosado (ep. 1, planos 1.5 e 1.6): ela segue a melodia, a melodia para, ela estranha.
# uso: blender -b assets/baixados/ellie/arq.blend -P estudio/blender/cena_luma.py -- <pasta> <q0-q1|q,q> [escala] [amostras]
# Cada quadro é calculado só a partir do número dele: dá para renderizar em qualquer ordem e em partes.
import bpy,sys,os,math,random,time
from mathutils import Vector,Matrix,Euler,noise
A=sys.argv[sys.argv.index('--')+1:]; saida=A[0]; esc=float(A[2]) if len(A)>2 else .5; am=int(A[3]) if len(A)>3 else 16
qs=list(range(*(lambda a,b:(int(a),int(b)+1))(*A[1].split('-')))) if '-' in A[1] else [int(x) for x in A[1].split(',')]
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))+'/'; PH=RAIZ+'assets/baixados/polyhaven/'; s=bpy.context.scene; random.seed(11)
exec(open(RAIZ+'estudio/blender/luma.py').read())
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
if RIG.animation_data: RIG.animation_data.action=None
vestir(); P=RIG.pose.bones; B=RIG.data.bones; CORTE=74; FALA=98
cen=bpy.data.collections.new('bosque'); s.collection.children.link(cen)
# ---------- cenário
def malhas(a,f=lambda n:True):
    with bpy.data.libraries.load(PH+f'{a}/{a}.blend') as (de,pa): pa.objects=[n for n in de.objects if f(n)]
    return [o for o in pa.objects if o and o.type=='MESH']
def por(src,p,rz=0,e=1,inc=(0,0)): o=bpy.data.objects.new(src.name+'_i',src.data); cen.objects.link(o); o.location=p; o.rotation_euler=(inc[0],inc[1],rz); o.scale=(e,)*3; return o
cam_x=lambda y:.55*math.sin((y+1.2)*.42)*sv((y-.2)/2.5)      # trilha: reta onde ela anda, curva ao fundo
def alt(x,y): d=max(0,abs(x-cam_x(y))-.42); b=sv(d/2.4); return b*.42+(noise.noise(Vector((x*.8,y*.8,4)))*.20+noise.noise(Vector((x*2.6,y*2.6,1)))*.05)*min(1,d/.6)
g=malhas('forrest_ground_01',lambda n:n=='Plane')[0]; N=200; vs=[]; fs=[]
for j in range(N+1):
    for i in range(N+1): u=i/N*2-1; w=j/N; x=math.copysign(abs(u)**1.8,u)*12; y=-3.4+19*w**1.5; vs.append((x,y,alt(x,y)-.004))
for j in range(N):
    for i in range(N): k=j*(N+1)+i; fs.append((k,k+1,k+N+2,k+N+1))
me=bpy.data.meshes.new('chao'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new(name='UVMap')
for l in me.loops: v=vs[l.vertex_index]; uv.data[l.index].uv=(v[0]*.62,v[1]*.62)
gm=g.data.materials[0]; n,l=gm.node_tree.nodes,gm.node_tree.links; o=next(x for x in n if x.type=='TEX_IMAGE' and 'diff' in x.image.name).outputs[0]; ds=[k.to_socket for k in o.links]; mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(.40,.50,.26,1); l.new(o,mu.inputs[6]); [l.new(mu.outputs[2],z) for z in ds] # terra musgosa, não areia
me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.materials.append(g.data.materials[0]); cen.objects.link(bpy.data.objects.new('chao',me))
lod=lambda k:(lambda n:n.endswith(k))
def espalha(L,n,d0,d1,e0,e1,y0,y1,inc=.15,conc=1.5):
    for _ in range(n):
        y=random.uniform(y0,y1); x=cam_x(y)+random.choice((-1,1))*(d0+(d1-d0)*random.random()**conc)
        if y<-2.3 and abs(x)<1.0 and e1<1.2: continue
        por(random.choice(L),(x,y,alt(x,y)-.012),random.uniform(0,6.283),random.uniform(e0,e1),(random.uniform(-inc,inc),random.uniform(-inc,inc)))
sam=malhas('fern_02'); espalha(sam,150,.75,6,.5,1.0,-1.6,11)
espalha(malhas('grass_bermuda_01',lambda n:'geometry' not in n and 'dead' not in n),3800,.40,3.2,1.2,2.6,-3,6); espalha(malhas('shrub_sorrel_01'),2200,.36,2.6,1.5,3.0,-3,5)
espalha(malhas('celandine_01',lod('LOD0')),110,.5,3,.6,1.1,-1.6,7); espalha(malhas('weed_plant_02',lod('LOD1')),90,.46,2.5,.7,1.3,-1.6,5); espalha(malhas('periwinkle_plant',lod('LOD2')),60,.7,4,.7,1.2,-1.4,8)
espalha(malhas('nettle_plant',lod('LOD1')),160,.6,4,1.6,3.2,-1.5,8); espalha(malhas('shrub_02',lod('LOD1')),46,1.7,7,.6,1.1,.6,13,.05,1.1); espalha(malhas('fir_sapling'),16,1.9,7,.7,1.4,1.5,12,.04,1.1)
espalha(malhas('bark_debris_01',lod('LOD3')),60,0,.6,.10,.22,-1.6,6,.02)
ped=malhas('rock_moss_set_01')+malhas('rock_moss_set_02')
for x,y,e,i,rz in((-1.25,.3,.26,0,.4),(1.35,1.2,.34,3,1.2),(-1.9,2.6,.5,8,2),(1.1,-.6,.16,9,.3),(2.7,3.4,.6,1,1.1),(-.95,-.9,.13,10,.2),(-3.2,5,.8,4,.5),(1.8,5.6,.5,11,2.2)): por(ped[i%len(ped)],(x,y,alt(x,y)-.08*e*2),rz,e)
for a,x,y,rz,e in(('tree_stump_01',1.75,2.3,1,.9),('root_cluster_01',-2.3,1.5,.6,.55),('pine_roots',-.9,1.3,1.3,.7),('dead_tree_trunk',-2.6,4.2,.5,1.2)): por(malhas(a)[0],(x,y,alt(x,y)-.03),rz,e)
# árvores floridas: jacarandás com a folhagem puxada para o rosa da série
jac=malhas('jacaranda_tree',lambda n:n=='jacaranda_tree_LOD1')[0]
for m in jac.data.materials:
    if 'leaves' in m.name:
        n,l=m.node_tree.nodes,m.node_tree.links; o=next(x for x in n if x.type=='TEX_IMAGE' and 'diff' in x.image.name).outputs[0]; ds=[k.to_socket for k in o.links]
        bw=n.new('ShaderNodeRGBToBW'); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.50,.05,.20,1); r.color_ramp.elements[1].color=(1,.30,.52,1); r.color_ramp.elements[1].position=.26; l.new(r.outputs[0],ds[0]); [l.new(r.outputs[0],z) for z in ds]; l.new(o,bw.inputs[0]); l.new(bw.outputs[0],r.inputs[0])
for x,y,rz,e in((-3.0,3.2,.3,.30),(3.4,4.4,2.1,.34),(-4.6,7.4,4,.40),(1.6,8.6,1.2,.36),(5.8,8.2,3.3,.42),(-1.6,10.8,5.1,.42),(-7.5,10.5,2.6,.45),(4.0,12.5,.8,.46),(2.45,.4,5.6,.27)): por(jac,(x,y,alt(x,y)-.05),rz,e)
def nos(nome): m=bpy.data.materials.new(nome); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def brilho(nome,cor,f): m,n,l=nos(nome); n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*cor,1); e.inputs[1].default_value=f; l.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]); return m
def bola(nome,mat,k=16):
    v=[];f=[]
    for j in range(9):
        a=math.pi*j/8
        for i in range(k): v.append((math.sin(a)*math.cos(6.2832*i/k),math.sin(a)*math.sin(6.2832*i/k),math.cos(a)))
    for j in range(8):
        for i in range(k): f.append((j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i))
    d=bpy.data.meshes.new(nome); d.from_pydata(v,[],f); d.materials.append(mat); return bpy.data.objects.new(nome,d)
# névoa em camadas, com ruído para não ter borda
m,n,l=nos('nevoa'); n.clear(); tc=n.new('ShaderNodeTexCoord'); gr=n.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,1); ru=n.new('ShaderNodeTexNoise'); ru.inputs['Scale'].default_value=.55; oi=n.new('ShaderNodeObjectInfo'); em=n.new('ShaderNodeEmission'); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); m1=n.new('ShaderNodeMath'); m1.operation='MULTIPLY'; m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'
l.new(tc.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],gr.inputs[0]); l.new(tc.outputs['Object'],ru.inputs['Vector']); l.new(gr.outputs[1],m1.inputs[0]); l.new(ru.outputs[0],m1.inputs[1]); l.new(m1.outputs[0],m2.inputs[0]); l.new(oi.outputs['Alpha'],m2.inputs[1]); l.new(m2.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(oi.outputs['Color'],em.inputs[0]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
for x,y,z,a,h,cor,f in((0,14,2.5,34,11,(.80,.34,.42),1.7),(1,9.6,1.3,22,5.5,(.52,.22,.38),1.1),(-1,6.3,.9,16,3.6,(.34,.18,.36),.7),(.6,3.8,.5,12,2.2,(.24,.16,.32),.4)):
    d=bpy.data.meshes.new('nv'); d.from_pydata([(-a/2,0,-h/2),(a/2,0,-h/2),(a/2,0,h/2),(-a/2,0,h/2)],[],[(0,1,2,3)]); u=d.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; d.materials.append(m); o=bpy.data.objects.new('nv',d); cen.objects.link(o); o.location=(x,y,z); o.color=(*cor,f); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
def luz(t,p,al,en,cor,tam):
    d=bpy.data.lights.new('l',t); d.energy=en; d.color=cor; o=bpy.data.objects.new('l',d); cen.objects.link(o); o.location=p
    if t=='AREA': d.size=tam
    elif t=='SUN': d.angle=tam
    else: d.shadow_soft_size=tam
    if al is not None: o.rotation_euler=(Vector(al)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
luz('SUN',(3.5,9,3.4),(0,0,.6),7.5,(1,.60,.34),.03)                          # sol baixo atrás: contorno quente
contra=luz('AREA',(1.6,2.2,2.3),(0,0,1),150,(1,.62,.36),.5); copa=luz('AREA',(-1,-1,6.5),(0,6,3.6),950,(1,.62,.66),2.2); copa.data.specular_factor=0; copa.data.spread=math.radians(95); chave=luz('AREA',(1.7,-2.6,2.2),(0,-.4,.9),85,(1,.80,.62),.7); frio=luz('AREA',(-2.6,-1.8,1.5),(0,-.2,.8),38,(.50,.58,1),1.4)
w=s.world or bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes; n.clear(); tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.0; e[0].color=(1,.46,.36,1); e[1].position=.55; e[1].color=(.10,.10,.30,1); e.new(.18).color=(.42,.20,.36,1); b=n.new('ShaderNodeBackground'); b.inputs[1].default_value=1.25; L=w.node_tree.links; L.new(tc.outputs['Generated'],sx.inputs[0]); L.new(sx.outputs[2],r.inputs[0]); L.new(r.outputs[0],b.inputs[0]); L.new(b.outputs[0],n.new('ShaderNodeOutputWorld').inputs[0])
# notas de luz, vaga-lumes e pétalas
nota=bola('nota',brilho('ciano',(.01,.42,1),7)); notas=[por(nota,(0,0,-9),0,.012) for _ in range(3)]; ln=[luz('POINT',(0,0,-9),None,0,(.15,.75,1),.03) for _ in range(3)]; resp=luz('AREA',(-1.4,-1.6,.75),(0,-1.9,1.1),0,(.15,.75,1),.5)
va=bola('va',brilho('vaga',(1,.62,.2),16),8); vag=[(por(va,(0,0,0)),random.uniform(-2.5,2.5),random.uniform(-1.2,6),random.uniform(.2,1.7),random.random()*6.28,random.uniform(.4,1)) for _ in range(46)]
mp_=pano('petala',(1,.45,.62),.6,100,0,.4); d=bpy.data.meshes.new('pet'); d.from_pydata([(-.5,0,0),(0,-.32,.10),(.5,0,.04),(0,.32,.10)],[],[(0,1,2,3)]); d.materials.append(mp_); pt=bpy.data.objects.new('pet',d); pet=[(por(pt,(0,0,0),0,random.uniform(.028,.048)),random.uniform(-2.2,2.2),random.uniform(-1.6,4),random.random()*2.6,random.random()*6.28,random.uniform(.16,.30)) for _ in range(80)]
for _ in range(1100): y=random.uniform(-3,6); x=cam_x(y)+random.gauss(0,1.1); por(pt,(x,y,alt(x,y)+.004),random.uniform(0,6.28),random.uniform(.03,.055),(random.uniform(-.3,.3),random.uniform(-.3,.3)))
# ---------- atuação
CACHE={}
def pose(nome,peso,so=lambda b:True):
    if peso<=.001: return
    if nome not in CACHE:
        a=bpy.data.actions[nome]; f=a.frame_range[0]; v=CACHE[nome]=[]
        for ly in a.layers:
            for st in ly.strips:
                for cb in st.channelbags:
                    for c in cb.fcurves:
                        if c.data_path.startswith('pose.bones["'):
                            b,q=c.data_path[12:].split('"]',1)
                            if b in P and q in('.location','.rotation_euler','.scale'): v.append((b,q[1:],c.array_index,c.evaluate(f)))
    for b,q,i,v in CACHE[nome]:
        if so(b): x=getattr(P[b],q); x[i]+=(v-x[i])*peso
def gira(nome,R):   # soma um giro dado em eixos do mundo (x: lado, y: fundo, z: cima)
    L=B[nome].matrix_local.to_3x3(); b=P[nome]; m=L.inverted()@R.to_matrix()@L@b.matrix_basis.to_3x3(); b.rotation_mode='QUATERNION'; b.rotation_quaternion=m.to_quaternion()
E3=lambda x=0,y=0,z=0:Euler((math.radians(x),math.radians(y),math.radians(z)))
rampa=lambda q,a,b:sv((q-a)/(b-a)); pulso=lambda q,a,b,c,d:rampa(q,a,b)*(1-rampa(q,c,d))
# passos: tempo de toque e posição de cada pisada; o último fecha ao lado do anterior
PASSO=.31; CT=[-36+12*i for i in range(9)]; CX=[PASSO*i for i in range(8)]+[PASSO*7]; CT[8]=63; FIMX=CX[-1]; VOO=8.5
def pe(lado,q): # (avanço, altura, rolagem)
    ids=[i for i in range(9) if i%2==lado]; ant=ids[0]
    for i in ids:
        t0=CT[i]-VOO
        if q<t0: break
        if q<CT[i]:
            u=(q-t0)/VOO; x0=CX[i-2] if i>=2 else CX[i]-2*PASSO; fim=i==8; return x0+(CX[i]-x0)*sv(u), (.030 if fim else .062)*math.sin(math.pi*u)**1.2, .62*(1-sv(u*1.5))*(1 if not fim else .8)-(.0 if fim else .34)*sv((u-.45)/.55)
        ant=i
    t=q-CT[ant]; prox=CT[ant+2]-VOO if ant+2<9 else 1e9; r=-.34*(1-sv(t/3.2)) if ant!=8 else 0; r+=.62*sv((q-(prox-6))/6) if prox<1e8 else 0
    return CX[ant],0,r
def avanco(q): # corpo: média suave entre as pisadas
    ks=[(CT[0]-12,CX[0]-PASSO*1.5)]+[(CT[i],(CX[i]+CX[i-1])/2 if i else -PASSO/2) for i in range(9)]+[(CT[8]+7,FIMX),(400,FIMX)]
    def c(t):
        for (a,xa),(b,xb) in zip(ks,ks[1:]):
            if t<=b: return xa+(xb-xa)*(t-a)/(b-a)
        return ks[-1][1]
    return sum(c(q+d)*p for d,p in((-5,1),(-3,2),(-1,3),(1,3),(3,2),(5,1)))/12
SIL=[(0,2,'mouth_squeeze'),(2,6,'mouth_Uu'),(6,11,'mouth_Eh'),(11,18,'mouth_smileclosed'),(18,19.5,'mouth_squeeze'),(19.5,23,'Mouth_Aa'),(23,27.5,'mouth_Oo'),(27.5,30.5,'mouth_Uu'),(30.5,36,'mouth_Eh'),(36,41,'mouth_Uu'),(41,56,'mouth_smileclosed'),(56,61,'Mouth_Aa'),(61,66,'Mouth_Aa'),(66,70,'mouth_Uu'),(70,71,'mouth_squeeze'),(71,74,'Mouth_Aa'),(74,77.5,'mouth_Oo'),(77.5,82,'Mouth_Aa')]
FORCA={'mouth_squeeze':.45,'mouth_Uu':.75,'mouth_Oo':.8,'mouth_Eh':.75,'Mouth_Aa':.72,'mouth_smileclosed':0}
SORRISO='mouth_smileopen'; PISCA=(9,40,77,92.5,121,139.5,168,183)
rosto=lambda b:not b.startswith(('FK-Tongue',))
def atua(q):
    for b in P:
        if not b.name.startswith(('PRP','Prop','action')): b.location=(0,0,0); b.scale=(1,1,1); b.rotation_mode='XYZ'; b.rotation_euler=(0,0,0)
    if q<CORTE: d=avanco(q)
    else: d=FIMX
    P['root'].location=(0,-d,0); anda=1-rampa(q,54,68); fase=math.pi*(q-CT[0])/12        # fase 0: toque do pé par (esquerdo)
    for lado,L in((0,'.L'),(1,'.R')):
        x,z,r=pe(lado,q); f=P['IK-MSTR-Foot'+L]; f.location=((.012 if lado==0 else -.012)*0,x-d,z); P['ROLL-Foot'+L].rotation_euler=(r,0,0)
        P['PRP-UpperArm'+L]['ik_left_arm' if lado==0 else 'ik_right_arm']=0.0
    resp_=math.sin(q*.13); T=P['MSTR-Spine_Torso']; T.location=(-.013*math.sin(fase+1.2)*anda+.010*rampa(q,82,100)-.018*rampa(q,132,148),-.020*anda-.012*anda*math.cos(2*fase-.6)-.004+.0018*resp_-.012*pulso(q,63,67,68,78),.006*anda)
    gira('MSTR-Spine_Hips',E3(0,3.0*math.sin(fase+.6)*anda,-6*math.cos(fase)*anda)); gira('MSTR-Spine_Chest',E3(4*anda-3.5*pulso(q,62,67,70,84)+1.0*resp_*.5,-2*math.sin(fase+.4)*anda,8*math.cos(fase-.25)*anda+rampa(q,80,92)*(1-rampa(q,96,104))*-9+pulso(q,99,108,140,150)*8))
    # braços: soltos, balançando ao contrário das pernas; depois a mão direita vai à orelha
    ouve=pulso(q,76,86,103,114)
    for lado,L,g in((0,'.L',1),(1,'.R',-1)):
        bal=-g*math.cos(fase-.35)*24*anda; ab=8+3*anda; k=1 if lado==0 else 1-ouve
        gira('FK-UpperArm'+L,E3(0,(90-ab)*g*0,0)); baixa=Euler((0,math.radians(74-ab*.3)*g,0)); bal2=math.radians(-bal)
        R=(Matrix.Rotation(bal2,3,'X')@Matrix.Rotation(math.radians(74)*g,3,'Y')); Lm=B['FK-UpperArm'+L].matrix_local.to_3x3(); P['FK-UpperArm'+L].rotation_mode='QUATERNION'; P['FK-UpperArm'+L].rotation_quaternion=(Lm.inverted()@R@Lm).to_quaternion()
        P['FK-Forearm'+L].rotation_mode='XYZ'; P['FK-Forearm'+L].rotation_euler=(-(.30+.30*anda+.18*anda*math.sin(fase*1+(0 if lado else math.pi))),0,0); P['FK-Wrist'+L].rotation_euler=(-.10,0,.05*g)
        pose('hand_relax',1,lambda b:b.endswith(L) and('Finger' in b or 'Splay' in b))
    # cabeça: procura à esquerda, depois à direita, volta para a frente e inclina na dúvida
    yaw=-7*anda*math.sin(q*.09)+pulso(q,79,87,92,100)*-30+pulso(q,92,103,112,122)*24+rampa(q,146,156)*-6+rampa(q,188,196)*-20; rol=pulso(q,79,88,95,104)*7-pulso(q,121,130,146,154)*8+rampa(q,150,160)*6*(1-rampa(q,186,194)); pit=-2*anda+pulso(q,62,67,72,80)*-5+rampa(q,152,164)*7*(1-rampa(q,184,192))-3*rampa(q,188,196)+1.2*math.sin(2*fase)*anda
    gira('FK-Neck',E3(pit*.35,rol*.4,yaw*.35)); gira('FK-Head',E3(pit*.65,rol*.6,yaw*.65))
    P['PRP-UpperArm.R']['ik_right_arm']=ouve
    if ouve>0: # mão em concha atrás da orelha: dedos para cima, palma para a frente
        bpy.context.view_layer.update(); C=P['DEF-Head'].matrix@B['DEF-Head'].matrix_local.inverted(); M0=B['IK-MSTR-Wrist.R'].matrix_local.to_3x3()
        de=Matrix(((-1,0,0),(0,0,-1),(0,1,0))).transposed(); y1=Vector((.30,.02,1)).normalized(); p1=Vector((.35,-1,0)); p1=(p1-y1*p1.dot(y1)).normalized(); pa=Matrix((y1,p1,y1.cross(p1))).transposed(); de=Matrix((Vector((-1,0,0)),Vector((0,0,-1)),Vector((-1,0,0)).cross(Vector((0,0,-1))))).transposed()
        al=(C.to_3x3()@pa@de.inverted()@M0).to_4x4(); al.translation=C@Vector((-.178,-.030,1.075)); fk=P['FK-Wrist.R'].matrix.copy(); k=sv(ouve); mm=(fk.to_3x3().normalized().to_quaternion().slerp(al.to_quaternion(),k)).to_matrix().to_4x4(); mm.translation=fk.translation.lerp(al.translation,k)+Vector((.05,-.13,0))*math.sin(math.pi*k); P['IK-MSTR-Wrist.R'].matrix=mm
    # rosto
    dentro=rampa(q,72,78); pose(SORRISO,.75*(1-rampa(q,60,66)),rosto); pose('eyemask_content',.35*(1-rampa(q,58,64)))
    pose('eyemask_concerned',.75*rampa(q,76,84)*(1-.4*rampa(q,186,194))); pose('eyemask_scared',.30*pulso(q,62,66,72,80)+.35*rampa(q,188,193))
    t=q-FALA
    for a,b,nm in SIL:
        k=pulso(t,a-1.2,a+.8,b-1.0,b+1.2)*FORCA[nm]; pose(nm,k,rosto)
    pc=max([0]+[1-abs(q-c)/2.6 if abs(q-c)<2.6 else 0 for c in PISCA]); pose('eyemask_closed',min(1,pc*1.5))
    olho=pulso(q,76,81,90,95)*-13+pulso(q,91,96,108,116)*12+rampa(q,148,153)*8*(1-rampa(q,166,170))+rampa(q,185,189)*-14; cima=pulso(q,148,153,166,172)*7+2*anda
    olhar(-olho*-1,cima)
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); cen.objects.link(cam); s.camera=cam; cd.sensor_width=36; cd.clip_start=.03; cd.dof.use_dof=True
def quadro(q):
    s.frame_set(int(q)); atua(q); t=q/24; d=avanco(q) if q<CORTE else FIMX; y=-d
    if q<CORTE: # A: aberto, câmera recua junto e deixa ela chegar mais perto
        u=q/CORTE; c=Vector((-.62+.10*u,y-3.05+.12*sv(u),.74+.05*u)); al=Vector((.16-.06*u,y,.76)); cd.lens=37; cd.dof.aperture_fstop=1.6
    else: # B: meio-corpo até o rosto, aproximação lenta
        u=sv((q-CORTE)/126); c=Vector((.40-.10*u,y-1.92+.34*u,1.10+.02*u)); al=Vector((-.10+.03*u,y,1.115+.02*u)); cd.lens=50; cd.dof.aperture_fstop=1.8
    c+=Vector((noise.noise(Vector((t*.5,0,0))),0,noise.noise(Vector((0,t*.5,3)))))*.008; cam.location=c; cam.rotation_euler=(al-c).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(Vector((0,y-.12,1.1))-c).length
    contra.location=(1.7,y+1.7,2.1); contra.rotation_euler=(Vector((0,y,1.0))-contra.location).to_track_quat('-Z','Y').to_euler()
    chave.location=(1.7,y-2.2,2.2); chave.rotation_euler=(Vector((0,y,.9))-chave.location).to_track_quat('-Z','Y').to_euler(); frio.location=(-2.6,y-1.5,1.5); frio.rotation_euler=(Vector((0,y,.8))-frio.location).to_track_quat('-Z','Y').to_euler()
    for i,(o,lz) in enumerate(zip(notas,ln)): # notas: nascem com cada som, sobem e somem quando a melodia para
        t0=(4,20,36)[i]; k=pulso(q,t0,t0+4,54,63) if q<CORTE else 0; a=t*1.7+i*2.1; p=Vector((-.42+.40*i+.05*math.sin(a),y-.75-.14*i+.05*math.cos(a*.8),1.12+.10*i+.04*math.sin(a*1.6))); o.location=p if k>0 else (0,0,-9); o.scale=(.0001+.013*k*(1+.15*math.sin(t*9+i)),)*3; lz.location=p; lz.data.energy=1.6*k
    r=pulso(q,186,190,192,195)+pulso(q,193,196,197,199)*1.2+rampa(q,198,202)*1.5; resp.location=(-1.3,y-1.3,.8); resp.rotation_euler=(Vector((0,y,1.1))-resp.location).to_track_quat('-Z','Y').to_euler(); resp.data.energy=16*r
    for o,x,yy,z,h,v in vag: o.location=(x+.2*math.sin(t*v+h),yy+.2*math.cos(t*v*.8+h),alt(x,yy)+z+.1*math.sin(t*v*1.6+h)); o.scale=(.0065*(.2+.8*max(0,math.sin(t*2*v+h*3))),)*3
    for o,x,yy,z,h,v in pet: zz=(z-v*t)%2.6; o.location=(x+.18*math.sin(t*1.3+h)-.10*t%1.2,yy+.10*math.sin(t*.9+h),zz+.02); o.rotation_euler=(t*1.7+h,t*1.1+h*2,h)
    bpy.context.view_layer.update()
r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=am; c.use_adaptive_sampling=True; c.adaptive_threshold=.07; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.transparent_max_bounces=8; c.sample_clamp_indirect=3; c.seed=0; c.texture_limit_render='1024'; r.use_simplify=True; r.use_persistent_data=True; r.use_motion_blur=False
r.resolution_x=1920; r.resolution_y=1080; r.resolution_percentage=round(esc*100); r.use_compositing=False; r.use_sequencer=False; r.film_transparent=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.25
try: r.image_settings.media_type='IMAGE'
except Exception: pass
r.image_settings.file_format='PNG'; r.threads_mode='FIXED'; r.threads=int(os.environ.get('FIOS','4')); os.makedirs(saida,exist_ok=True)
if __name__=='__main__' and not os.environ.get('SO_MEDIR'):
    for q in qs:
        arq=f'{saida}/{q:04d}.png'
        if os.path.exists(arq) and '-' in A[1]: continue
        t0=time.time(); quadro(q); r.filepath=arq; bpy.ops.render.render(write_still=True); print('QUADRO',q,round(time.time()-t0,1),'s',flush=True)
