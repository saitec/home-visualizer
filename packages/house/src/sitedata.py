# Rooms, places and the line drawings of the floors, in one small file for the website.
import json,gzip,pickle,sys,os,math,numpy as np
from scipy import ndimage as nd; from scipy.spatial import ConvexHull
R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,R+'src'); from cams import C; import rooms as RM
W=pickle.load(open(R+'out/web_locked.pkl','rb')); P=json.load(open(R+'plan.json')); LV=RM.LV
NICE={'kitchen':'Kitchen','stairs':'Stairs','bedroom':'Bedroom','dining':'Dining','courtyard':'Courtyard','bath':'Bathrooms','dress':'Dressing room','living':'Living','foyer':'Foyer','drawing':'Drawing hall','pooja':'Pooja','sitout':'Sit-out','back bedroom':'Back bedroom','east bedroom':'Corner bedroom','landing':'Landing','gallery':'Gallery','baths':'Bathrooms','study':'Kids’ study','west bedroom':'Middle bedroom','garden room':'Indoor garden','office':'Office','long table':'Long table'}
rooms=[]
for n,l,a,b,c,d in RM.ROOMS[:-1]:
    top={'courtyard':11.4}.get(n,LV[l+1]-.2); rooms.append(dict(n=NICE[n],f=l,b=[round(v,2) for v in(a,b,c,d)],y=[LV[l],top]))
rooms.append(dict(n='Terrace',f=3,b=[-9.2,9.2,-23.2,0],y=[LV[3],40])); rooms.append(dict(n='Garden',f=-1,b=[-60,60,-70,60],y=[-.2,40]))
T=[('court','Courtyard',0),('sitout','Sit-out',0),('foyer','Foyer',0),('hall','Drawing hall',0),('pooja','Pooja',0),('living','Living',0),('dining','Dining',0),('kitchen','Kitchen',0),('bed','Bedroom',0),('dress','Dressing room',0),('tv','TV corner',0),('screen','Patchwork screen',0),('gallery1','Gallery',1),('garden1','Indoor garden',1),('study1','Kids’ study',1),('bed1','Back bedroom',1),('office1','Office',1),('meet1','Long table',1),('garden2','Indoor garden',2),('gallery2','Gallery',2),('bed2','Corner bedroom',2),('terrace','Terrace',3),('front','Front',-1),('patio','Patio',-1)]
places=[]
for k,n,l in T:
    p,t,mm,ed,ee=C[k]; places.append(dict(k=k,n=n,f=l,p=[round(v,2) for v in p],yaw=round(math.atan2(-(t[0]-p[0]),-(t[2]-p[2])),3),pitch=round(math.atan2(t[1]-p[1],math.hypot(t[0]-p[0],t[2]-p[2])),3)))
floors=[]
for l in range(3):
    walls=[]
    for w in P['walls']:
        if w['l']!=l: continue
        a,b=sorted((w['a'],w['b'])); p=a; h=.115
        for o in sorted([sorted(o[:2])+[o[2]] for o in w['ops']]):
            if o[2]!='w': walls.append((w['ax'],w['c'],p,o[0],h)); p=o[1]
        walls.append((w['ax'],w['c'],p,b,h))
    wl=''.join(f'M{a:.2f} {c-h:.2f}H{b:.2f}V{c+h:.2f}H{a:.2f}Z' if ax=='x' else f'M{c-h:.2f} {a:.2f}V{b:.2f}H{c+h:.2f}V{a:.2f}Z' for ax,c,a,b,h in walls if b-a>.03)
    win=''.join((f'M{min(o[:2]):.2f} {w["c"]:.2f}H{max(o[:2]):.2f}' if w['ax']=='x' else f'M{w["c"]:.2f} {min(o[:2]):.2f}V{max(o[:2]):.2f}') for w in P['walls'] if w['l']==l for o in w['ops'] if o[2]=='w')
    # furniture: what stands between knee and chest, seen from above
    G=.05; nx,nz=int(19/G),int(24/G); g=np.zeros((nz,nx),bool); leaf=[]
    def pt(V):
        s=(V[:,1]>LV[l]+.3)&(V[:,1]<LV[l]+1.05)&(abs(V[:,0])<8.95)&(V[:,2]>-23)&(V[:,2]<-.3); i=((V[s,0]+9.5)/G).astype(int); j=((V[s,2]+23.5)/G).astype(int); g[j,i]=True
    FM={'linen','linenw','boucle','walnut','walnutv','teak','olive','lacquer','rust','ochre','green','dark','blackstone','whitestone','porcelain','granite','greyhide','rusthide','creamlam','greenlam','greenflute','bluelinen','taupe','darkv','oakframe'}
    for q in 'LV':
        for (z,m),(V,I) in W[q].items():
            if z==f'f{l}' and m in FM:
                Tt=V[I][:,:,:3]
                for k in range(5):
                    e=np.linalg.norm(Tt-np.roll(Tt,-1,1),axis=2); x=e.max(1)>.09; i=np.arange(len(Tt)); kk=e.argmax(1); a,b,c=Tt[i,kk],Tt[i,(kk+1)%3],Tt[i,(kk+2)%3]; mm=(a+b)/2; Tt=np.concatenate([Tt[~x],np.stack([a,mm,c],1)[x],np.stack([mm,b,c],1)[x]])
                pt(Tt.reshape(-1,3))
    for (z,n),Ms in W['S'].items():
        if z!=f'f{l}': continue
        m=W['mesh'][n]
        for M in Ms:
            V=m['V'][:,:3]@M[:3,:3].T+M[:3,3]
            if m['leafy']:
                r=(V.max(0)-V.min(0))[[0,2]].max()/2; c=(V.max(0)+V.min(0))/2
                if r>.25: leaf.append((round(float(c[0]),2),round(float(c[2]),2),round(float(r),2)))
            else: pt(V)
    lab,n=nd.label(nd.binary_closing(g,iterations=2)); fu=''
    for k in range(1,n+1):
        j,i=np.nonzero(lab==k)
        if len(j)<30: continue
        q=np.c_[i*G-9.5,j*G-23.5]; q=np.concatenate([q,q+[G,0],q+[0,G],q+[G,G]]); h=q[ConvexHull(q).vertices]; fu+='M'+'L'.join(f'{a:.2f} {b:.2f}' for a,b in h)+'Z'
    ded=[]
    for c in leaf:
        if all(math.hypot(c[0]-d[0],c[1]-d[1])>.3 for d in ded): ded.append(c)
    floors.append(dict(w=wl,win=win,f=fu,p=ded))
json.dump(dict(rooms=rooms,places=places,floors=floors),open(R+'web/plan.json','w'),separators=(',',':'),ensure_ascii=False); print(os.path.getsize(R+'web/plan.json'))
