# Packs shapes and saved light for the website. python export.py [geo] [light]
import sys,os,json,pickle,gzip,numpy as np
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,R+'src'); OUT=R+'web/g/'; os.makedirs(OUT,exist_ok=True)
W=pickle.load(open(R+'out/web_locked.pkl','rb')); Z=['f0','out','f1','f2','f3']; LG=(-10.,3.2)   # light is kept as stops, from 2^-10 to 2^3.2
SCT=json.load(open(R+'out/scantex.json')); from kit import SPEC; import shell; SPEC={k:{a:(list(map(float,b)) if a=='col' else b) for a,b in v.items()} for k,v in SPEC.items()}; BK=os.environ.get('BK','out/bake/')
def cols(a):   # one column after another, as differences: squeezes far better
    a=np.asarray(a); d=a.copy(); d[1:]=a[1:]-a[:-1]; 
    if d.dtype.itemsize==2: b=d.view(np.uint8).reshape(-1,2); return b[:,0].tobytes()+b[:,1].tobytes()
    return d.tobytes()
class Bin:
    def __init__(s): s.p=[]; s.n=0
    def add(s,b): o=s.n; s.p.append(b); s.n+=len(b); return o
    def save(s,f): b=gzip.compress(b''.join(s.p),9); open(f,'wb').write(b); return len(b)
def pack(B,V,I,lm=False,col=False):
    P=V[:,:3]; lo=P.min(0); sc=float(max((P.max(0)-lo).max(),1e-4)/65535); q=np.round((P-lo)/sc).astype(np.uint16); N=np.round(V[:,3:6]/(np.linalg.norm(V[:,3:6],axis=1,keepdims=True)+1e-9)*127).astype(np.int8); U=V[:,6:8]; ulo=U.min(0); us=float(max((U.max(0)-ulo).max(),1e-6)/65535); u=np.round((U-ulo)/us).astype(np.uint16)
    # triangles are renumbered in order of use so neighbours sit together
    o=B.add(b''.join(cols(q[:,k]) for k in range(3))+b''.join(cols(N[:,k]) for k in range(3))+b''.join(cols(u[:,k]) for k in range(2))+(b''.join(cols(np.round(V[:,8+k].clip(0,1)*65535).astype(np.uint16)) for k in range(2)) if lm else b'')+(b''.join(cols(np.round(V[:,8+k].clip(0,1)**.4545*255).astype(np.uint8)) for k in range(3)) if col else b''))
    i=I.astype(np.int64).ravel(); d=np.diff(i,prepend=0); zz=((d<<1)^(d>>63)).astype(np.uint32); b=zz.view(np.uint8).reshape(-1,4); oi=B.add(b''.join(b[:,k].tobytes() for k in range(3)))
    r=lambda x:[round(float(v),6) for v in x]
    return dict(o=o,n=len(V),i=oi,c=len(i),lo=r(lo),s=float('%.7g'%sc),ulo=r(ulo),us=float('%.7g'%us),r=round(float(np.linalg.norm(P-(P.min(0)+P.max(0))/2,axis=1).max()),3))
