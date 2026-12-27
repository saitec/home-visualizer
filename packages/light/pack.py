# python pack.py BAKED_FOLDER SITE_FOLDER
import sys,pickle,json,gzip,base64,os,numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from prep import D,WORK
IN,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT+'/light',exist_ok=True)
H=pickle.load(open(WORK+'pieces.pkl','rb')); SC={'pegs','pits','props0','props1','props2','sand','scaffold'}
WIN={'scaffold':(6.1,9.9),'pegs':(.2,1.9),'sand':(2.1,10),'pits':(.8,1.6),'props0':(2.4,3.9),'props1':(3.4,4.9),'props2':(4.4,5.9)}
CH=['sky','sunA','sunB','sunC','lamp','fill','open']; S=dict(sky=1.3,sunA=1.4,sunB=1.4,sunC=1.4,lamp=5,fill=2.5,open=1.7); G=1/2.2
PAINT={'ext','accent','inn','tan','trim','bound','gold'}
enc=lambda a,c:np.clip((np.maximum(a.astype(np.float32),0)/S[c])**G*255+.5,0,255).astype(np.uint8)
from scipy import ndimage as nd
BAD={}
def heal(A):  # buried spots never saw light. Near a lit spot they copy it; deeper in they get an ordinary wall's light, so a hairline gap never shows black
    tot=sum(A.values()); bad=tot<.06; near=nd.uniform_filter(bad.astype(np.float32),3)>.01; bad|=near&(tot<nd.median_filter(tot,7)*.75)
    if bad.all() or not bad.any(): return A
    d,ix=nd.distance_transform_edt(bad,return_indices=True); deep=d>2.5; typ=(tot>np.median(tot[~bad]))&~bad
    return {c:np.where(deep,a[typ].mean(),a[ix[0],ix[1]]) for c,a in A.items()}
def job(h):
    A={c:np.load(f'{IN}/{h}_{c}.npy').astype(np.float32) for c in CH}
    if h!='ground': A=heal(A)
    import oidn
    for c,a in A.items():
        a=oidn.lightmap(a); Image.fromarray(enc(a[::-1],c)).save(f'{OUT}/light/{h}_{c}.webp',quality=int(os.environ.get('Q','90')),method=5)
