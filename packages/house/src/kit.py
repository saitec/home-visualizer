# Small modelling kit in the house's own coordinates: x right, y up, z towards the road, metres.
import bpy,bmesh,json,math,os,random
import numpy as np
from mathutils import Matrix,Vector,Euler,noise
R=os.path.dirname(os.path.abspath(__file__))+'/../'; SPEC=json.load(open(R+'tex/spec.json'))
FLIP=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))   # house -> Blender
rnd=random.Random(11); ST=[Matrix.Identity(4)]; ZONE=['f0']; BINS={}; INST=[]; LAMPS=[]
S0=.014494; gx=lambda p:(p-451)*S0-9.144; gz=lambda p:(p-1854)*S0; S2=.017877; sx=lambda p:(p-343)*S2-9.144; sz=lambda p:(p-1592)*S2; LV=[.457,4.115,7.772,11.43]
class at:
    def __init__(s,x=0,y=0,z=0,ry=0,sc=1,rx=0,rz=0): s.m=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(sc,4)
    def __enter__(s): ST.append(ST[-1]@s.m)
    def __exit__(s,*a): ST.pop()
class zone:
    def __init__(s,z): s.z=z
    def __enter__(s): ZONE.append(s.z)
    def __exit__(s,*a): ZONE.pop()
def boxuv(P,N,size,off=(0,0)):   # flat projection from the side each face looks at, in metres
    a=np.abs(N); ax=np.where((a[:,1]>=a[:,0])&(a[:,1]>=a[:,2]),1,np.where(a[:,0]>a[:,2],0,2)); U=np.empty((len(P),P.shape[1],2),np.float32)
    for k,(i,j) in {0:(2,1),1:(0,2),2:(0,1)}.items(): m=ax==k; U[m,:,0]=P[m][:,:,i]*(-1 if k==0 else 1); U[m,:,1]=P[m][:,:,j]*(-1 if k==1 else 1)
    return U/size+np.array(off)
def emit(mat,bm,uv=None,off=True,smooth=40):
    """bm in local house coordinates -> stored as triangles with normals and uv"""
    bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.normal_update()
    for e in bm.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(smooth)
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); me.shade_smooth(); 
    for i,e in enumerate(me.edges): pass
    n=len(me.polygons); 
    if not n: bm.free(); bpy.data.meshes.remove(me); return
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); ix=np.empty(n*3,np.int32); me.loops.foreach_get('vertex_index',ix); P=co.reshape(-1,3)[ix].reshape(-1,3,3); N=np.empty(n*9,np.float32); 
    me.set_sharp_from_angle(angle=math.radians(smooth)); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3,3); F=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-12
    if uv is None: s=SPEC.get(mat,{}).get('size',1); U=boxuv(P,F,s,(rnd.random(),rnd.random()) if off else (0,0))
    else:
        l=bm.loops.layers.uv.get('uv'); U=np.array([[lp[l].uv[:] for lp in f.loops] for f in bm.faces],np.float32) if uv=='own' else uv(P,F)
    bm.free(); bpy.data.meshes.remove(me); M=np.array(ST[-1]); P=P@M[:3,:3].T+M[:3,3]; N=N@np.linalg.inv(M[:3,:3]); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-12
    BINS.setdefault((ZONE[-1],mat),[]).append((P.astype(np.float32),N.astype(np.float32),U.astype(np.float32)))
def raw(mat,P,N,U=None,C=None):
    F=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); F/=np.linalg.norm(F,axis=1,keepdims=True)+1e-12
    if U is None: U=boxuv(P,F,SPEC.get(mat,{}).get('size',1))
    BINS.setdefault((ZONE[-1],mat),[]).append((P.astype(np.float32),N.astype(np.float32),U.astype(np.float32)) if C is None else (P.astype(np.float32),N.astype(np.float32),U.astype(np.float32),C.astype(np.float32)))
def box(m,x0,x1,y0,y1,z0,z1,r=.003,seg=1,**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); d=[abs(x1-x0),abs(y1-y0),abs(z1-z0)]; c=[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]
    for v in bm.verts: v.co=Vector([v.co[i]*d[i]+c[i] for i in range(3)])
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(d)*.45),segments=seg,profile=.5,affect='EDGES')
    emit(m,bm,smooth=50 if seg>1 else 30,**k)