def enc(a): return np.round((np.log2(np.maximum(a,2**LG[0]))-LG[0])/(LG[1]-LG[0])*255).clip(0,255).astype(np.uint8)
SOFT={'linen','linenw','boucle','rust','ochre','green','curtain','drape','taupe','bluelinen','dark_cloth','greyhide','rusthide','wall','ceil','ext','trim','accent','tan'}
def tidy(c,ok):   # cleans the grain, one patch of wall at a time, so a bright patch never lends its light to the dark one stored next to it
    from scipy import ndimage as nd; import oidn_rgb
    lab,n=nd.label(nd.binary_closing(ok,np.array([[0,1,0],[1,1,1],[0,1,0]])),np.ones((3,3))); near,i=nd.distance_transform_edt(~ok,return_distances=True,return_indices=True); own=lab[i[0],i[1]]; own[near>5]=0
    out=np.full(c.shape,1.,np.float32); size=np.ones(c.shape[:2],np.float32); much=np.zeros(c.shape[:2],np.float32); av=lambda x,w,s,W_:nd.uniform_filter(x*w,s,mode='constant')/np.maximum(W_,1e-6)
    for k,sl in enumerate(nd.find_objects(own),1):
        if sl is None: continue
        me=own[sl]==k; w=(lab[sl]==k)&ok[sl]; q=c[sl]; l=q.mean(2)*w
        g=lambda s:nd.uniform_filter(l,s,mode='constant')/np.maximum(nd.uniform_filter(w.astype(np.float32),s,mode='constant'),1e-6)
        w=w&~(g(5)<g(41)*(.17 if min(w.sum(1).max(),w.sum(0).max())<64 else .07)); f=w.astype(np.float32)   # corners buried inside a neighbouring wall are pitch dark: leave them out so they don't draw black lines
        if f.sum()<2: out[sl][me]=1; size[sl][me]=2**LG[0]*4; continue
        W5=nd.uniform_filter(f,5,mode='constant'); m=np.stack([av(q[...,j],f,5,W5) for j in range(3)],2); q=np.where(w[...,None],np.minimum(q,m*6+.002),0)   # tame single sparks
        sh=min(f.sum(1).max(),f.sum(0).max()); much[sl][me]=.9 if sh<64 else 0
        if sh<64:   # a narrow beam has too few dots for the cleaner to judge, so its light is evened out along its length first
            t=1-sh/64; r=(2.2+t*2,2.5+t*9) if w.shape[1]>w.shape[0] else (2.5+t*9,2.2+t*2); r=tuple(min(v,max(1.2,n_*.35)) for v,n_ in zip(r,w.shape)); W_=nd.gaussian_filter(f,r,mode='constant'); q=np.where(w[...,None],np.stack([nd.gaussian_filter(q[...,j]*f,r,mode='constant') for j in range(3)],2)/np.maximum(W_,1e-9)[...,None],0)
        else:   # where most of a wall is buried in another, too few dots are left to judge: or the grain is as strong as the light itself, lean on the wider neighbourhood, after cleaning
            den=nd.uniform_filter(f,15,mode='constant'); inn=nd.uniform_filter(np.ones_like(f),15,mode='constant'); l2=q.mean(2)*w; W9=np.maximum(nd.uniform_filter(f,9,mode='constant'),1e-6); m9=nd.uniform_filter(l2,9,mode='constant')/W9; rel=np.sqrt(np.maximum(nd.uniform_filter(l2*l2,9,mode='constant')/W9-m9*m9,0))/np.maximum(m9,1e-6); b=nd.uniform_filter(np.maximum(np.clip((.62-den/np.maximum(inn,.05))/.2,0,1),np.clip((rel-.7)/.35,0,.95)),7)[...,None]
            much[sl][me]=b[...,0][me]
        full=q.copy(); have=w.copy()
        soft_=np.stack([nd.gaussian_filter(q[...,j]*f,3,mode='constant') for j in range(3)],2)/np.maximum(nd.gaussian_filter(f,3,mode='constant'),1e-6)[...,None]; grain=(q[w]/np.maximum(soft_[w],1e-7)).clip(0,6) if sh>=64 else np.ones((1,3)); dice=np.random.default_rng(k)   # gaps get the same grain, or the cleaner takes the real grain for a pattern
        for r in(1.,2,4,8,16,40):   # fill the gaps from this patch's own light
            if have[me].all(): break
            W_=nd.gaussian_filter(f,r,truncate=3,mode='constant'); t=np.stack([nd.gaussian_filter(q[...,j]*f,r,truncate=3,mode='constant') for j in range(3)],2)/np.maximum(W_,1e-9)[...,None]; x=~have&(W_>.01); full[x]=t[x]*grain[dice.integers(0,len(grain),x.sum())]; have|=x
        full[~have]=q[w].mean(0); sc=max(float(q[w].mean()),2**LG[0]); out[sl][me]=(full/sc)[me]; size[sl][me]=sc
    d=np.maximum(oidn_rgb.run(np.ascontiguousarray(out)),1e-6)
    for k,sl in enumerate(nd.find_objects(own),1):   # faint clouds the cleaner leaves on big plain walls: evened out, while real edges of light stay
        if sl is None or min(d[sl].shape[:2])<10: continue
        me=own[sl]==k; f=me.astype(np.float32); b=much[sl]
        if b.max()>.02: W_=np.maximum(nd.gaussian_filter(f,8,mode='constant'),1e-6); t=np.stack([nd.gaussian_filter(d[sl][...,j]*f,8,mode='constant') for j in range(3)],2)/W_[...,None]; b=(nd.gaussian_filter(b,3)*f)[...,None]; d[sl]=d[sl]*(1-b)+t*b
        q=d[sl]; W_=np.maximum(nd.gaussian_filter(f,5,mode='constant'),1e-6); t=np.stack([nd.gaussian_filter(q[...,j]*f,5,mode='constant') for j in range(3)],2)/W_[...,None]; r=np.log(np.maximum(t.mean(2),1e-9)/np.maximum(q.mean(2),1e-9)); b=np.exp(-(r/.16)**2)[...,None]*f[...,None]; d[sl]=q*(1-b)+t*b
    d=d*size[...,None]; d[own==0]=2**LG[0]*4; return d
