# Luma: a Ellie (Blender Studio, CC-BY 4.0) com cabelo, olhos e figurino novos de bruxinha.
# uso em outra cena: exec(open('estudio/blender/luma.py').read()); vestir(); aplicar('face_awe',1)
import bpy,math
from mathutils import Vector,noise
RIG=bpy.data.objects['RIG-Ellie']
def pano(nome,cor,rug=.8,trama=900,forca=.12,brilho=.25,metal=0):
    m=bpy.data.materials.new(nome); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Roughness'].default_value=rug; b.inputs['Metallic'].default_value=metal; b.inputs['Sheen Weight'].default_value=brilho
    tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=14; g.inputs['Detail'].default_value=6; l.new(tc.outputs['Generated'],g.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=(*[c*.72 for c in cor],1); r.color_ramp.elements[1].color=(*[min(1,c*1.18) for c in cor],1); l.new(g.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    if forca: w=n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=trama; l.new(tc.outputs['Object'],w.inputs['Vector']); u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=forca; u.inputs['Distance'].default_value=.002; l.new(w.outputs[0],u.inputs['Height']); l.new(u.outputs[0],b.inputs['Normal'])
    return m
def torno(nome,perfil,mats,peso,seg=72,faixa=lambda j:0,def_=None,espessura=.004):
    v=[];f=[];mi=[]
    for j,(r,z) in enumerate(perfil):
        for k in range(seg): a=6.283185*k/seg; p=Vector((r*math.cos(a),r*math.sin(a),z)); v.append(def_(p,a,j) if def_ else p)
    for j in range(len(perfil)-1):
        for k in range(seg): q=(k+1)%seg; f.append((j*seg+k,j*seg+q,(j+1)*seg+q,(j+1)*seg+k)); mi.append(faixa(j))
    d=bpy.data.meshes.new(nome); d.from_pydata(v,[],f); d.polygons.foreach_set('use_smooth',[True]*len(f)); d.polygons.foreach_set('material_index',mi); [d.materials.append(m) for m in mats]
    o=bpy.data.objects.new(nome,d); bpy.context.scene.collection.objects.link(o); gs={}
    for i,p in enumerate(d.vertices):
        for b,w in peso(p.co).items():
            if w>0: gs.setdefault(b,o.vertex_groups.new(name=b) if b not in gs else gs[b]); gs[b].add([i],w,'REPLACE')
    a=o.modifiers.new('esq','ARMATURE'); a.object=RIG
    if espessura: s=o.modifiers.new('esp','SOLIDIFY'); s.thickness=espessura; s.offset=-1
    u=o.modifiers.new('sub','SUBSURF'); u.levels=1; u.render_levels=1; return o
sv=lambda x:(lambda t:t*t*(3-2*t))(max(0,min(1,x)))
def vestir():
    roxo=pano('luma.roxo',(.115,.025,.30)); escuro=pano('luma.roxo_escuro',(.045,.012,.13)); ouro=pano('luma.ouro',(.80,.42,.07),.38,300,.03,.1,.55); ruivo=pano('luma.ruivo',(.40,.055,.012),.42,40,.0,.0); creme=pano('luma.creme',(.62,.50,.36)); meia=pano('luma.meia',(.035,.02,.09))
    P=RIG.pose.bones['Properties_Character_Ellie']; P['Hairstyle']=1; bpy.data.collections['ellie.hair.mesh'].hide_render=False
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.name.startswith('GEO-ellie'): continue
        n=o.name
        if any(k in n for k in('fannypack','pin_','watch','scrunchy','scalp','groom','earring','trousers')) or n=='GEO-ellie_hair':
            if o.animation_data: [o.animation_data.drivers.remove(d) for d in list(o.animation_data.drivers) if 'hide' in d.data_path]
            o.hide_render=o.hide_viewport=True
        if n=='GEO-ellie_hair_cut':
            if o.animation_data: [o.animation_data.drivers.remove(d) for d in list(o.animation_data.drivers) if 'hide' in d.data_path]
            o.hide_render=o.hide_viewport=False
    troca={'ellie.hair':ruivo,'ellie.hair_mesh':ruivo,'ellie.eyebrows':ruivo,'ellie.head_hair':ruivo,'ellie.denim':roxo,'ellie.denim_inside':escuro,'ellie.buttons':ouro,'ellie.handkerchief':ouro,'ellie.socks':meia}
    for o in bpy.data.objects:
        if o.type=='MESH' and not o.name.startswith('WGT'):
            for s in o.material_slots:
                if s.material and s.material.name in troca: s.material=troca[s.material.name]
    # túnica: cintura presa ao quadril, barra dividida entre as coxas
    def pt(p):
        t=sv((.70-p.z)/.26); d=sv(.5+p.x/.09); c=.62*t; q={'DEF-Hip_Center':(1-c)*sv((.80-p.z)/.07),'DEF-Belly':(1-c)*(1-sv((.80-p.z)/.07)),'DEF-Thigh1.L':c*d,'DEF-Thigh1.R':c*(1-d)}; return q
    def dobra(p,a,j): k=sv((.74-p.z)/.36); r=1+k*(.085*math.sin(a*9+.6)+.04*math.sin(a*5+2)); return Vector((p.x*r,p.y*r*.86-.002,p.z+k*.010*math.sin(a*3+1)))
    perfil=[(.050,.85),(.062,.82),(.0735,.79),(.079,.768),(.082,.745),(.094,.71),(.108,.66),(.122,.60),(.136,.54),(.149,.48),(.158,.435),(.161,.417),(.162,.40)]
    torno('GEO-luma_tunica',perfil,[roxo,ouro],pt,faixa=lambda j:1 if j>=10 else 0,def_=dobra)
    torno('GEO-luma_cinto',[(.080,.752),(.0865,.755),(.0885,.767),(.0865,.779),(.079,.782)],[ouro],pt,def_=lambda p,a,j:Vector((p.x,p.y*.90-.002,p.z)),espessura=0)
    # chapéu: aba torta e ponta caída
    cab=lambda p:{'DEF-Head_Top':1}
    def chap(p,a,j):
        h=max(0,p.z); amassa=1+.035*math.sin(a*3+h*30)*sv(h/.1)*(1-sv((h-.25)/.2)); x,y=p.x*amassa*1.04,p.y*amassa; z=p.z
        if h<=.002: z+=.016*math.sin(a*2+.5)*sv((math.hypot(p.x,p.y)-.15)/.12)
        c=sv((h-.13)/.33); x+=.105*c*c; y+=.05*c; z-=.055*c*c
        t=math.radians(-9); y,z=y*math.cos(t)-z*math.sin(t),y*math.sin(t)+z*math.cos(t); return Vector((x,y+.012,z+1.248))
    ph=[(.150,-.012),(.21,-.010),(.262,-.012),(.285,-.008),(.288,0),(.262,.001),(.21,.002),(.166,.002),(.158,.012),(.155,.020),(.158,.021),(.154,.052),(.150,.053),(.142,.085),(.120,.14),(.094,.20),(.070,.26),(.048,.32),(.030,.37),(.015,.41),(.0005,.425)]
    torno('GEO-luma_chapeu',ph,[roxo,ouro],cab,faixa=lambda j:1 if j in(10,11) or j in(3,) else 0,def_=chap,espessura=0)
    # íris verde própria: distância ao centro guardada em cada vértice da pupila
    m=bpy.data.materials.new('luma.iris'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.12; b.inputs['Coat Weight'].default_value=.15
    a=n.new('ShaderNodeAttribute'); a.attribute_name='raio'; r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.002,.002,.003,1); e[1].position=1; e[1].color=(.004,.03,.012,1)
    for x,c in((.40,(.002,.002,.003)),(.46,(.06,.42,.10)),(.70,(.02,.26,.07)),(.86,(.012,.12,.04))): e.new(x).color=(*c,1)
    l.new(a.outputs['Fac'],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    for q in 'LR':
        o=bpy.data.objects['GEO-ellie_eye.'+q]; d=o.data; k=[x.name for x in d.materials].index('ellie.eyes_pupils'); ids={i for p in d.polygons if p.material_index==k for i in p.vertices}; c=sum((d.vertices[i].co for i in ids),Vector())/len(ids); R=max((d.vertices[i].co-c).length for i in ids)
        at=d.attributes.new('raio','FLOAT','POINT'); [setattr(at.data[i],'value',(d.vertices[i].co-c).length/R) for i in ids]; o.material_slots[k].material=m
def aplicar(nome,peso=1,so=lambda b:True):
    a=bpy.data.actions[nome]; f=a.frame_range[0]; val={}
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for c in cb.fcurves:
                    if c.data_path.startswith('pose.bones["'): b,q=c.data_path[12:].split('"]',1); val.setdefault((b,q),{})[c.array_index]=c.evaluate(f)
    for (b,q),d in val.items():
        o=RIG.pose.bones.get(b)
        if o is None or not so(b) or q not in('.location','.rotation_euler','.rotation_quaternion','.scale'): continue
        x=getattr(o,q[1:])
        for i,v in d.items(): x[i]+=(v-x[i])*peso
ABRE=.07
def olhar(lado=0,cima=0):
    # o alvo dos olhos fica parado no mundo: sem isto a pupila some quando a cabeça inclina. lado e cima em graus, em relação ao rosto
    bpy.context.view_layer.update(); B=RIG.data.bones; P=RIG.pose.bones
    M=P['DEF-Head'].matrix@B['DEF-Head'].matrix_local.inverted(); a=B['MSTR-TGT-Eyes'].matrix_local.copy(); a.translation+=Vector((.88*math.tan(math.radians(lado)),0,.88*math.tan(math.radians(cima)))); P['MSTR-TGT-Eyes'].matrix=M@a
    for q,g in(('L',1),('R',-1)): P['TGT-Eye.'+q].location=B['TGT-Eye.'+q].matrix_local.to_3x3().inverted()@Vector((ABRE*g,0,0)) # abre os olhos: retos demais parecem vesgos (medido em tabela visual)
    bpy.context.view_layer.update()
def dedos(nome,lado): aplicar(nome,1,lambda b:b.endswith(lado) and ('Finger' in b or 'Splay' in b))
def braco_solto(lado='.L',abre=0,dobra=.35):
    # braço em FK, caído ao lado do corpo; as poses prontas da Ellie seguram a pochete, que a Luma não tem
    P=RIG.pose.bones; g=1 if lado=='.L' else -1; P['PRP-UpperArm'+lado]['ik_left_arm' if g>0 else 'ik_right_arm']=0.0
    for b,r in(('FK-UpperArm',(0,.05*g,(1.18-abre)*g)),('FK-Forearm',(-dobra,0,0)),('FK-Wrist',(-.08,.0,0))): q=P[b+lado]; q.rotation_mode='XYZ'; q.location=(0,0,0); q.rotation_euler=r
    dedos('hand_relax',lado)