def lathe(m,prof,x=0,y=0,z=0,seg=28,**k):   # profile [(radius,height)...]
    bm=bmesh.new(); L=[]
    for r,h in prof: L.append([bm.verts.new((x+r*math.cos(i*math.tau/seg),y+h,z+r*math.sin(i*math.tau/seg))) for i in range(seg)] if r>1e-5 else [bm.verts.new((x,y+h,z))]*seg)
    for a,b in zip(L,L[1:]):
        for i in range(seg):
            j=(i+1)%seg; q=[]; [q.append(v) for v in (a[i],b[i],b[j],a[j]) if v not in q]
            if len(q)>2: 
                try: bm.faces.new(q)
                except ValueError: pass
    emit(m,bm,smooth=44,**k)
def cyl(m,r,h,x,y,z,seg=24,r2=None,e=.002): r2=r if r2 is None else r2; lathe(m,[(0,0),(max(r-e,0),0),(r,e),(r2,h-e),(max(r2-e,0),h),(0,h)],x,y,z,seg)
def ball(m,r,x,y,z,seg=16,sy=1): lathe(m,[(r*math.sin(i*math.pi/8),-r*sy*math.cos(i*math.pi/8)) for i in range(9)],x,y,z,seg)
def tube(m,pts,r,seg=8,**k):
    bm=bmesh.new(); L=[]; pts=[Vector(p) for p in pts]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); u=t.cross(Vector((0,1,0)) if abs(t.y)<.95 else Vector((1,0,0))).normalized(); v=t.cross(u); L.append([bm.verts.new(p+(u*math.cos(a*math.tau/seg)+v*math.sin(a*math.tau/seg))*r) for a in range(seg)])
    for a,b in zip(L,L[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i]))
    bm.faces.new(L[0][::-1]); bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); emit(m,bm,smooth=50,**k)
def cushion(m,w,d,h,x=0,y=0,z=0,ry=0,rx=0,rz=0,puff=.45,n=10,wr=.006,seed=None):   # a stuffed cushion: fat in the middle, soft corners, small creases
    s=rnd.random()*99 if seed is None else seed; bm=bmesh.new(); vs={}
    def P(u,v,t):
        e=lambda q:abs(q)**3.2; edge=max(0,1-e(u))*max(0,1-e(v)); k=(1-puff)+puff*((1-u*u)*(1-v*v))**.5; hh=h/2*(edge**.42)*k/(1) ; pin=1-.045*(1-abs(u))*(abs(v)>.6)-.0
        X=u*w/2*(1-.05*(1-v*v)*0-.035*v*v*abs(u)); Z=v*d/2*(1-.035*u*u*abs(v)); nn=noise.noise(Vector((X*7+s,Z*7,t*3)))*wr+noise.noise(Vector((X*19+s,Z*19,t)))*wr*.35
        return Vector((X,t*(hh+nn*edge),Z))
    g=[math.sin(math.pi/2*(i/n*2-1)) for i in range(n+1)]
    for t in(1,-1):
        V=[[None]*(n+1) for _ in g]
        for i,u in enumerate(g):
            for j,v in enumerate(g):
                e=i in(0,n) or j in(0,n)
                if e and (i,j) in vs: V[i][j]=vs[i,j]; continue
                p=P(u,v,t); p.y=0 if e else p.y; V[i][j]=bm.verts.new(p)
                if e: vs[i,j]=V[i][j]
        for i in range(n):
            for j in range(n): q=(V[i][j],V[i][j+1],V[i+1][j+1],V[i+1][j]); bm.faces.new(q if t>0 else q[::-1])
    with at(x,y,z,ry,1,rx,rz): emit(m,bm,smooth=180)
