# python bake.py SIZE SAMPLES OUT PARTS LIGHTS   (see README.md in this folder)
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,time,math
from prep import *
RES=int(sys.argv[1]);SPP=int(sys.argv[2]);OUT=sys.argv[3];os.makedirs(OUT,exist_ok=True);HOMES=sys.argv[4].split(',');CH=sys.argv[5].split(',')
LIFT={'site':0,'front':0,'f0':0,'f1':5.2,'f2':10.4,'f3':15.6}
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=6; cy.diffuse_bounces=4; cy.sample_clamp_indirect=4; cy.device='CPU'; sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False; sc.render.bake.margin=6; sc.render.bake.use_clear=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'] or [w.node_tree.nodes.new('ShaderNodeBackground')]; bg=bg[0]
out=[n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD'] or [w.node_tree.nodes.new('ShaderNodeOutputWorld')]; w.node_tree.links.new(bg.outputs[0],out[0].inputs[0]); bg.inputs[0].default_value=(1,1,1,1)
imgs={}
def material(name,img=None,alpha=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='alb'; nt.links.new(a.outputs['Color'],d.inputs[0]); s=d.outputs[0]
    if alpha:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(alpha); t.image.colorspace_settings.name='Non-Color'; u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='tex'; nt.links.new(u.outputs[0],t.inputs[0]); g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.45; nt.links.new(t.outputs[0],g.inputs[0]); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(g.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(s,mx.inputs[2]); s=mx.outputs[0]
    nt.links.new(s,o.inputs[0])
    if img: t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.nodes.active=t; t.select=True
    return m
def obj(name,P,C,mt,U=None,N=None):
    n=len(P); me=bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3)[:,[0,2,1]]*[1,-1,1],[],np.arange(n*3).reshape(-1,3).tolist()); a=me.color_attributes.new('alb','FLOAT_COLOR','CORNER'); lin=(C/255.)**2.2*.88; a.data.foreach_set('color',np.c_[np.repeat(lin,3,0),np.ones(n*3)].ravel().astype(np.float32))
    if U is not None: me.uv_layers.new(name='tex').data.foreach_set('uv',U.ravel())
    me.materials.append(mt); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
homes={}
def soften(p,w):  # upholstery gets rounded edges
    import bmesh; bm=bmesh.new(); vs=[bm.verts.new(v) for v in p['P'].reshape(-1,3).astype(float)]
    for i in range(0,len(vs),3):
        try: bm.faces.new(vs[i:i+3])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008); bm.normal_update()
    # each cushion is its own box: only its sharp edges are rounded
    es=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6]; bmesh.ops.bevel(bm,geom=es,offset=w,segments=3,profile=.5,affect='EDGES',clamp_overlap=True); bmesh.ops.triangulate(bm,faces=bm.faces); bm.normal_update()
    P=np.array([[v.co[:] for v in f.verts] for f in bm.faces],np.float32); N=np.array([[f.normal[:]]*3 for f in bm.faces],np.float32); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ok=np.linalg.norm(g,axis=1)>1e-9
    p.update(P=P[ok],N=N[ok],C=np.broadcast_to(p['C'][0],(ok.sum(),3)).copy()); return p
for p in pieces():
    if p['name'] in('cloth','cloth2','green'): soften(p,.045)
    homes.setdefault(p['home'],[]).append(p)
plain=material('plain'); jm=material('j',alpha=HERE+'jaali0.png')
# plinth and ground
def plinth():
    import bmesh; W,Dp,r,cx,cz=30.5,38.6,2.4,-1.25,-7.6; pts=[]
    for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): pts+=[(cx+sx*(W/2-r)+r*math.cos(math.radians(a0+i*7.5)),cz+sz*(Dp/2-r)+r*math.sin(math.radians(a0+i*7.5))) for i in range(13)]
    prof=[(0,-1.5)]+[(0.0,-.88)]+[(.28*(1-math.cos(t)),-.88+.28*math.sin(t)) for t in np.linspace(0,math.pi/2,7)[1:]]; T=[]
    c=np.array(pts); ce=np.array([cx,cz]); L=[]
    nrm=[]; k=0
    for sx,sz,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): nrm+=[(math.cos(math.radians(a0+i*7.5)),math.sin(math.radians(a0+i*7.5))) for i in range(13)]
    nrm=np.array(nrm)
    for d,y in prof: q=c-nrm*d; L.append(np.c_[q[:,0],np.full(len(q),y),q[:,1]])
    m=len(c)
    for a,b in zip(L,L[1:]):
        for i in range(m): j=(i+1)%m; T+=[[a[i],b[i],b[j]],[a[i],b[j],a[j]]]
    top=L[-1]
    for i in range(1,m-1): T.append([top[0],top[i+1],top[i]])
    P=np.array(T,float); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); mid=P.mean(1)-[cx,-1.2,cz]; f=(g*mid).sum(1)<0; P[f]=P[f][:,::-1]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); g/=np.linalg.norm(g,axis=1)[:,None]+1e-12
    return dict(name='plinth',home='site',t0=-1,tag='',h=0,P=P,N=np.repeat(g[:,None],3,1),U=None,C=np.broadcast_to(hx('#fbfafc'),(len(P),3)).copy(),gloss=.1,em=0,vert=False)
