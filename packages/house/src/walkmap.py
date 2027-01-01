# Where a person can stand. Every surface goes into small boxes; a place is walkable if the floor is flat enough and there is room for a head.
import pickle,numpy as np,os,gzip,json
from scipy import ndimage as nd
R=os.path.dirname(os.path.abspath(__file__))+'/../'; W=pickle.load(open(R+'out/web.pkl','rb'))
C=.1; VY=.05; X0,X1,Z0,Z1=-16,16,-28,24; Y0,Y1=-.8,14.5; nx,nz,ny=round((X1-X0)/C),round((Z1-Z0)/C),round((Y1-Y0)/VY); occ=np.zeros((nz,nx,ny),bool); top=np.full((nz,nx,ny),-9,np.float32); rng=np.random.default_rng(1)
def add(T):
    P=T[:,:,:3]; ok=(P[:,:,0].min(1)<X1)&(P[:,:,0].max(1)>X0)&(P[:,:,2].min(1)<Z1)&(P[:,:,2].max(1)>Z0); P=P[ok]
    if not len(P): return
    e=np.linalg.norm(P-np.roll(P,-1,1),axis=2).max(1)
    for _ in range(26):   # halve until each piece is smaller than a box
        e=np.linalg.norm(P-np.roll(P,-1,1),axis=2); k=e.argmax(1); x=e.max(1)>.09; put(P[~x]); 
        if not x.any(): break
        T=P[x]; i=np.arange(len(T)); kk=k[x]; a,b,c=T[i,kk],T[i,(kk+1)%3],T[i,(kk+2)%3]; m=(a+b)/2; P=np.concatenate([np.stack([a,m,c],1),np.stack([m,b,c],1)])
        q=P.mean(1); s_=e.max()*.6; P=P[(q[:,0]>X0-s_)&(q[:,0]<X1+s_)&(q[:,2]>Z0-s_)&(q[:,2]<Z1+s_)]
def put(P):
    q=np.concatenate([P.reshape(-1,3),P.mean(1)]); i=np.floor((q[:,0]-X0)/C).astype(int); j=np.floor((q[:,2]-Z0)/C).astype(int); k=np.floor((q[:,1]-Y0)/VY).astype(int); ok=(i>=0)&(i<nx)&(j>=0)&(j<nz)&(k>=0)&(k<ny); i,j,k,y=i[ok],j[ok],k[ok],q[ok,1]; occ[j,i,k]=True; np.maximum.at(top,(j,i,k),y)
SKIP={'curtain','drape','bulb'}
for q in 'LVN':
    for (z,m),(V,I) in W[q].items():
        if m in SKIP: continue
        for s in range(0,len(I),200000): add(V[I[s:s+200000],:3])
for (z,n),Ms in W['S'].items():
    m=W['mesh'][n]
    if m['leafy']: continue
    for M in Ms: add((m['V'][:,:3]@M[:3,:3].T+M[:3,3])[m['I']])
print('boxes',occ.sum())
H=34; cs=np.cumsum(np.pad(occ,((0,0),(0,0),(1,H+1))),2,dtype=np.int32); surf=occ&((cs[:,:,1+H:1+H+ny]-cs[:,:,1:1+ny])==0)   # nothing for 1.7 m above
hs=np.where(surf,top,-9)
r=1; keep=surf.copy(); idx=np.argwhere(surf); 
def near(j,i,y,dj,di,t):   # is there a standing surface about this high next door?
    jj,ii=j+dj,i+di; ok=(jj>=0)&(jj<nz)&(ii>=0)&(ii<nx); a=np.zeros(len(j),bool); k=np.floor((y-Y0)/VY).astype(int)
    for d in range(-int(t/VY),int(t/VY)+1): kk=k+d; g=ok&(kk>=0)&(kk<ny); a[g]|=surf[jj[g],ii[g],kk[g]]
    return a
j,i,k=idx.T; y=hs[j,i,k]; good=np.ones(len(j),bool)
for dj in range(-r,r+1):
    for di in range(-r,r+1):
        if dj or di: good&=near(j,i,y,dj,di,.2 if max(abs(dj),abs(di))<2 else .4)
j,i,y=j[good],i[good],y[good]
# keep what can be reached on foot from the hall
import collections
cell=collections.defaultdict(list)
for a,(p,q,h) in enumerate(zip(j,i,y)): cell[p,q].append((h,a))
START=[(-1,.47,-8),(-1.1,.46,-2.4),(-10.6,.2,-14),(-1,.08,2.2),(-7.5,0,14),(7,.1,2.5),(0,11.43,-8),(-6,7.8,-.5),(6,4.12,-.5),(6,7.8,-.5),(-1,.0,9),(0,0,18)]; ii,jj=(i+.5)*C+X0,(j+.5)*C+Z0; Q=[int(np.argmin(abs(ii-a)+abs(jj-c)+3*abs(y-b))) for a,b,c in START]; seen=set(Q)
while Q:
    a=Q.pop()
    for d in((0,1),(1,0),(0,-1),(-1,0)):
        for h,b in cell.get((j[a]+d[0],i[a]+d[1]),()):
            if b not in seen and abs(h-y[a])<.24: seen.add(b); Q.append(b)
s=np.array(sorted(seen)); print('standing places',len(j),'reachable',len(s),'levels',np.histogram(y[s],[-1,.2,.44,.6,2,4.0,4.3,6,7.6,7.95,9,11.3,11.7,14])[0:2])
L=np.zeros((4,nz,nx),np.uint16); n=np.zeros((nz,nx),int)
for a in s[np.argsort(y[s])]:
    if n[j[a],i[a]]<4: L[n[j[a],i[a]],j[a],i[a]]=round((y[a]+1)*200); n[j[a],i[a]]+=1
os.makedirs(R+'web/g',exist_ok=True); open(R+'web/g/walk.bin','wb').write(gzip.compress(L.tobytes(),9)); json.dump(dict(nx=nx,nz=nz,c=C,x0=X0,z0=Z0),open(R+'out/walk.json','w'))
from PIL import Image
Image.fromarray(np.concatenate([np.where(((L/200.-1>a)&(L/200.-1<b)&(L>0)).any(0),255,40).astype(np.uint8) for a,b in((-.9,3.5),(3.6,7.4),(7.5,11.2),(11.2,14))],1)).save(R+'out/walk.png')
g=np.full((nz,nx),-9.); 
for a in np.argsort(y):
    if 4.0<y[a]<7.6: g[j[a],i[a]]=y[a]


