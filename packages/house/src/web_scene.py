# The website's scene: what gets lit and downloaded. Writes out/web.pkl and out/bake.blend
from scene import *
import furnish,pickle,rooms as RM
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
reset(); t0=time.time(); _f=furnish.flush; 
import kit; furnish.flush=lambda:None; furnish.everything()
FLATS={'wall','ceil','ext','accent','tan','trim','gold','bound','ashlar','floor','step','paving','grass','earth','road','conc'}
NOLIGHT={'glass','bulb'}
XC=sorted({v for r in RM.ROOMS[:-1] for v in r[2:4] if abs(v)<8.9}); ZC=sorted({v for r in RM.ROOMS[:-1] for v in r[4:6] if -23<v<-.9})
def cut(A,ax,c):   # split triangles that cross a room border. A: (n,3,k) with position first
    d=A[:,:,ax]-c; s=np.where(d>1e-4,1,np.where(d<-1e-4,-1,0)); x=(s.max(1)>0)&(s.min(1)<0)
    if not x.any(): return A
    out=[A[~x]]; T=A[x]; S=s[x]; D=d[x]
    for i in range(3):   # rotate so vertex 0 is alone on its side (or on the plane)
        pass
    new=[]
    for tr,ss,dd in zip(T,S,D):
        for k in range(3):
            a,b,c_=ss[k],ss[(k+1)%3],ss[(k+2)%3]
            if a!=0 and b!=a and c_!=a: break
        q=[tr[k],tr[(k+1)%3],tr[(k+2)%3]]; e=[dd[k],dd[(k+1)%3],dd[(k+2)%3]]
        if ss[(k+1)%3]==0: m=q[0]+(q[2]-q[0])*(e[0]/(e[0]-e[2])); new+=[[q[0],q[1],m],[q[1],q[2],m]]; continue
        if ss[(k+2)%3]==0: m=q[0]+(q[1]-q[0])*(e[0]/(e[0]-e[1])); new+=[[q[0],m,q[2]],[m,q[1],q[2]]]; continue
        m1=q[0]+(q[1]-q[0])*(e[0]/(e[0]-e[1])); m2=q[0]+(q[2]-q[0])*(e[0]/(e[0]-e[2])); new+=[[q[0],m1,m2],[m1,q[1],q[2]],[m1,q[2],m2]]
    return np.concatenate(out+[np.array(new,np.float32)])
def fine(A,t,rounds=9,tag=None):   # split long edges so light saved in the points can change along them
    for _ in range(rounds):
        P=A[:,:,:3]; L=np.linalg.norm(P-np.roll(P,-1,1),axis=2); k=L.argmax(1); x=L.max(1)>t
        if not x.any(): break
        T=A[x]; tag=None if tag is None else np.concatenate([tag[~x],tag[x],tag[x]]); i=np.arange(len(T)); kk=k[x]; a,b,c=T[i,kk],T[i,(kk+1)%3],T[i,(kk+2)%3]; m=(a+b)/2; A=np.concatenate([A[~x],np.stack([a,m,c],1),np.stack([m,b,c],1)])
    return A if tag is None else (A,tag)
FL={}; VT={}; NL={}
for (z,m),ps in BINS.items():
    for p in ps:
        P,N,U=p[:3]; C=p[3] if len(p)>3 else None; A=np.concatenate([P,N,U]+([C] if C is not None else []),2); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(g,axis=1); A=A[ar>1e-9]; g=g[ar>1e-9]; ar=ar[ar>1e-9]
        if not len(A): continue
        if not SPEC.get(m,{}).get('tex') and m!='jaali': A[:,:,6:8]=0
        if m in NOLIGHT: NL.setdefault((z,m),[]).append(A[:,:,:8]); continue
        d=A[:,:,:3].reshape(-1,3); d=d.max(0)-d.min(0); fl=(np.abs(g).max(1)/ar>.975); big=len(ps)==1 and len(A)>400 or d.max()>7
        rug=m.startswith('rug') or m=='jute'
        L=rug or m in FLATS and (ar[fl].sum()/ar.sum()>.8) if big or m in('wall','ceil','ext','floor','trim','gold','accent','bound') else (d.max()>=.7 and sorted(d)[1]>=.4 and m not in('door','linenw','linen') and ar[fl].sum()/ar.sum()>.8 and ar.mean()>.004 and C is None)
        (FL if L else VT).setdefault((z,m),[]).append(A if L else fine(A,dict(linenw=.12,linen=.12,rust=.12,ochre=.12,green=.12,boucle=.12,curtain=.2,drape=.2,taupe=.14,bluelinen=.14,dark_cloth=.14,greyhide=.16,rusthide=.16).get(m,.45 if m in('door','step','brass') else .3)))