homes['site'].append(plinth())
G=60; gy=-1.5; gp=np.array([[[-G,gy,-G-7],[-G,gy,G-7],[G,gy,G-7]],[[-G,gy,-G-7],[G,gy,G-7],[G,gy,-G-7]]],float); gu=np.array([[[0,0],[0,1],[1,1]],[[0,0],[1,1],[1,0]]],float)
IM={}
def image(n,r): i=bpy.data.images.new(n,r,r,alpha=False,float_buffer=True); i.colorspace_settings.name='Non-Color'; IM[n]=i; return i
gi=image('ground',max(256,RES//2)); go=obj('ground',gp,np.full((2,3),252),material('g',gi)); go.data.uv_layers.new(name='lm').data.foreach_set('uv',gu.ravel())
ALL=[];LMO={};VO={};SCAF={'pegs','pits','props0','props1','props2','sand','scaffold'}
data={}
for h in ['site','front','f0','f1','f2','f3']:
    ps=[p for p in homes[h] if p['name']!='glass']; L=[p for p in ps if not p['vert']]; V=[p for p in ps if p['vert']]
    cat=lambda q,k:np.concatenate([p[k] for p in q])
    # build-time things would block light in the finished house, so they are lit but cast nothing
    lp=[p for p in L if p['tag'] not in SCAF]; lt=[p for p in L if p['tag'] in SCAF]
    if L:
        im=image(h,RES if h!='front' else RES//4); mt=material(h,im); P=cat(lp+lt,'P'); o=obj(h,P,cat(lp+lt,'C'),mt); LMO[h]=o; ALL.append((o,h))
        uvf=f'{WORK}uv_{h}.npy'
        import os
        if os.path.exists(uvf) and len(np.load(uvf))==len(P)*3: o.data.uv_layers.new(name='lm').data.foreach_set('uv',np.load(uvf).ravel())
        else:
            o.data.uv_layers.new(name='lm'); t=o.copy(); t.data=o.data.copy(); sc.collection.objects.link(t); bpy.context.view_layer.objects.active=t; [x.select_set(x==t) for x in sc.objects]
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); 
            import bmesh; bm=bmesh.from_edit_mesh(t.data); idl=bm.faces.layers.int.new('id'); 
            for i,f in enumerate(bm.faces): f[idl]=i
            crn=bm.loops.layers.int.new('c')
            for f in bm.faces:
                for j,l in enumerate(f.loops): l[crn]=j
            bmesh.update_edit_mesh(t.data); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(25),island_margin=0,area_weight=0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',margin_method='ADD',margin=2.2/2048,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
            q=t.data; ids=np.array([d.value for d in q.attributes['id'].data]); cs=np.array([d.value for d in q.attributes['c'].data]); uv=np.zeros(len(q.loops)*2); q.uv_layers['lm'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); R=np.zeros((len(P)*3,2)); ls=np.repeat(ids,3); assert len(ls)==len(cs); R[ls*3+cs]=uv; lost=len(P)-len(ids); np.save(uvf,R); o.data.uv_layers['lm'].data.foreach_set('uv',R.ravel()); a=P[:,1]-P[:,0]; ar=np.linalg.norm(np.cross(a,P[:,2]-P[:,0]),axis=1).sum()/2; u=R.reshape(-1,3,2); e=u[:,1]-u[:,0]; f=u[:,2]-u[:,0]; ua=np.abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]).sum()/2; print('UV',h,'m2',int(ar),'used',round(ua,2),'px/m at 2048',round(2048*math.sqrt(ua/ar),1),'lost',lost,flush=True); bpy.data.objects.remove(t)
        data[h]=lp+lt
    vs=[p for p in V if p['tag'] not in SCAF]; vt=[p for p in V if p['tag'] in SCAF]; cast=[p for p in vs if p['name'] not in('jaali','curtain','kolam')]
    if cast: ALL.append((obj(h+'_v',cat(cast,'P'),cat(cast,'C'),plain),h))
    for p in vs:
        if p['name']=='jaali': ALL.append((obj(h+'_j',p['P'],p['C'],jm,U=p['U']),h))
    if vs+vt:
        P=cat(vs+vt,'P'); N=cat(vs+vt,'N'); c=P.mean(1,keepdims=True); d=c-P; l=np.linalg.norm(d,axis=2,keepdims=True); Q=P+d*np.minimum(.16,.05/np.maximum(l,1e-6)*1.0+.04)+N*.006
        o=obj(h+'_s',Q,cat(vs+vt,'C'),plain); o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_shadow=False; ca=o.data.color_attributes.new('bk','FLOAT_COLOR','CORNER'); o.data.normals_split_custom_set((N.reshape(-1,3)[:,[0,2,1]]*[1,-1,1]).tolist()); VO[h]=o; ALL.append((o,h))