def pad(m,x0,x1,y0,y1,z0,z1,r=.05,puff=.02,n=9,wr=.004):   # upholstered block: rounded edges, slightly bulging faces
    d=(x1-x0,y1-y0,z1-z0); c=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); r=min(r,min(d)*.49); s=rnd.random()*50; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n,use_grid_fill=True)
    for v in bm.verts:
        p=v.co; q=[math.copysign(min(abs(p[i])**.8,1),p[i])*d[i]/2 for i in range(3)]; inn=[max(-d[i]/2+r,min(d[i]/2-r,q[i])) for i in range(3)]; o=Vector([q[i]-inn[i] for i in range(3)]); o=o.normalized()*r if o.length>1e-6 else o; b=Vector([(p[i] if abs(p[i])>.999 else 0)*puff*(1-p[(i+1)%3]**2)*(1-p[(i+2)%3]**2) for i in range(3)]); w=Vector(inn)+o+b; w+=w.normalized()*(noise.noise(Vector((w.x*5+s,w.y*5,w.z*5)))*wr); v.co=w+Vector(c)
    emit(m,bm,smooth=180)
def curtain(m,x0,x1,y0,y1,z,amp=.045,wave=.13,seed=0,axis='x',n=None,open_=1.,thin=0):   # hanging cloth with folds that open towards the hem
    w=x1-x0; n=n or max(10,int(abs(w)/.022)); bm=bmesh.new(); rows=9; V=[]; r0=random.Random(seed); ph=r0.random()*6; f2=r0.uniform(.6,.8)
    for j in range(rows+1):
        t=j/rows; row=[]
        for i in range(n+1):
            u=i/n; X=x0+w*u; q=X/wave*math.tau; a=amp*(.55+.6*t); zz=(math.sin(q+ph+.5*math.sin(X*4+seed))+.35*math.sin(q*f2+t*1.2+ph))*a; xx=X+math.cos(q+ph)*a*.35+(u-.5)*.03*t; p=(xx,y1+(y0-y1)*t,z+zz) if axis=='x' else (z+zz,y1+(y0-y1)*t,xx); row.append(bm.verts.new(p))
        V.append(row)
    for a,b in zip(V,V[1:]):
        for i in range(n): bm.faces.new((a[i],b[i],b[i+1],a[i+1]))
    emit(m,bm,smooth=180)
_lib={}
def asset(n,x,y,z,ry=0,sc=1,only=None,rx=0,rz=0,center=False,mats=None):
    """a scanned Poly Haven model, standing on (x,y,z)"""
    if n not in _lib:
        old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{R}assets/models/{n}/{n}.gltf'); new=[o for o in bpy.data.objects if o not in old]; _lib[n]=[(o.name,o.data,o.matrix_world.copy()) for o in new if o.type=='MESH']
        for o in new: bpy.data.objects.remove(o)
    P=[t for t in _lib[n] if only is None or any((t[0].endswith(k) if k[0]=='_' and len(k)==2 else k in t[0]) for k in only)]; c=Matrix.Identity(4)
    if center: q=[t[2]@v.co for t in P for v in list(t[1].vertices)[::7]]; c=Matrix.Translation((-(min(p.x for p in q)+max(p.x for p in q))/2,-(min(p.y for p in q)+max(p.y for p in q))/2,0))
    W=FLIP@ST[-1]@Matrix.Translation((x,y,z))@Euler((math.radians(rx),math.radians(ry),math.radians(rz)),'YXZ').to_matrix().to_4x4()@Matrix.Diagonal((sc,sc,sc,1) if not isinstance(sc,tuple) else (*sc,1))@FLIP.inverted()@c
    for nm,me,m in P: o=bpy.data.objects.new(f'{ZONE[-1]}|{nm}',me); o.matrix_world=W@m; bpy.context.scene.collection.objects.link(o); o['zone']=ZONE[-1]; o['asset']=n; INST.append(o)