mats={}; ml=[]
def mid(k,d):
    if k not in mats: mats[k]=len(ml); ml.append(dict(d,k=k))
    return mats[k]
def house(m):
    s=SPEC[m]; d=dict(rough=round(s.get('rough',.6),3),metal=round(s.get('metal',0),2))
    if s.get('tex'): d['t']=m; d['n']=int(bool(s.get('nor'))); d['col']=avg(f'{R}tex/{m}_d.jpg')
    else: d['col']=[round(v,4) for v in s['col']]
    for q in('cloth','sheen','coat'):
        if s.get(q): d[q]=s[q]
    return mid(m,d)
def avg(f):
    a=np.asarray(Image.open(f).convert('RGB').resize((32,32)),np.float32)/255; return [round(float(v),3) for v in (a**2.2).mean((0,1))]
def scanm(m):
    t=m['mat']; k=t.get('d'); 
    if 'glass' in t.get('name','') or not k: return mid('scan-glass',dict(glass=1,col=[.9,.9,.9],rough=.05,metal=0))
    x=SCT[k]; return mid(x['t'],dict(col=avg(k),t=x['t'],n=int(x['n']),metal=round(x['m'],2) if x['m']>.04 else 0,rough=.6,scan=1,**({'leaf':1} if m['leafy'] else {})))
J=dict(lg=LG,zones={},lib={},mats=ml,walk=json.load(open(R+'out/walk.json')))
import rooms as RM
def rooms(V,I,z):   # one material can be all over a floor. Its triangles are put in order of rooms, so the page can skip the rooms you can't see
    c=V[I][:,:,:3].mean(1)
    if z=='out' or z=='f3': k=(np.floor(c[:,0]/9)*100+np.floor(c[:,2]/9)).astype(int)
    else: B=np.array([r[2:] for r in RM.ROOMS[:-1] if r[1]==int(z[1])]); k=np.stack([np.maximum(np.maximum(a-c[:,0],c[:,0]-b),0)+np.maximum(np.maximum(e-c[:,2],c[:,2]-f_),0) for a,b,e,f_ in B],1).argmin(1)
    u,n=np.unique(k,return_counts=True); small=u[n<120]; 
    if len(small) and len(small)<len(u): k=np.where(np.isin(k,small),u[n.argmax()],k)
    o=np.argsort(k,kind='stable'); I=I[o]; k=k[o]; G=[]
    for q in np.unique(k): i=np.where(k==q)[0]; P=V[I[i]][:,:,:3].reshape(-1,3); m=(P.min(0)+P.max(0))/2; G.append([int(i[0]),len(i),*[round(float(v),2) for v in m],round(float(np.linalg.norm(P-m,axis=1).max())+.01,2)])
    return I,({'g':G} if len(G)>1 else {})