import pickle; pickle.dump({h:[{k:v for k,v in p.items()} for p in homes[h]] for h in homes},open(WORK+'pieces.pkl','wb'))
# lights
def lamp(kind,name,loc,rot=(0,0,0),**k): l=bpy.data.lights.new(name,kind); [setattr(l,a,b) for a,b in k.items()]; o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=rot; sc.collection.objects.link(o); return o
def sun(az,el,e,soft):  # az from the street side, + to the right
    a,b=math.radians(az),math.radians(el); from mathutils import Vector; d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b))); o=lamp('SUN','s',(0,0,30),energy=e*math.pi,angle=math.radians(soft)); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
S={'sunA':[sun(-48,26,1,5)],'sunB':[sun(28,54,1,5)],'sunC':[sun(58,20,1,6)],'open':[sun(35,58,.55,12)],'lamp':[],'ao':[],'sky':[]}
for l in D['lamps']:
    x,y,z=l['p']; big=l['w']<0; S['lamp'].append(lamp('POINT','p',(x,-z,y-(.05 if not big else 0)),energy=(26 if big else 15),shadow_soft_size=.16 if big else .07))
w.light_settings.distance=2.6
def mode(ch):
    for k,v in S.items():
        for o in v: o.hide_render=k!=ch
    bg.inputs[1].default_value={'sky':1.,'open':.85}.get(ch,0.)
    ap=ch=='open'
    for o,h in ALL: o.location.z=LIFT[h] if ap else 0
    bpy.context.view_layer.update()
for ch in CH:
    mode(ch); t0=time.time()
    for h in HOMES:
        for kind,o in (('lm',go if h=='ground' else LMO.get(h)),('v',None if h=='ground' else VO.get(h))):
            if o is None: continue
            BT='AO' if ch=='fill' else 'DIFFUSE'
            [x.select_set(False) for x in sc.objects]; o.select_set(True); bpy.context.view_layer.objects.active=o
            if kind=='lm':
                o.data.uv_layers.active=o.data.uv_layers['lm']; bpy.ops.object.bake(type=BT,target='IMAGE_TEXTURES'); im=IM[h]; a=np.zeros(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); np.save(f'{OUT}/{h}_{ch}.npy',a.reshape(im.size[1],im.size[0],4)[:,:,:3].mean(2).astype(np.float16))
            else:
                o.data.color_attributes.active_color=o.data.color_attributes['bk']; cy.samples=max(SPP,48); bpy.ops.object.bake(type=BT,target='VERTEX_COLORS'); cy.samples=SPP; a=np.zeros(len(o.data.loops)*4,np.float32); o.data.color_attributes['bk'].data.foreach_get('color',a); np.save(f'{OUT}/{h}_{ch}_v.npy',a.reshape(-1,4)[:,:3].mean(1).astype(np.float16))
    print(ch,round(time.time()-t0,1),'s',flush=True)
