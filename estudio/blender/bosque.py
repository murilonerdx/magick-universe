# Bosque do duende: personagem Sprite (Blender Studio, CC-BY) + natureza Poly Haven (CC0).
# uso: blender -b assets/baixados/sprite/arq.blend -P estudio/blender/bosque.py -- <pasta> <q0-q1|q,q> [escala] [amostras]
import bpy,sys,os,math,random,time
from mathutils import Vector,Matrix,noise
A=sys.argv[sys.argv.index('--')+1:]; saida=A[0]; esc=float(A[2]) if len(A)>2 else .5; am=int(A[3]) if len(A)>3 else 32
qs=list(range(*(lambda a,b:(int(a),int(b)+1))(*A[1].split('-')))) if '-' in A[1] else [int(x) for x in A[1].split(',')]
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','assets','baixados','polyhaven',''); s=bpy.context.scene; random.seed(7)
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
rig=bpy.data.objects['RIG-Sprite']; rig.animation_data_create(); ac=bpy.data.actions['ANI-Sprite_Walk']; rig.animation_data.action=ac; rig.animation_data.action_slot=ac.slots[0]
acn=ac.copy(); rig.animation_data.action=acn; rig.animation_data.action_slot=acn.slots[0]
MEUS=('ACT-MouthCorner.L','ACT-MouthCorner.R','MSTR-TGT-Eyes','TGT-Eye.L','TGT-Eye.R','AIM-Eye.L','AIM-Eye.R','CTR-Eye.L','CTR-Eye.R','MSTR-Eyebrow.L','MSTR-Eyebrow.R','Jaw')
for c in acn.layers[0].strips[0].channelbags[0].fcurves: # a caminhada vem em passos de 2 quadros; com câmera andando isso treme
    for k in c.keyframe_points:
        if k.interpolation=='CONSTANT': k.interpolation='BEZIER'; k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
    c.update()
OLHO=.22; CABECA=next(n for n in('FK-Head','Head','CTR-Head','MSTR-Head') if n in rig.pose.bones); print('CABECA',CABECA)
cb=acn.layers[0].strips[0].channelbags[0]; fcs=[c for c in cb.fcurves if any(f'"{m}"' in c.data_path for m in MEUS)]; print('CURVAS',len(fcs),[(c.data_path[-40:],c.array_index) for c in fcs][:6]); [cb.fcurves.remove(c) for c in fcs]
def rosto(sorri,sob,boca): # canto da boca: x+ sobe, y- alarga; medido no rig
    pb=rig.pose.bones
    for l,g in(('L',1),('R',-1)): pb['ACT-MouthCorner.'+l].location=(.010*sorri*g,-.008*sorri,0); pb['MSTR-Eyebrow.'+l].location=(0,sob,0)
    pb['Jaw'].rotation_mode='XYZ'; pb['Jaw'].rotation_euler=(math.radians(boca),0,0)
cen=bpy.data.collections.new('bosque'); s.collection.children.link(cen)
def malhas(a,filtro=lambda n:True):
    with bpy.data.libraries.load(R+f'{a}/{a}.blend') as (de,pa): pa.objects=[n for n in de.objects if filtro(n)]
    return [o for o in pa.objects if o and o.type=='MESH']
def por(src,p,rz=0,e=1,inc=(0,0),nome='x'):
    o=bpy.data.objects.new(nome,src.data); cen.objects.link(o); o.location=p; o.rotation_euler=(inc[0],inc[1],rz); o.scale=(e,)*3; return o
def alt(x,y): # trilha plana, barrancos dos lados
    d=max(0,abs(x-.0)-.085); b=min(1,d/.5); b=b*b*(3-2*b)
    return b*.13+(noise.noise(Vector((x*3.1,y*3.1,4)))*.05+noise.noise(Vector((x*9,y*9,1)))*.014)*min(1,d/.15)
# chão
g=malhas('forrest_ground_01',lambda n:n=='Plane')[0]; mt=g.data.materials[0]
N=170; L=4.4; vs=[]; fs=[]
for j in range(N+1):
    for i in range(N+1):
        u=(i/N-.5); x=math.copysign(abs(u*2)**1.7,u)*L/2; y=(j/N-.42)*L; vs.append((x,y,alt(x,y)-.001))
for j in range(N):
    for i in range(N): k=j*(N+1)+i; fs.append((k,k+1,k+N+2,k+N+1))
