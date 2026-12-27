# geo.bin -> clean pieces per home: P (tris,3,3), N, colour, params
import json,gzip,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))+'/'; WORK=HERE+'out/'; os.makedirs(WORK,exist_ok=True)
D=json.load(open(HERE+'geo.json')); B=gzip.open(HERE+'geo.bin.gz').read()
A=lambda r:np.frombuffer(B,np.float32,r[1],r[0]).reshape(-1,3,3).copy()
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.uint8)
DROP={'','leaves','leaves2','leaves3','blades','dashes'}
VERT={'white','iron','fin','pebbles','hedge','trees','palms','potted','brass','bulb','jaali','trunks','tile','rust','plank','kolam','curtain','#9c7b50','#8f3d22','#a67c4a','#b89a6c','#8b8780','#f7f3e4'}
# colour, gloss 0-1, emissive kind (0 none 1 bulb 2 curtain 3 headlamp 4 taillamp)
PAL={'ext':('#f4efe7',0),'bound':('#f1ece4',0),'accent':('#dc7c56',0),'inn':('#f7f5f1',0),'tan':('#d8c4aa',0),'trim':('#fbf8f2',0),'gold':('#e3cfae',0),'frame':('#e9e6e0',0),'stone':('#a39a90',0),'ashlar':('#e5d6bf',0),'floor':('#f0eae1',.25),
'wood':('#a37452',.2),'fin':('#6a4a3a',.1),'iron':('#2c2c30',.2),'grey':('#6e6e74',.2),'white':('#ffffff',.15),'brass':('#d8ab5e',.6),'tile':('#d3785a',0),'rust':('#c9a27e',0),'plank':('#dcbf94',0),'conc':('#cfccc6',0),'cloth':('#efe8dd',0),'cloth2':('#e09270',0),'green':('#a9bfa5',0),'black':('#2a2a2e',.3),
'curtain':('#fbf4e8',0,2),'bulb':('#fff6e6',0,1),'jaali':('#b0644a',.1),'road':('#8f9096',.1),'earth':('#d9c3a8',0),'paving':('#e2d8ca',.1),'grass':('#a9c08a',0),'pits':('#b8977a',0),'kolam':('#ffffff',0),'trunks':('#a98465',0),'trees':('#86a878',0),'hedge':('#93b382',0),'potted':('#86a878',0),'palms':('#7fa86f',0),'plinth':('#fbfafc',.1),
'pebbles':('#b5a99c',0),'#9c7b50':('#dcbf94',0),'#8f3d22':('#d3785a',0),'#a67c4a':('#dcbf94',0),'#b89a6c':('#e0c9a2',0),'#8b8780':('#bdbab4',0),'#f7f3e4':('#ffffff',0)}
CAR={'black':('#17171a',.9),'glass':('#1b1e24',1),'trim':('#2a2b2f',.2),'chrome':('#d9dade',1),'rim':('#c4c6cc',.7),'disc':('#7b7d84',.4),'tyre':('#232326',.05),'plates':('#232326',0),'plate':('#f4f4f2',.1),'lamp':('#ffffff',.9,3),'taillamp':('#b8181b',.9,4)}
def pieces():
    for m in D['meta']:
        k=m['name']; car=k[:3] in('rr-','ca-')
        if k in DROP: continue
        P=A(m['p']);N=A(m['n'])
        if k=='road': P[:,:,2]=np.minimum(P[:,:,2],10.9)
        if k in('trees','hedge','potted'): P+=N*{'trees':.13,'hedge':.05,'potted':.05}[k]
        g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(g,axis=1); f=(g*N.mean(1)).sum(1)<0; P[f]=P[f][:,::-1];N[f]=N[f][:,::-1]; ok=ar>1e-8; P=P[ok];N=N[ok]
        U=None
        if 'u' in m: U=np.frombuffer(B,np.float32,m['u'][1],m['u'][0]).reshape(-1,3,2).copy(); U[f]=U[f][:,::-1]; U=U[ok]
        if k=='glass': col,gl,em=hx('#dfe9ee'),1,0
        elif car: c=(('#f3f3f1',.8) if k[0]=='r' else ('#2f5fae',.8)) if k[3:]=='body' else CAR.get(k[3:],CAR['trim']); col,gl,em=hx(c[0]),c[1],c[2] if len(c)>2 else 0
        else: c=PAL[k]; col,gl,em=hx(c[0]),c[1],c[2] if len(c)>2 else 0
        C=np.broadcast_to(col,(len(P),3)).copy()
        if k in('pebbles','paving'):   # quiet variation, tone on tone
            c0=np.frombuffer(B,np.float32,m['c'][1],m['c'][0]).reshape(-1,3,3)[ok][:,0]; l=c0.mean(1); l=(l-l.mean())/l.std(); base=hx('#b5a99c' if k=='pebbles' else '#e2d8ca'); w=.10 if k=='pebbles' else .035; warm=(c0[:,0]-c0[:,2]); warm=(warm-warm.mean())/warm.std()
            C=np.clip(base*(1+w*l[:,None])+np.outer(warm,[7,1,-7])*(1 if k=='pebbles' else .3),0,255).astype(np.uint8)
        yield dict(name=k,home=m['home'],t0=m['t0'],tag=m['tag'],h=m['h'],P=P,N=N,U=U,C=C,gloss=gl,em=em,vert=car or k in VERT)