def lamp(x,y,z,w,kind='spot',col=2700,size=.04,cone=95,to=(0,-1,0)): p=ST[-1]@Vector((x,y,z)); LAMPS.append(dict(p=p[:],w=w,k=kind,size=size,cone=cone,to=(ST[-1].to_3x3()@Vector(to)).normalized()[:],zone=ZONE[-1]))
# ---------- materials ----------
_m={}
def material(n,still=True):
    if n in _m: return _m[n]
    s=SPEC.get(n,{}); m=bpy.data.materials.new(n); _m[n]=m; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial')
    if n=='glass':
        t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.93,.96,.95,1); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.0; f=N('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; lp=N('ShaderNodeLightPath'); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(f.outputs[0],mu.inputs[0]); L(lp.outputs['Is Camera Ray'],mu.inputs[1]); x=N('ShaderNodeMixShader'); L(mu.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
    if n in('bulb','screenglow'): e=N('ShaderNodeEmission'); e.inputs[0].default_value=(1,.62,.3,1); e.inputs[1].default_value=8; e.name='E'; L(e.outputs[0],o.inputs[0]); return m
    b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],o.inputs[0]); b.inputs['Metallic'].default_value=s.get('metal',0); uv=N('ShaderNodeUVMap'); uv.uv_map='uv'; nor=None
    def tex(k,cs):
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{R}tex/{n}_{k}.jpg',check_existing=True); t.image.colorspace_settings.name=cs; L(uv.outputs[0],t.inputs[0]); return t
    if n=='vstone': a=N('ShaderNodeAttribute'); a.attribute_name='col'; L(a.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75
    elif s.get('tex'):
        L(tex('d','sRGB').outputs[0],b.inputs['Base Color']); L(tex('r','Non-Color').outputs[0],b.inputs['Roughness'])
        if s['nor']: nm=N('ShaderNodeNormalMap'); nm.uv_map='uv'; L(tex('n','Non-Color').outputs[0],nm.inputs['Color']); nor=nm
    else: b.inputs['Base Color'].default_value=(*s['col'],1); b.inputs['Roughness'].default_value=s['rough']
    if still and n in('wall','ceil','ext','trim','gold','accent','tan','door','ashlar','step','floor'):
        bv=N('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=.004
        if nor: L(nor.outputs[0],bv.inputs['Normal'])
        nor=bv
    if nor: L(nor.outputs[0],b.inputs['Normal'])
    if s.get('sheen'): b.inputs['Sheen Weight'].default_value=s['sheen']*.4; b.inputs['Sheen Roughness'].default_value=.4
    if s.get('cloth'): tr=N('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.8,.68,.5,1); x=N('ShaderNodeMixShader'); x.inputs[0].default_value=s['cloth']; L(b.outputs[0],x.inputs[1]); L(tr.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
    if n=='jaali':
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(R+'assets/jaali.png'); t.image.colorspace_settings.name='Non-Color'; L(uv.outputs[0],t.inputs[0]); g=N('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.45; L(t.outputs[0],g.inputs[0]); tr=N('ShaderNodeBsdfTransparent'); x=N('ShaderNodeMixShader'); L(g.outputs[0],x.inputs[0]); L(tr.outputs[0],x.inputs[1]); L(b.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0])
    return m
def flush():   # every zone and material becomes one mesh
    for (z,m),ps in BINS.items():
        P=np.concatenate([p[0] for p in ps]); N=np.concatenate([p[1] for p in ps]); U=np.concatenate([p[2] for p in ps]); n=len(P); me=bpy.data.meshes.new(f'{z}|{m}'); me.vertices.add(n*3); Q=P.reshape(-1,3); me.vertices.foreach_set('co',np.c_[Q[:,0],-Q[:,2],Q[:,1]].astype(np.float32).ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index',np.arange(n*3,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32)); me.uv_layers.new(name='uv').data.foreach_set('uv',U.reshape(-1).astype(np.float32)); me.update(); me.validate()
        if len(ps[0])>3: c=np.concatenate([p[3] for p in ps]).reshape(-1,3); a=me.color_attributes.new('col','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel())
        if len(me.loops)==n*3: q=N.reshape(-1,3); me.normals_split_custom_set(np.c_[q[:,0],-q[:,2],q[:,1]].tolist())
        me.materials.append(material(m)); o=bpy.data.objects.new(f'{z}|{m}',me); o['zone']=z; o['mat']=m; bpy.context.scene.collection.objects.link(o)
