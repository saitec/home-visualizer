# Works out the soft light once. python bake.py KIND(day|eve|test) SPP ZONES : flat things into pictures, everything else into its points.
# Day: bounced light from sun + sky, plus direct light from the sky. Direct sun is left out, because the website draws that itself, sharp.
import sys; from scene import *
import pickle
kind,spp,zones=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','); OUT=R+os.environ.get('DEST','out/bake/'); os.makedirs(OUT,exist_ok=True); q=float(os.environ.get('SCALE','1'))
W=pickle.load(open(R+'out/web_locked.pkl','rb')); reset(); sc=bpy.context.scene; LAMPS[:]=W['lamps']; light('day' if kind=='ao' else kind); c=sc.cycles; c.max_bounces=8; c.diffuse_bounces=7; c.use_adaptive_sampling=False; c.samples=spp; c.use_denoising=False; c.sample_clamp_indirect=6; bk=sc.render.bake; bk.use_pass_color=False; bk.margin=0; bk.use_clear=True
from PIL import Image
def avg(p):
    a=np.asarray(Image.open(p).convert('RGBA').resize((64,64)),np.float32)/255; w=a[:,:,3:]+1e-3; return ((a[:,:,:3]**2.2*w).sum((0,1))/w.sum()).tolist()
_c={}
def mat(key,col,alpha=None,cloth=0,vcol=False,glass=False):
    if key in _c: return _c[key]
    m=bpy.data.materials.new(key); _c[key]=m; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); d=N('ShaderNodeBsdfDiffuse'); s=d
    if glass: d=N('ShaderNodeBsdfTransparent'); d.inputs[0].default_value=(.93,.96,.95,1); nt.links.new(d.outputs[0],o.inputs[0]); return m
    d.inputs[0].default_value=(*[min(.82,v) for v in col],1)
    if cloth: t=N('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(.8,.68,.5,1); x=N('ShaderNodeMixShader'); x.inputs[0].default_value=cloth; nt.links.new(d.outputs[0],x.inputs[1]); nt.links.new(t.outputs[0],x.inputs[2]); s=x
    if alpha:
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(alpha,check_existing=True); u=N('ShaderNodeUVMap'); u.uv_map='uv'; nt.links.new(u.outputs[0],t.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.45; nt.links.new(t.outputs['Color' if 'jaali' in alpha else 'Alpha'],g.inputs[0]); nt.links.new(g.outputs[0],x.inputs[0]); nt.links.new(tr.outputs[0],x.inputs[1]); nt.links.new(s.outputs[0],x.inputs[2]); s=x
    nt.links.new(s.outputs[0],o.inputs[0]); t=N('ShaderNodeTexImage'); t.name='TARGET'; nt.nodes.active=t; return m
def house(m):
    s=SPEC.get(m,{}); col=avg(f'{R}tex/{m}_d.jpg') if s.get('tex') else s.get('col',[.5]*3); return mat('H'+m,col,R+'assets/jaali.png' if m=='jaali' else None,s.get('cloth',0),glass=m=='glass')
def obj(name,parts,lm=False):   # parts: (V,I,material)
    n=0; Vs=[];Is=[];Ms=[];ml=[]
    for V,I,m in parts:
        I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,2]!=I[:,0])]
        if m not in ml: ml.append(m)
        Vs.append(V if lm else V[:,:8]); Is.append(I+n); Ms.append(np.full(len(I),ml.index(m),np.int32)); n+=len(V)
    V=np.concatenate(Vs); I=np.concatenate(Is); M=np.concatenate(Ms); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.c_[V[:,0],-V[:,2],V[:,1]].astype(np.float32).ravel()); me.loops.add(len(I)*3); me.loops.foreach_set('vertex_index',I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start',np.arange(0,len(I)*3,3,dtype=np.int32)); me.polygons.foreach_set('material_index',M); me.uv_layers.new(name='uv').data.foreach_set('uv',V[I.ravel(),6:8].astype(np.float32).ravel())
    if lm: me.uv_layers.new(name='lm').data.foreach_set('uv',V[I.ravel(),8:10].astype(np.float32).ravel()); me.uv_layers.active=me.uv_layers['lm']
    else: me.color_attributes.new('light','FLOAT_COLOR','POINT'); me.color_attributes.active_color_index=0
    for m in ml: me.materials.append(m)
    me.update(calc_edges=True); me.validate(); me.normals_split_custom_set_from_vertices(np.c_[V[:,3],-V[:,5],V[:,4]].tolist()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def scans(z):
    r=[]
    for (zz,n),Ms in sorted(W['S'].items()):
        if zz!=z: continue
        m=W['mesh'][n]; t=m['mat']; mt=mat('S'+n,avg(t['d']) if t.get('d') else t.get('col',[.5]*3),t['d'] if t.get('alpha') and t.get('d') else None,.25 if m['leafy'] else 0)
        for M in Ms: V=m['V'].copy(); V[:,:3]=V[:,:3]@M[:3,:3].T+M[:3,3]; k=V[:,3:6]@np.linalg.inv(M[:3,:3]); V[:,3:6]=k/(np.linalg.norm(k,axis=1,keepdims=True)+1e-9); r.append((V,m['I'],mt))
    return r
O={}
for z in('f0','f1','f2','f3','out'):
    L=[(V,I,house(m)) for (zz,m),(V,I) in W['L'].items() if zz==z]; P=[(V,I,house(m)) for (zz,m),(V,I) in W['V'].items() if zz==z]+scans(z); G=[(np.c_[V],I,house('glass')) for (zz,m),(V,I) in W['N'].items() if zz==z and m=='glass']
    if L: O[z,'L']=obj(z+'L',L,True)
    if P: O[z,'V']=obj(z+'V',P)
    if G: O[z,'G']=obj(z+'G',G)
sun=bpy.data.objects.get('sun'); bg=sc.world.node_tree.nodes['BG']; sc.world.cycles.sampling_method='MANUAL'; sc.world.cycles.sample_map_resolution=1024
def run(o,target,ty,dr,ind,wd):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bk.use_pass_direct=dr; bk.use_pass_indirect=ind; bk.target=target; (bpy.ops.object.bake(type='AO',use_clear=True,margin=0,target=target) if kind=='ao' else bpy.ops.object.bake(type='DIFFUSE',pass_filter=({'DIRECT'} if dr else set())|({'INDIRECT'} if ind else set()),use_clear=True,margin=0,target=target))
sc.world.light_settings.distance=.7
for z in zones:
    for k in 'LV':
        o=O.get((z,k)); 
        if not o: continue
        t=time.time(); tot=None; c.samples=spp if k=='L' else int(spp*1.6)
        if k=='L':
            w=int(W['W'][z]*q); im=bpy.data.images.new(z+kind,w,w,alpha=True,float_buffer=True)
            for m in o.data.materials: m.node_tree.nodes['TARGET'].image=im
            get=lambda:(lambda a:(im.pixels.foreach_get(a),a.reshape(w,w,4).copy())[1])(np.empty(w*w*4,np.float32)); tg='IMAGE_TEXTURES'
        else: at_=o.data.color_attributes['light']; get=lambda:(lambda a:(o.data.color_attributes['light'].data.foreach_get('color',a),a.reshape(-1,4).copy())[1])(np.empty(len(o.data.vertices)*4,np.float32)); tg='VERTEX_COLORS'
        for dr,ind in ([(True,False),(False,True)] if kind=='day' else [(True,True)]):
            if kind=='day': sun.hide_render=dr
            run(o,tg,k,dr,ind,w if k=='L' else 0); a=get(); tot=a if tot is None else tot+a
            if k=='V' and not dr: pass
        np.save(f'{OUT}{z}{k}_{kind}.npy',tot[...,:3].astype(np.float16) if k=='V' else tot.astype(np.float16)); print('BAKED',z,k,kind,'%.0fs'%(time.time()-t),'mean',tot[...,:3].mean(),flush=True)