me=bpy.data.meshes.new('chao'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new(name='UVMap')
for l in me.loops: v=vs[l.vertex_index]; uv.data[l.index].uv=(v[0]*.9,v[1]*.9)
me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.materials.append(mt); ch=bpy.data.objects.new('chao',me); cen.objects.link(ch)
lod=lambda k:(lambda n:n.endswith(k))
musgo=malhas('moss_01',lod('LOD0')); trevo=malhas('shrub_sorrel_01'); sam=malhas('fern_02'); erva=malhas('weed_plant_02',lod('LOD1')); urt=malhas('nettle_plant',lod('LOD1')); cel=malhas('celandine_01',lod('LOD0')); per=malhas('periwinkle_plant',lod('LOD1')); grama=malhas('grass_bermuda_01',lambda n:'geometry' not in n and 'dead' not in n)
ped=malhas('rock_moss_set_01')+malhas('rock_moss_set_02'); casca=malhas('bark_debris_01',lod('LOD2'))
def espalha(L,n,xmin,xmax,e0,e1,inc=.2,y0=-1.0,y1=1.9,conc=1.6):
    for _ in range(n):
        lado=random.choice((-1,1)); x=lado*(xmin+(xmax-xmin)*random.random()**conc); y=random.uniform(y0,y1)
        por(random.choice(L),(x,y,alt(x,y)-.002),random.uniform(0,6.283),random.uniform(e0,e1),(random.uniform(-inc,inc),random.uniform(-inc,inc)))
espalha(musgo,9000,.07,.75,.7,1.35); espalha(grama,1500,.09,1.0,.35,.8); espalha(trevo,900,.095,.9,.6,1.15); espalha(erva,60,.2,1.0,.35,.6); espalha(cel,50,.24,1.2,.4,.7); espalha(urt,70,.3,1.4,.8,1.5); espalha(per,16,.55,1.5,.5,.8); espalha(sam,34,.42,1.7,.30,.62,.15,conc=1.1)
for _ in range(26): x=random.uniform(-.09,.09); y=random.uniform(-.8,1.4); por(random.choice(casca),(x,y,.0005),random.uniform(0,6.28),random.uniform(.035,.07))
for x,y,e,i,rz in((-.27,-.12,.085,0,.4),(.25,.22,.075,3,1.2),(-.34,.55,.14,8,2),(.42,-.32,.10,6,.3),(.55,.75,.2,1,1.1),(-.7,.2,.2,4,.2),(-.17,.33,.03,7,.5),(.165,-.02,.028,9,2.2)): por(ped[i%len(ped)],(x,y,alt(x,y)-.015*e*10),rz,e)
def solta(a,p,rz,e,rx=0): por(malhas(a)[0],p,rz,e,(rx,0))
solta('tree_stump_01',(.62,.38,.06),1.0,.62); solta('tree_stump_02',(-.85,1.0,.08),2.4,.8); solta('root_cluster_01',(-.5,1.55,.05),.4,.42); solta('dead_tree_trunk',(.15,1.75,.16),.25,.8)
def nos(nome): m=bpy.data.materials.new(nome); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links
def brilho(nome,cor,f): m,n,l=nos(nome); n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*cor,1); e.inputs[1].default_value=f; l.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]); return m
def torno(nome,perf,m,seg=20):
    v=[];f=[]
    for r,z in perf:
        for k in range(seg): a=6.2832*k/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(perf)-1):
        for k in range(seg): q=(k+1)%seg; f.append((j*seg+k,j*seg+q,(j+1)*seg+q,(j+1)*seg+k))
    d=bpy.data.meshes.new(nome); d.from_pydata(v,[],f); d.polygons.foreach_set('use_smooth',[True]*len(f)); d.materials.append(m); return bpy.data.objects.new(nome,d)
# cogumelos que brilham de leve
def cog(cor,f):
    m,n,l=nos('cog'); b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*[.25+.6*c for c in cor],1); b.inputs['Roughness'].default_value=.35; b.inputs['Subsurface Weight'].default_value=.6; b.inputs['Subsurface Radius'].default_value=(.01,.01,.01); b.inputs['Emission Color'].default_value=(*cor,1); b.inputs['Emission Strength'].default_value=f; return m