def vpart(z,m,V,I): I,g=rooms(V,I,z); return dict(pack(bins[z],V,I,False,V.shape[1]>8),m=house(m),**({'col':1} if V.shape[1]>8 else {}),**g)
def apart():   # two surfaces in the very same place flicker. The one you should not see goes 4 mm back
    keys=list(W['L']); T=np.concatenate([W['L'][k][0][W['L'][k][1]][:,:,:3] for k in keys]).astype(np.float64); K=np.concatenate([np.full(len(W['L'][k][1]),i) for i,k in enumerate(keys)]); g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(g,axis=1); g/=A[:,None]+1e-12; good=A>1e-6
    pt=T[:,0]*.6+T[:,1]*.2+T[:,2]*.2; c=T.mean(1)+g*.3; inside=RM.room_of(c[:,0],c[:,1],c[:,2])!=RM.OUT; order={'accent':0,'ashlar':0,'gold':0,'trim':1}; mat=[k[1] for k in keys]; zone=[k[0] for k in keys]
    def rank(i,ins): m=mat[K[i]]; return (order.get(m,({'wall':2,'ceil':3,'ext':5} if ins else {'ext':2,'wall':4,'ceil':5}).get(m,2)),['out','f0','f1','f2','f3'].index(zone[K[i]]))
    ax=np.abs(g).argmax(1); sg=np.sign(g[np.arange(len(g)),ax]); flat=good&(np.abs(g[np.arange(len(g)),ax])>.999); d=T.mean(1)[np.arange(len(T)),ax]; back={i:set() for i in range(len(keys))}; o=np.cumsum([0]+[len(W['L'][k][1]) for k in keys]); n=0
    b=ax*2+(sg>0); 
    for q in range(6):
        ix=np.where(flat&(b==q))[0]; ix=ix[np.argsort(d[ix])]; a=q//2; u,v=[(1,2),(0,2),(0,1)][a]
        P=T[ix][:,:,[u,v]]; lo=P.min(1); hi=P.max(1); D=d[ix]; e0=np.searchsorted(D,D-.0025); e1=np.searchsorted(D,D+.0025)
        for j in range(len(ix)):
            r=np.arange(e0[j],e1[j]); r=r[(K[ix[r]]!=K[ix[j]])]
            if not len(r): continue
            S=np.array([(w0*P[j,0]+w1*P[j,1]+(1-w0-w1)*P[j,2]) for w0,w1 in((.34,.33),(.8,.1),(.1,.8),(.1,.1),(.45,.45),(.1,.45),(.45,.1))]); r=r[(lo[r]<S.max(0)).all(1)&(hi[r]>S.min(0)).all(1)]
            if not len(r): continue
            t=P[r]; s=lambda p,m,n_:(p[None,:,0]-n_[:,None,0])*(m[:,None,1]-n_[:,None,1])-(m[:,None,0]-n_[:,None,0])*(p[None,:,1]-n_[:,None,1]); x,y,z_=s(S,t[:,0],t[:,1]),s(S,t[:,1],t[:,2]),s(S,t[:,2],t[:,0]); hit=(((x>0)&(y>0)&(z_>0))|((x<0)&(y<0)&(z_<0))).any(1)
            i=ix[j]
            if any(rank(ix[w],inside[i])<rank(i,inside[i]) for w in r[hit]): k=K[i]; back[k].update(W['L'][keys[k]][1][i-o[k]].tolist()); n+=1
    for i,k in enumerate(keys):
        if back[i]: V=W['L'][k][0]; q=np.array(sorted(back[i])); V[q,:3]-=V[q,3:6]*.004
    print('moved apart',n,'of',len(T)); swap=0
    for i,k in enumerate(keys):   # outside plaster that ended up facing a room gets the room's paint
        if k[1]!='ext' or (k[0],'wall') not in W['L']: continue
        V,I=W['L'][k]; r=slice(o[i],o[i+1]); x=inside[r]&(np.abs(g[r][:,1])<.5)
        if x.any(): u,j=np.unique(I[x],return_inverse=True); v2,i2=W['L'][k[0],'wall']; W['L'][k[0],'wall']=(np.concatenate([v2,V[u]]),np.concatenate([i2,j.reshape(-1,3)+len(v2)])); W['L'][k]=(V,I[~x]); swap+=x.sum()
    print('painted',swap)