def weld(A):   # shared corners become one point
    k=np.round(A.reshape(-1,A.shape[2])*np.array(([2000]*3+[60]*3+[2000]*2+[100]*9)[:A.shape[2]])).astype(np.int64); _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); u,first=np.unique(inv,return_index=True); o=np.argsort(first); r=np.empty_like(o); r[o]=np.arange(len(o)); return A.reshape(-1,A.shape[2])[i[o]],r[inv].reshape(-1,3)
def keyof(A): P=A[:,:,:3]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-12; k=np.c_[np.round(P.mean(1)*400),np.round(g*4)].astype(np.int64); return (k*np.array([73856093,19349663,83492791,2654435761,40503,9176501])).sum(1)
HID={}
if os.path.exists(R+'out/hidden.pkl') and 'all' not in sys.argv: HID=pickle.load(open(R+'out/hidden.pkl','rb')); print('hidden faces known')
seen=lambda z,A,m='':A[~np.isin(keyof(A),HID[z])] if z in HID and m not in('curtain','drape') else A   # cloth is one sheet: never judge it by its back
# ---- flat things: charts for the light pictures ----
DENS={'f0':34,'f1':27,'f2':27,'f3':10,'out':11}; W={'f0':2048,'f1':2048,'f2':2048,'f3':1024,'out':1024}
def charts(z):
    items=[]; allA=[]
    for (zz,m),ps in FL.items():
        if zz!=z: continue
        for A in ps:
            A=A[:,:,:8]
            if z in('f0','f1','f2'):
                for c in XC: A=cut(A,0,c)
                for c in ZC: A=cut(A,2,c)
            A=seen(z,A)
            if not len(A): continue
            P=A[:,:,:3]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ok=np.linalg.norm(g,axis=1)>1e-9; A,P,g=A[ok],P[ok],g[ok]; g/=np.linalg.norm(g,axis=1,keepdims=True); ax=np.abs(g).argmax(1); sg=g[np.arange(len(g)),ax]>0; small=len(A)<=60 or m.startswith('rug') or m=='jute'
            off=np.zeros(len(A),np.int64) if small else np.round((P[:,:,:].mean(1)[np.arange(len(A)),ax])/.05).astype(np.int64)*0+np.round(np.einsum('ij,ij->i',g,P[:,0])/.02).astype(np.int64)
            key=ax*2+sg+off*8; q=np.round(P*500).astype(np.int64); vk=np.c_[q.reshape(-1,3),np.repeat(key,3)]; _,vi=np.unique(vk,axis=0,return_inverse=True); vi=vi.reshape(-1,3); n=vi.max()+1
            G=coo_matrix((np.ones(len(A)*2),(np.r_[vi[:,0],vi[:,0]],np.r_[vi[:,1],vi[:,2]])),shape=(n,n)); _,lab=connected_components(G,directed=False); lab=lab[vi[:,0]]; items.append((m,A,ax,lab))
    R=[]; thin={}; gone=[np.zeros(len(it[1]),bool) for it in items]
    for ii,(m,A,ax,lab) in enumerate(items):
        o=np.argsort(lab,kind='stable'); s=np.flatnonzero(np.r_[True,np.diff(lab[o])>0]); 
        for a,b in zip(s,np.r_[s[1:],len(o)]):
            t=o[a:b]; k=ax[t[0]]; i,j=((2,1),(0,2),(0,1))[k]; p=A[t][:,:,[i,j]]; lo=p.reshape(-1,2).min(0); d=p.reshape(-1,2).max(0)-lo
            if d.min()<.13 and z!='out' or d.max()<.3: thin.setdefault((m,),[]).append(A[t]); gone[ii][t]=True   # slivers do better with light in their points
            else: R.append([ii,t,i,j,lo,d])
    for (m,),ps in thin.items(): VT.setdefault((z,m),[]).append(fine(np.concatenate(ps),.3 if m not in('door','step') else .5))
    def pack(D):
        H=[]; pad=2; size=W[z]
        rs=[(max(1,math.ceil(r[5][0]*D))+pad*2,max(1,math.ceil(r[5][1]*D))+pad*2) for r in R]; rot=[h>w for w,h in rs]; q=[(max(a),min(a)) for a in rs]; order=sorted(range(len(q)),key=lambda i:(-q[i][1],-q[i][0])); pos=[None]*len(q); sky=np.zeros(size,int)
        # shelves with a skyline: good enough for walls and boards
        shelves=[]; y=0
        for i in order:
            w,h=q[i]
            if w>size: return None
            for s in shelves:
                if s[1]>=h and s[2]+w<=size and (s[1]<=h*1.35+3 or s[2]>0): pos[i]=(s[2],s[0]); s[2]+=w; break
            else:
                if y+h>size: return None
                shelves.append([y,h,w]); pos[i]=(0,y); y+=h
        return pos,rot
    D=DENS[z]; r=pack(D)
    while r is None: D*=.96; r=pack(D)
    pos,rot=r; UV=[np.zeros((len(A),3,2),np.float32) for _,A,_,_ in items]
    for (ii,t,i,j,lo,d),(px,py),ro in zip(R,pos,rot):
        p=(items[ii][1][t][:,:,[i,j]]-lo)*D+2+.0; d2=np.array([max(1,math.ceil(d[0]*D)),max(1,math.ceil(d[1]*D))]); p=2+(p-2)*(d2/np.maximum(d*D,1e-6)) if min(d*D)<1 else p
        if ro: p=p[:,:,::-1]
        UV[ii][t]=(p+np.array([px,py]))/W[z]
    print(z,'light picture',W[z],'px, density %.1f px/m, %d charts'%(D,len(R)),flush=True)
    by={}
    for (m,A,_,_),u,g_ in zip(items,UV,gone):
        if (~g_).any(): by.setdefault(m,[]).append(np.concatenate([A,u],2)[~g_])
    return {m:np.concatenate(v) for m,v in by.items()}