ca=cog((.03,.62,1),.8); hs=cog((.35,.75,.9),.35)
chap=torno('chap',[(.0001,1.0),(.25,.97),(.52,.82),(.78,.52),(.95,.15),(1,-.08),(.93,-.12),(.6,.05),(.2,.12)],ca); haste=torno('haste',[(.2,-2.6),(.16,-1.4),(.13,-.5),(.15,.12)],hs,12)
for cx,cy in((-.27,-.2),(.2,.12),(-.24,.42),(.27,-.42),(.33,.62),(-.42,-.02),(-.15,.72),(.16,.95)):
    for _ in range(random.randint(4,7)): x=cx+random.gauss(0,.028); y=cy+random.gauss(0,.028); e=random.uniform(.0055,.014); i=(random.uniform(-.25,.25),random.uniform(-.25,.25)); z=alt(x,y)+2.3*e; por(chap,(x,y,z),0,e,i); por(haste,(x,y,z),0,e,i)
def luz(t,p,al,en,cor,tam,nome='l',pai=None):
    d=bpy.data.lights.new(nome,t); d.energy=en; d.color=cor; o=bpy.data.objects.new(nome,d); cen.objects.link(o); o.location=p
    if t=='AREA': d.size=tam
    elif t=='SUN': d.angle=tam
    else: d.shadow_soft_size=tam
    if al is not None: o.rotation_euler=(Vector(al)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    return o
for cx,cy in((-.27,-.2),(.2,.12),(-.24,.42),(.27,-.42),(.33,.62)): luz('POINT',(cx,cy,alt(cx,cy)+.06),None,.035,(.1,.7,1),.02)
luz('AREA',(-.9,1.7,1.5),(0,0,.05),60,(.42,.62,1),.5); luz('AREA',(1.3,.9,1.0),(0,0,.08),15,(.70,.50,1),.6); luz('AREA',(.75,-1.3,.7),(0,.0,.08),11,(1,.74,.50),.6)
w=s.world or bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes; n.clear(); b=n.new('ShaderNodeBackground'); b.inputs[0].default_value=(.018,.045,.10,1); b.inputs[1].default_value=1.1; w.node_tree.links.new(b.outputs[0],n.new('ShaderNodeOutputWorld').inputs[0])
# fundo: troncos altos no escuro e névoa azul
mtr,nn,ll=nos('tronco'); nn['Principled BSDF'].inputs['Base Color'].default_value=(.012,.02,.03,1); nn['Principled BSDF'].inputs['Roughness'].default_value=1
for _ in range(44): r=random.uniform(.05,.16); x=random.uniform(-2.6,2.6); y=random.uniform(2.3,4.6); t=torno('tr',[(r*1.7,-.1),(r*1.1,.25),(r*.95,3)],mtr,14); cen.objects.link(t); t.location=(x,y,0); t.rotation_euler=(random.uniform(-.06,.06),random.uniform(-.06,.06),0)
m,n,l=nos('nevoa'); n.clear(); tc=n.new('ShaderNodeTexCoord'); gr=n.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-1,-1,0); mp.inputs['Scale'].default_value=(2,2,1); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=(.05,.17,.36,1); tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.26
l.new(tc.outputs['UV'],mp.inputs[0]); l.new(mp.outputs[0],gr.inputs[0]); l.new(gr.outputs[1],mu.inputs[0]); l.new(mu.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
for x,y,z,a,h,f in((0,3.7,.8,7,3.6,1),(.3,2.4,.35,4,1.3,1),(-.5,1.95,.2,3,.7,1)):
    d=bpy.data.meshes.new('nv'); d.from_pydata([(-a/2,0,-h/2),(a/2,0,-h/2),(a/2,0,h/2),(-a/2,0,h/2)],[],[(0,1,2,3)]); u=d.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; d.materials.append(m); o=bpy.data.objects.new('nv',d); cen.objects.link(o); o.location=(x,y,z); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False

luz('AREA',(-.3,4.6,1.6),(0,1.5,.4),45,(.35,.62,1),1.2)
# vaga-lumes e a luz-guia que ele segue
bola=torno('bola',[(.0001,1),(.6,.8),(1,0),(.6,-.8),(.0001,-1)],brilho('vaga',(1,.62,.16),28),10); guia=torno('guia',[(.0001,1),(.5,.87),(.87,.5),(1,0),(.87,-.5),(.5,-.87),(.0001,-1)],brilho('guia',(1,.78,.35),45),16)
vag=[(por(bola,(0,0,0),0,random.uniform(.0011,.0022)),random.uniform(-.7,.7),random.uniform(-.5,1.9),random.uniform(.05,.42),random.random()*6.28,random.uniform(.5,1.3)) for _ in range(60)]
gu=por(guia,(0,0,0),0,.0065,nome='guia'); lg=luz('POINT',(0,0,0),None,.34,(1,.70,.32),.008)
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); cen.objects.link(cam); s.camera=cam; cd.lens=44; cd.clip_start=.005; cd.dof.use_dof=True; cd.dof.aperture_fstop=5.0
suave=lambda x:(lambda t:t*t*(3-2*t))(max(0,min(1,x)))
def quadro(f):
    rig.animation_data.action=acn; rig.animation_data.action_slot=acn.slots[0]; s.frame_set(f); rig.animation_data.action=None; t=f/24; # solta a ação: senão o render recalcula e apaga os ajustes
    y=.8-.0068*f
    k=suave((f-70)/30); p=Vector((.105-.040*k+.018*math.sin(t*1.9),y-.10-.045*k+.012*math.sin(t*1.1),.165-.030*k+.014*math.sin(t*2.6)+.003*math.sin(t*7))); gu.location=p; lg.location=p
    for o,x,yy,z,h,v in vag: o.location=(x+.05*math.sin(t*v+h),yy+.05*math.cos(t*v*.8+h),alt(x,yy)+z+.03*math.sin(t*v*1.6+h)); o.scale=(.0016*(.35+.65*max(0,math.sin(t*2.2*v+h*3))),)*3
    u=(f-40)/110; c=Vector((-.10+.04*u,y-.50-.04*u,.070+.012*u)); al=Vector((.022,y,.108)); cam.location=c; cam.rotation_euler=(al-c).to_track_quat('-Z','Y').to_euler(); cd.dof.focus_distance=(Vector((0,y-.05,.1))-c).length
    a=suave((f-92)/12); rosto(.25+.75*a,.0035*suave((f-86)/8),15*a+3*a*math.sin(t*9))
    # olhar: os olhos deste rig só parecem retos com ~18 graus de abertura para fora (medido em tabela visual); mirar os dois no mesmo ponto deixa vesgo. A cabeça faz o giro maior.
    olho=Vector((0,y-.03,.128)); d=p-olho; gx=max(-.6,min(.6,math.atan2(d.x,-d.y))); gz=max(-.2,min(.3,math.atan2(d.z,math.hypot(d.x,d.y))))
    pb=rig.pose.bones; bpy.context.view_layer.update(); cb_=pb[CABECA]; m=cb_.matrix.copy(); h=m.translation.copy(); cb_.matrix=Matrix.Translation(h)@Matrix.Rotation(gx*.62,4,'Z')@Matrix.Rotation(-gz*.35,4,'X')@Matrix.Translation(-h)@m
    bpy.context.view_layer.update()
    for l,g in(('L',1),('R',-1)):
        a0=pb['AIM-Eye.'+l].head.copy(); an=gx*.62+gx*OLHO+g*.31; al=pb['TGT-Eye.'+l].matrix.copy(); al.translation=a0+Vector((math.sin(an),-math.cos(an),math.tan(.10+gz*.3)))*.14; pb['TGT-Eye.'+l].matrix=al
    bpy.context.view_layer.update()
r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=am; c.use_adaptive_sampling=True; c.adaptive_threshold=.08; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.transparent_max_bounces=7; c.sample_clamp_indirect=3; c.use_fast_gi=False; c.seed=0; r.use_persistent_data=True; r.use_motion_blur=os.environ.get('BORRAO','0')=='1'; r.motion_blur_shutter=.4
r.resolution_x=1920; r.resolution_y=1080; r.resolution_percentage=round(esc*100); r.use_compositing=False
if os.environ.get('RECORTE'): r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=.24,.66,.30,.92
r.use_sequencer=False; r.film_transparent=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.7
try: r.image_settings.media_type='IMAGE'
except Exception: pass
r.image_settings.file_format='PNG'; r.threads_mode='FIXED'; r.threads=int(os.environ.get('FIOS','4')); os.makedirs(saida,exist_ok=True)
def antes(sc,dg=None): pass
for f in qs:
    arq=f'{saida}/{f:04d}.png'
    if os.path.exists(arq) and '-' in A[1]: continue
    t0=time.time(); quadro(f); r.filepath=arq; bpy.ops.render.render(write_still=True); print('QUADRO',f,round(time.time()-t0,1),'s',flush=True)