apart()
bins={z:Bin() for z in Z}; shells={z:Bin() for z in Z}   # walls and slabs of every floor come first, so no sun falls in where the next floor should be

for z in Z:
    J['zones'][z]=dict(L=[dict(pack(shells[z],V,I,True),m=house(m)) for (zz,m),(V,I) in W['L'].items() if zz==z],V=[vpart(z,m,V,I) for (zz,m),(V,I) in W['V'].items() if zz==z],N=[dict(pack(bins[z],V,I),k=m) for (zz,m),(V,I) in W['N'].items() if zz==z],S=[])
    for (zz,n),Ms in sorted(W['S'].items()):
        if zz!=z: continue
        if n not in J['lib']: m=W['mesh'][n]; J['lib'][n]=dict(pack(bins[z],m['V'],m['I']),z=z,m=scanm(m))
        J['zones'][z]['S'].append([n,[[round(float(v),5) for v in M[:3].T.ravel()] for M in Ms]])
T=0
if 'geo' in sys.argv:
    for z in Z: s=bins[z].save(OUT+z+'.bin'); q=shells[z].save(OUT+z+'_shell.bin'); print(z,'shapes',round(s/1e6,2),'shell',round(q/1e6,2),'MB')
    json.dump(J,open(OUT+'house.json','w'),separators=(',',':')); print('list',os.path.getsize(OUT+'house.json')/1e3,'kB')
if 'light' in sys.argv:
    from scipy import ndimage as nd; from scipy.sparse import coo_matrix,diags; import oidn_rgb
    for z in (os.environ['ZN'].split(',') if 'ZN' in os.environ else Z):
        for k in('day','eve'):
            f=f'{R}{BK}{z}L_{k}.npy'
            if os.path.exists(f) and '--v' not in sys.argv:
                a=np.load(f).astype(np.float32); w=a.shape[0]; ok=(a[...,3]>0); c=a[...,:3].copy(); 
                c[~ok]=0; d=tidy(c,ok)
                e=enc(d); Image.fromarray(e).save(f'{OUT}{z}_{k}.webp',quality=93,method=6); print(z,k,'light picture',os.path.getsize(f'{OUT}{z}_{k}.webp')/1e6)
            f=f'{R}{BK}{z}V_{k}.npy'
            if not os.path.exists(f): continue
            v=np.load(f).astype(np.float32); B=Bin(); o=0; items=[(V,I,m) for (zz,m),(V,I) in W['V'].items() if zz==z]+[(W['mesh'][n]['V'],W['mesh'][n]['I'],'') for (zz,n),Ms in sorted(W['S'].items()) if zz==z for M in Ms]; out=[]
            for V,I,m_ in items:
                n=len(V); a=v[o:o+n]; o+=n; key=np.round(V[:,:3]*(500 if abs(V[:,:3]).max()>.5 else 5000)).astype(np.int64); _,h=np.unique(key,axis=0,return_inverse=True); h=h.ravel(); H=h.max()+1; same=coo_matrix((np.ones(n),(np.arange(n),h)),shape=(n,H)).tocsr()   # average with neighbours that face the same way
                E=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); E=np.concatenate([E,E[:,::-1]]); wt=np.maximum(0,(V[E[:,0],3:6]*V[E[:,1],3:6]).sum(1))**8; A=coo_matrix((wt,(E[:,0],E[:,1])),shape=(n,n)).tocsr()
                for _ in range(9 if m_ in SOFT else 3):
                    lum=a.mean(1); g=(lum>1e-4).astype(np.float32); nb=np.asarray(A@lum)/np.maximum(np.asarray(A.sum(1)).ravel(),1e-6); g[lum<nb*.07]=0; s=np.asarray(A@g)[:,None]; m=np.asarray(A@(a*g[:,None])); a=np.where(g[:,None]>0,(a*1.2+m*.5)/(1.2+s*.5),m/np.maximum(s,1e-6))
                out.append(enc(a))
            e=np.concatenate(out); s=Bin(); s.add(b''.join(cols(e[:,q]) for q in range(3))); print(z,k,'points',len(e),s.save(f'{OUT}{z}_{k}.bin')/1e6,'MB'); assert o==len(v)
