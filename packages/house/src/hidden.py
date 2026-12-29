# Faces that no eye can reach (inside walls, under slabs): found once, left out of the website.
import pickle,numpy as np,os
from importlib import util
R=os.path.dirname(os.path.abspath(__file__))+'/../'; W=pickle.load(open(R+'out/web.pkl','rb')); H={}
def keyof(A): P=A[:,:,:3]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-12; k=np.c_[np.round(P.mean(1)*400),np.round(g*4)].astype(np.int64); return (k*np.array([73856093,19349663,83492791,2654435761,40503,9176501])).sum(1)
q=np.array([(a/12,b/12,1-(a+b)/12) for a in range(13) for b in range(13-a)])*.94+.02
for z in('f0','f1','f2','f3','out'):
    a=np.load(f'{R}out/bake/{z}L_ao.npy').astype(np.float32)[...,0]; w=a.shape[0]; H[z]=[]; n=0
    for (zz,m),(V,I) in W['L'].items():
        if zz!=z: continue
        T=V[I]; uv=np.einsum('kj,njc->nkc',q,T[:,:,8:10]); v=a[(uv[:,:,1]*w).astype(int).clip(0,w-1),(uv[:,:,0]*w).astype(int).clip(0,w-1)].max(1)<.035; H[z].append(keyof(T[v])); n+=v.sum()
    v=np.load(f'{R}out/bake/{z}V_ao.npy').astype(np.float32)[:,0]; o=0; k=0; tot=0
    for (zz,m),(V,I) in W['V'].items():
        if zz!=z: continue
        d=v[o:o+len(V)][I].max(1)<.02; o+=len(V); H[z].append(keyof(V[I[d]])); k+=d.sum(); tot+=len(I)
    H[z]=np.concatenate(H[z]); print(z,'hidden: flat',n,'small',k,'of',tot)
pickle.dump(H,open(R+'out/hidden.pkl','wb'))