from multiprocessing import Pool
with Pool(2) as po: po.map(job,['ground','site','front','f0','f1','f2','f3'])
M={};blob=b''
for h in ['site','front','f0','f1','f2','f3']:
    ps=H[h]; order=[p for p in ps if p['name']!='glass' and not p['vert'] and p['tag'] not in SC]+[p for p in ps if p['name']!='glass' and not p['vert'] and p['tag'] in SC]
    uv=np.load(f'{WORK}uv_{h}.npy').reshape(-1,3,2); i=0
    for p in order: p['lm']=uv[i:i+len(p['P'])]; i+=len(p['P'])
    # faces pressed against another wall never see light: leave them out, or they show as dark hairlines at the joins
    T=sum(np.load(f'{IN}/{h}_{c}.npy').astype(np.float32) for c in CH); R=T.shape[0]; q=[(a/10,b/10,1-(a+b)/10) for a in range(0,11) for b in range(0,11-a)]; q=np.array(q)*.94+.02
    for p in order:
        if p['t0']<6 or p['name']=='glass': continue
        t=np.einsum('kj,njc->nkc',q,p['lm']); m=T[(t[:,:,1]*R).astype(int).clip(0,R-1),(t[:,:,0]*R).astype(int).clip(0,R-1)]; keep=np.percentile(m,90,axis=1)>.012; NB=globals().get('NB',0)+int((~keep).sum())
        p['lm']=p['lm'][keep]; p['P']=p['P'][keep]; p['N']=p['N'][keep]; p['C']=p['C'][keep]
        if p.get('U') is not None: p['U']=p['U'][keep]
    print('hidden faces left out',NB)
    # facets too small to have caught any light of their own borrow it from the nearest lit neighbour on the same piece
    for p in order:
        if len(p['P'])<2: continue
        t=np.einsum('kj,njc->nkc',q,p['lm']); m=T[(t[:,:,1]*R).astype(int).clip(0,R-1),(t[:,:,0]*R).astype(int).clip(0,R-1)].mean(1); P=p['P'].astype(float); ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2
        b=((ar<.004)&(m<.35))|((ar<.03)&(m<.2)); bad=np.where(b)[0]; ok=np.where(~b)[0]
        if not len(bad) or not len(ok): continue
        from scipy.spatial import cKDTree; _,j=cKDTree(P[ok].mean(1)).query(P[bad].mean(1)); p['lm']=p['lm'].copy(); p['lm'][bad]=p['lm'][ok[j]].mean(1,keepdims=True)
    V=[p for p in ps if p['vert'] and p['name']!='glass']; V=[p for p in V if p['tag'] not in SC]+[p for p in V if p['tag'] in SC]; n=sum(len(p['P']) for p in V)
    B=np.zeros((n,3,7),np.uint8)
    if n:
        W=np.stack([np.load(f'{IN}/{h}_{c}_v.npy').astype(np.float32).reshape(-1,3) for c in CH],2); bad=W.sum(2)<.012; good=(~bad)[:,:,None]; m=(W*good).sum(1,keepdims=True)/np.maximum(good.sum(1,keepdims=True),1); W=np.where(bad[:,:,None],m*.8,W); BK=W
    for k,c in enumerate(CH):
        if n: B[:,:,k]=enc(BK[:,:,k],c)
    i=0
    for p in V: p['bk']=B[i:i+len(p['P'])]; i+=len(p['P'])
    groups={}
    for p in ps: groups.setdefault('glass' if p['name']=='glass' else 'jaali' if p['name']=='jaali' else p['tag'] if p['tag'].startswith('d:') else 'body',[]).append(p)
    for g,q in groups.items():
        rows=[]
        for p in q:
            if not len(p['P']): continue
            m=len(p['P'])*3; r=np.zeros(m,dtype=[('p','<i2',4),('n','i1',4),('c','u1',4),('u','<u2',2),('a','u1',4),('b','u1',4),('t','u1',4)])
            r['p'][:,:3]=np.round(p['P'].reshape(-1,3)*1000/1.0).clip(-32000,32000); r['p'][:,3]=0
            r['n'][:,:3]=np.round(p['N'].reshape(-1,3)*127); r['n'][:,3]=int(p['gloss']*127); r['c'][:,:3]=np.repeat(p['C'],3,0); r['c'][:,3]=p['em']
            if 'lm' in p: r['u']=np.round(p['lm'].reshape(-1,2).clip(0,1)*65535)
            elif p['U'] is not None: r['u']=np.round(p['U'].reshape(-1,2).clip(0,1)*65535)
            if 'bk' in p: b=p['bk'].reshape(-1,7); r['a']=b[:,:4]; r['b'][:,:3]=b[:,4:]; r['b'][:,3]=255
            w=WIN.get(p['tag']); t0=max(0,p['t0']); r['t'][:,0]=round(t0*20) if p['t0']>=0 else 0; r['t'][:,1]=round(w[1]*20) if w else 255; r['t'][:,2]=int(min(255,(p['h'])*100)) if p['t0']>=0 else 0; r['t'][:,3]=1 if p['name'] in PAINT else 2 if p['name']=='floor' else 0
            # average the baked light over corners that share a place, so round things stay smooth
            if 'bk' in p and g!='jaali':
                key=np.c_[r['p'][:,:3],r['n'][:,:3]//6].astype(np.int32); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.ravel(); cnt=np.bincount(iv)
                for f,cs in(('a',4),('b',3)):
                    for k in range(cs): r[f][:,k]=np.round(np.bincount(iv,r[f][:,k])/cnt)[iv]
            rows.append(r)
        r=np.concatenate(rows); u,ix=np.unique(r,return_inverse=True); ix=ix.ravel()
        # order vertices by first use, so the graphics card can reuse them
        _,first=np.unique(ix,return_index=True); o=np.argsort(first); inv=np.empty_like(o); inv[o]=np.arange(len(o)); u=u[o]; ix=inv[ix].astype(np.uint32)
        # columns compress far better than rows
        off=len(blob); raw=b''.join(np.ascontiguousarray(u[f]).tobytes() for f in u.dtype.names)+ix.tobytes(); blob+=raw; M[f'{h}/{g}']=[off,len(u),len(ix)]
z=gzip.compress(blob,9); open(OUT+'/house-data.js','w').write('export const PARTS='+json.dumps(M)+';export const DOORS='+json.dumps(D['leaves'][::2][:0] or [l for i,l in enumerate(D['leaves']) if i in(0,2,4)])+';export const DATA="'+base64.b64encode(z).decode()+'"')
print(M,len(blob)/1e6,'MB raw',len(z)/1e6,'MB gz', sum(v[1] for v in M.values()),'verts',sum(v[2] for v in M.values())//3,'tris')