def weldl(A):
    k=np.round(A.reshape(-1,10)*np.array([2000]*3+[60]*3+[2000]*2+[W_*4]*2)).astype(np.int64); _,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); u,first=np.unique(inv,return_index=True); o=np.argsort(first); r=np.empty_like(o); r[o]=np.arange(len(o)); return A.reshape(-1,10)[i[o]],r[inv].reshape(-1,3)
WEB={'L':{},'V':{},'S':{},'N':{},'tex':{},'mesh':{}}
for z in('f0','f1','f2','f3','out'):
    W_=W[z]; ch=charts(z)
    for m,A in ch.items(): WEB['L'][z,m]=weldl(A)
for (z,m),ps in VT.items():
    A=seen(z,np.concatenate(ps),m)
    if len(A): WEB['V'][z,m]=weld(A)
for k,ps in NL.items(): WEB['N'][k]=weld(np.concatenate(ps))
# ---- scans: lighter copies ----
TREE={'jacaranda_tree','island_tree_02'}; use={}; TREES=[]
for o in INST:
    if o['asset'] in TREE: TREES.append((o['asset'],[list(r) for r in FLIP.inverted()@o.matrix_world@FLIP])); continue
    use.setdefault(o.data.name,[]).append(o)
PL=('plant','pachira','calathea','anthurium','fern','shrub','periwinkle'); inv=FLIP.inverted()
for nme,obs in use.items():
    me=obs[0].data; a=obs[0]['asset']; sz=max((o.dimensions.length for o in obs)); tri=sum(len(p.vertices)-2 for p in me.polygons); pl=any(q in a for q in PL); leafy=pl and not any(q in obs[0].name for q in('pot','dirt','ground','pebbles','stem','bark'))
    tgt=min(4600,max(260,3300*sz**.8)); tgt=min(tgt*2,6500) if leafy else tgt; tgt=min(tgt,600) if any(q in obs[0].name for q in('pebbles','dirt','ground','pot_','_pot','stem')) else tgt; tgt=min(tgt,900) if 'periwinkle' in a else tgt
    if a in('dining_chair_02',): tgt=2600
    if a in('ArmChair_01','ClassicConsole_01','modern_wooden_cabinet','Chandelier_03','modern_coffee_table_02'): tgt=8000
    o=bpy.data.objects.new('tmp',me.copy()); bpy.context.scene.collection.objects.link(o)
    if tri>tgt*1.15:
        if leafy and tri>tgt*4:   # too many leaves: keep whole leaves, fewer of them, a little larger
            bm=bmesh.new(); bm.from_mesh(o.data); seen=set(); comps=[]
            for f in bm.faces:
                if f.index in seen: continue
                st=[f]; seen.add(f.index); c=[]
                while st:
                    q=st.pop(); c.append(q)
                    for e in q.edges:
                        for h in e.link_faces:
                            if h.index not in seen: seen.add(h.index); st.append(h)
                comps.append(c)
            keep=max(.3,(tgt*2.5)/tri); r=random.Random(1); dele=[]
            if len(comps)>40:
                for c in comps:
                    if r.random()>keep: dele+=c
                    else:
                        vs={v for f in c for v in f.verts}; ct=sum((v.co for v in vs),Vector())/len(vs)
                        for v in vs: v.co=ct+(v.co-ct)*min(1.5,keep**-.38)
                bmesh.ops.delete(bm,geom=dele,context='FACES')
            bm.to_mesh(o.data); bm.free(); tri=sum(len(p.vertices)-2 for p in o.data.polygons)
        md=o.modifiers.new('d','DECIMATE'); md.ratio=min(1,tgt/max(tri,1)); dg=bpy.context.evaluated_depsgraph_get(); m2=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); 
    else: m2=o.data
    m2.calc_loop_triangles(); m2.shade_smooth(); m2.set_sharp_from_angle(angle=math.radians(180 if leafy else 48)); nt=len(m2.loop_triangles); vi=np.empty(nt*3,np.int32); m2.loop_triangles.foreach_get('vertices',vi); li=np.empty(nt*3,np.int32); m2.loop_triangles.foreach_get('loops',li); mi=np.empty(nt,np.int32); m2.loop_triangles.foreach_get('material_index',mi); co=np.empty(len(m2.vertices)*3,np.float32); m2.vertices.foreach_get('co',co); nn=np.empty(len(m2.loops)*3,np.float32); m2.corner_normals.foreach_get('vector',nn); uv=np.empty(len(m2.loops)*2,np.float32); m2.uv_layers[0].data.foreach_get('uv',uv)
    co=co.reshape(-1,3); nn=nn.reshape(-1,3); F=np.array(inv)[:3,:3]; A=np.concatenate([(co@F.T)[vi],(nn@F.T)[li],uv.reshape(-1,2)[li]],1).reshape(-1,3,8)
    MI=mi
    if not leafy: A,MI=fine(A,max(.2,.2/max(1e-3,obs[0].matrix_world.to_scale()[0])),5,mi)
    mats=[]
    for s in o.material_slots:
        mt=s.material; info={'name':mt.name,'alpha':False}
        for n in mt.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image: 
                f=bpy.path.abspath(n.image.filepath); k='d' if any(q in f for q in('_diff','_col','_albedo')) else 'n' if '_nor' in f else 'a' if any(q in f for q in('_arm','_rough','_metal','_ao')) else 'x'; info.setdefault(k,f)
            if n.type=='BSDF_PRINCIPLED': info['col']=list(n.inputs[0].default_value)[:3]; info['r']=n.inputs['Roughness'].default_value; info['m']=n.inputs['Metallic'].default_value; info['alpha']=bool(n.inputs['Alpha'].links)
            if n.type=='BSDF_PRINCIPLED' and n.inputs['Transmission Weight'].default_value>.5: info['glass']=True
        mats.append(info)
    for q in sorted(set(mi)):
        V,I=weld(A[MI==q] if len(set(mi))>1 else A); k=f'{nme}#{q}'; WEB['mesh'][k]=dict(V=V,I=I,mat=mats[q] if q<len(mats) else {},asset=a,leafy=leafy)
        for o_ in obs: WEB['S'].setdefault((o_['zone'],k),[]).append(np.array(inv@o_.matrix_world@FLIP,np.float32))
    bpy.data.objects.remove(o)
WEB['trees']=TREES; WEB['lamps']=LAMPS; WEB['W']=W
v=lambda k:sum(len(q[0]) for q in WEB[k].values()); sc_=sum(len(WEB['mesh'][n]['V'])*len(m) for (z,n),m in WEB['S'].items())
print('points: flat %dk, small %dk, scans %dk placed (%dk kept once)'%(v('L')/1e3,v('V')/1e3,sc_/1e3,sum(len(m['V']) for m in WEB['mesh'].values())/1e3)); pickle.dump(WEB,open(R+'out/web.pkl','wb')); print('done %.0fs'%(time.time()-t0))
