# The house itself, from the plan and the front picture: walls, slabs, windows, doors, stairs, facade, gate, cars.
from kit import *
D=json.load(open(R+'assets/geo.json')); B=open(R+'assets/geo.bin','rb').read(); A=lambda r:np.frombuffer(B,np.float32,r[1],r[0])
DROP={'','leaves','leaves2','leaves3','blades','dashes','trees','trunks','hedge','palms','potted','curtain','rust','plank','pits','pebbles_','bulb'}
CAR={'black':('#0b0b0c',.35,0),'glass':('#07080a',.04,0),'trim':('#161617',.5,0),'chrome':('#cfd1d4',.08,1),'rim':('#9a9ca0',.25,1),'disc':('#55565a',.4,1),'tyre':('#141415',.9,0),'plates':('#101012',.5,0),'plate':('#d9d8d2',.5,0),'lamp':('#dfe5ea',.06,0),'taillamp':('#6d0a0c',.1,0)}
lin=lambda h:[(int(h[i:i+2],16)/255)**2.2 for i in(1,3,5)]
for c,body in(('rr','#d9d8d4'),('ca','#1d3557')):
    for k,(h,r,m) in CAR.items(): SPEC[f'{c}-{k}']=dict(tex=False,col=lin(h),rough=r,metal=m)
    SPEC[f'{c}-body']=dict(tex=False,col=lin(body),rough=.22,metal=0,coat=1)
SPEC['vstone']=dict(tex=False,col=[.2,.17,.15],rough=.75,metal=0)
NAME={'inn':'wall','frame':'ceil','fin':'dark','wood':'door','ashlar':'ashlar','floor':'floor','paving':'paving','earth':'earth','grass':'grass','road':'road','stone':'ashlar','pebbles':'vstone','bound':'bound'}
RN=np.random.default_rng(2)
def shell():
    for m in D['meta']:
        k=m['name']; t=m['t0']; car=k[:3] in('rr-','ca-')
        if k in DROP or m['tag'] in('scaffold','pegs','pits','props0','props1','props2','sand') or k[0]=='#' or t in(10.75,10.8,9.05,9.15,9.3,9.4): continue   # the front door now stands on the foyer wall, so the arch is open
        P=A(m['p']).reshape(-1,3,3).copy(); N=A(m['n']).reshape(-1,3,3).copy(); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(g,axis=1); f=(g*N.mean(1)).sum(1)<0; P[f]=P[f][:,::-1]; N[f]=N[f][:,::-1]; ok=ar>1e-9; P,N=P[ok],N[ok]
        if m['home']=='f0': q=P.mean(1); s=(q[:,2]>-1.12)&(q[:,2]<-.62)&(q[:,0]>-8.96)&(q[:,0]<-3.85)&(q[:,1]>.4)&(np.abs(P[:,:,2]-q[:,None,2]).max(1)<.2)&(k not in('ext','frame','inn','floor')); P[s,:,2]-=.6   # the pooja is 20 feet deep
        U=C=None
        if not car and k not in('pebbles','floor','road','grass','earth','tile') and 'u' not in m:   # overlapping boards share faces: shrink each by a hair so none sit exactly on another
            i=0; q=.6 if k in('ext','frame','inn') else 1
            while i+12<=len(P):
                w=P[i:i+12].reshape(-1,3); lo,hi=w.min(0),w.max(0)
                if ((np.abs(w-lo)<1e-4)|(np.abs(w-hi)<1e-4)).all() and (hi-lo).min()>.004: mid=(lo+hi)/2; f_=1-2*RN.uniform(.0003,.0018,3)*q/np.maximum(hi-lo,.006); P[i:i+12]=((w-mid)*f_+mid).reshape(-1,3,3); i+=12
                else: i+=1
        if 'u' in m: U=A(m['u']).reshape(-1,3,2).copy(); U[f]=U[f][:,::-1]; U=U[ok]
        n=NAME.get(k,k); z=m['home'] if m['home'] not in('site','front') else 'out'; c=P.mean(1); nn=N.mean(1); q=c+nn*.12
        inside=(np.abs(q[:,0])<8.95)&(q[:,2]>-23.1)&(q[:,1]<11.4)&(q[:,1]>.3); g0=q[:,1]<4.05
        zf=np.where(g0,np.where(q[:,0]>1.45,-5.8,np.where(q[:,0]<-3.7,-1.38,-.02)),np.where((q[:,1]<7.6)&(q[:,0]>-3.6)&(q[:,0]<1.45),-.02,np.where((q[:,0]>-3.6)&(q[:,0]<1.45),-1.62,-1.36))); inside&=q[:,2]<zf
        with zone(z):
            def go(mt,s): 
                if s.any(): raw(mt,P[s],N[s],None if U is None or k!='jaali' else U[s],None if C is None else C[s])
            al=np.ones(len(P),bool)
            if k=='pebbles':
                C=np.repeat(np.clip(A(m['c']).reshape(-1,3,3)[ok]*np.array([1.05,.97,.9])*1.25,0,1)[:,:1],3,1); go('vstone',al)
            elif k in('ext','accent','tan','trim','gold','stone'): go('wall',inside); go(n,~inside)
            elif k=='frame': 
                gl=(nn[:,1]<-.5)&~inside&(q[:,1]>2); go('ceil',inside|gl); go('ext',~inside&~gl)
            elif k=='ashlar': s=(c[:,2]<-19)&(c[:,2]>-24); r=m['home']=='f0'; go('step',s); st=~s&r&(q[:,1]<.7); go('redgranite',st); go('ashlar',~s&~st)
            elif k=='wood' and t in(8.3,8.38,8.46): pass    # room doors are rebuilt with panels, frames and handles
            elif car: SPEC[n]; go(n,al)
            elif k=='floor': go('floor',al)
            else: go(n,al)
