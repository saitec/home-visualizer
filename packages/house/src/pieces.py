# Furniture that isn't a scan: built the way a carpenter or an upholsterer would, from separate boards and cushions.
from kit import *
def sofa(w=2.6,d=.95,m='linen',pil=('rust','ochre'),seats=3,leg='dark'):   # origin: floor, middle; faces +z
    a=.2; h=.16
    for sx_ in(-1,1):
        for q in(-1,1): lathe(leg,[(0,0),(.016,0),(.024,h),(0,h)],sx_*(w/2-.1),0,q*(d/2-.1),12)
    pad(m,-w/2+.02,w/2-.02,h,h+.17,-d/2+.02,d/2-.03,.03,.008)
    for s in(-1,1): pad(m,min(s*w/2,s*(w/2-a)),max(s*w/2,s*(w/2-a)),h+.01,.6,-d/2,d/2,.06,.012)
    pad(m,-w/2+a*.6,w/2-a*.6,h+.05,.78,-d/2,-d/2+.2,.07,.012); iw=(w-2*a)/seats
    for i in range(seats): x=-w/2+a+iw*(i+.5); pad(m,x-iw/2+.004,x+iw/2-.004,h+.165,h+.325,-d/2+.2,d/2+.01,.055,.03); cushion(m,iw*.98,.5,.24,x,.68,-d/2+.29,0,78+rnd.uniform(-3,3),0,.4)
    if pil: cushion(pil[0],.46,.46,.19,-w/2+a+.2,.71,-d/2+.45,24,66,8); cushion(pil[1],.42,.42,.17,w/2-a-.2,.69,-d/2+.45,-28,64,-6)
def cushions(m,x,y,z,ry,rx,s=.45): cushion(m,s,s,.18,x,y,z,ry,rx,rnd.uniform(-8,8))
def throw(m,x0,x1,y,z0,z1,drop,seed=0):   # a folded blanket laid over an edge at z1
    bm=bmesh.new(); V=[]; n=26; path=[(z0+(z1-z0)*i/9,y+.012) for i in range(10)]+[(z1+.012,y-drop*i/8) for i in range(1,9)]
    for j,(z,yy) in enumerate(path):
        V.append([bm.verts.new((x0+(x1-x0)*i/n+noise.noise(Vector((j*.3,i*.2,seed)))*.012,yy+abs(noise.noise(Vector((i*.45+seed,j*.12,1))))*.018,z+(noise.noise(Vector((i*.5,j*.2,seed)))*.02 if j>9 else 0))) for i in range(n+1)])
    for a,b in zip(V,V[1:]):
        for i in range(n): bm.faces.new((a[i],b[i],b[i+1],a[i+1]))
    emit(m,bm,smooth=180)
def duvet(m,w,l,y,t=.09,z0=-.4,seed=1,over=.22):   # bedspread that falls over the sides, with sleep creases
    bm=bmesh.new(); nx,nz=70,60; V=[]
    for j in range(nz+1):
        r=[]
        for i in range(nx+1):
            u=(i/nx*2-1)*(w/2+over); v=z0+(l-z0)*j/nz; e=max(0,abs(u)-w/2); f=max(0,v-(l-over)); x=math.copysign(min(abs(u),w/2+.02+.05*min(e/over,1)),u) if u else 0; zz=min(v,l-over+.02+.05*min(f/over,1)); q=max(e,f)
            c=noise.noise(Vector((u*2.1+seed,v*1.6,0)))*.022+noise.noise(Vector((u*5+v*3,v*4-u*2,seed)))*.011; k=math.sin((v if e>f else u)*16+seed)*.016*min(q/over*1.6,1); yy=y+t*(1-min(1,(q/.07))**2*.4)+c*(1-min(q/over,1))-max(0,q-.03)
            r.append(bm.verts.new((x+math.copysign(k,u)*(e>0),yy,zz+(k if f>0 else 0))))
        V.append(r)
    for a,b in zip(V,V[1:]):
        for i in range(nx): bm.faces.new((a[i],b[i],b[i+1],a[i+1]))
    emit(m,bm,smooth=180)
def bed(w=1.9,l=2.08,wood='walnut',spread='linenw',head='rust',tw='ochre'):   # head at -z
    pad(wood,-w/2-.05,w/2+.05,.12,.32,-l/2,l/2+.04,.02,0,3,0)
    for x in(-1,1):
        for z in(-1,1): box('dark',x*(w/2-.12)-.03,x*(w/2-.12)+.03,0,.13,z*(l/2-.15)-.03,z*(l/2-.15)+.03)
    box(wood,-w/2-.62,w/2+.62,.0,1.12,-l/2-.12,-l/2-.07,.004); n=6; pw=(w+.1)/n
    for i in range(n): x=-w/2-.05+pw*(i+.5); pad(head,x-pw/2+.003,x+pw/2-.003,.42,1.28,-l/2-.07,-l/2+.01,.028,.016,6,.003)
    pad('linenw',-w/2+.02,w/2-.02,.31,.53,-l/2+.02,l/2,.06,.008); duvet(spread,w,l/2+.2,.5,.08,-.52,seed=rnd.random()*9)
    for x in(-1,1): cushion('linenw',.72,.48,.2,x*.46,.63,-l/2+.27,x*3,16,0); cushion('linen',.68,.46,.18,x*.44,.74,-l/2+.17,x*-4,48,0)
    cushion(tw,.62,.32,.15,.04,.78,-l/2+.42,4,56,0); duvet(tw,w+.09,l/2+.26,.6,.075,l/2-.6,seed=3,over=.15)
def door(w,h,ang,m='door',t=.04,side=1,plain=False):   # leaf hinged at x=0, opens by ang; frame around it
    box(m,0,.06,0,h,-.13,.13); box(m,w-.06,w,0,h,-.13,.13); box(m,0,w,h-.06,h,-.13,.13)
    for z in(-.137,.137):
        s=1 if z>0 else -1
        for a in((-.07,.008,0,h+.062),(w-.008,w+.07,0,h+.062),(-.07,w+.07,h-.008,h+.07)): box(m,a[0],a[1],a[2],a[3],min(z-s*.02,z+s*.004),max(z-s*.02,z+s*.004),.003)
    with at(.062,0,.1*side,-ang*side):
        W=w-.128; H=h-.07; box(m,0,W,.008,H,-t/2,t/2,.002)
        for f in(-1,1):
            for y0,y1 in((.16,.92),(1.06,H-.14)):
                for r in range(2):
                    k=.10+r*.03; z=f*(t/2+.004-(.008 if r else 0)); 
                    if r==0:
                        for a in((k,W-k,y0,y0+.018),(k,W-k,y1-.018,y1),(k,k+.018,y0,y1),(W-k-.018,W-k,y0,y1)): box(m,a[0],a[1],a[2],a[3],min(0,f*(t/2+.009)),max(0,f*(t/2+.009)),.004)
                    else: box(m,k+.03,W-k-.03,y0+.06,y1-.06,min(0,f*(t/2+.006)),max(0,f*(t/2+.006)),.005)
            cyl('brass',.026,.008,W-.06,.0,0,16) if False else None
            with at(W-.065,1.02,f*t/2,0,1,90*f): cyl('brass',.026,.01,0,0,0,20); cyl('brass',.009,.045,0,0,0,12)
            tube('brass',[(W-.065,1.02,f*(t/2+.045)),(W-.10,1.02,f*(t/2+.05)),(W-.19,1.018,f*(t/2+.048))],.009,10)
def base(x0,x1,z0,z1,y=0,h=.86,face='z',f=1,m='olive',top='whitestone',unit=.6,drawers=(),over=.02,topm=True):   # kitchen units; the doors look along `face`, side f
    a,b=(x0,x1) if face=='z' else (z0,z1); c0,c1=(z0,z1) if face=='z' else (x0,x1); fr=c1 if f>0 else c0; bk=c0 if f>0 else c1; B=lambda mt,p,q,u,v,d0,d1,r=.0015:box(mt,*((p,q,u,v,min(d0,d1),max(d0,d1)) if face=='z' else (min(d0,d1),max(d0,d1),u,v,p,q)),r)
    B('black',a+.01,b-.01,y,y+.1,bk,fr-f*.06); B(m,a,b,y+.1,y+h,bk,fr-f*.02); n=max(1,round((b-a)/unit)); w=(b-a)/n
    for i in range(n):
        p,q=a+i*w+.0015,a+(i+1)*w-.0015
        for u,v in ([(y+.105,y+.36),(y+.363,y+.61),(y+.613,y+h-.02)] if i in drawers else [(y+.105,y+h-.02)]):
            B(m,p,q,u,v,fr-f*.02,fr); c=(p+q)/2; hy=v-.045; B('brass',c-.09,c+.09,hy,hy+.012,fr+f*.022,fr+f*.032,.003); [B('brass',c+s*.08-.005,c+s*.08+.005,hy,hy+.012,fr,fr+f*.03,.001) for s in(-1,1)]
    if topm: B(top,a-over*0,b+over*0,y+h,y+h+.035,bk,fr+f*.025,.003)
def tall(x0,x1,z0,z1,y,h,face='x',f=1,m='walnutv',n=4,split=None):
    a,b=(x0,x1) if face=='z' else (z0,z1); c0,c1=(z0,z1) if face=='z' else (x0,x1); fr=c1 if f>0 else c0; bk=c0 if f>0 else c1; B=lambda mt,p,q,u,v,d0,d1,r=.0015:box(mt,*((p,q,u,v,min(d0,d1),max(d0,d1)) if face=='z' else (min(d0,d1),max(d0,d1),u,v,p,q)),r)
    B('dark',a,b,y,y+.08,bk,fr-f*.05); B(m,a,b,y+.08,y+h,bk,fr-f*.02); w=(b-a)/n
    for i in range(n):
        p,q=a+i*w+.0015,a+(i+1)*w-.0015; V=[(y+.083,y+h-.003)] if not split else [(y+.083,y+split-.0015),(y+split+.0015,y+h-.003)]
        for u,v in V: B(m,p,q,u,v,fr-f*.02,fr); s=q-.04 if i%2==0 else p+.04; hh=min(.5,(v-u)*.5); c=max(u+.06,min(y+1.05,v-.06-hh/2)-hh/2); B('brass',s-.005,s+.005,c,c+hh,fr+f*.022,fr+f*.034,.003); [B('brass',s-.005,s+.005,c+k*hh*.86+.02,c+k*hh*.86+.032,fr,fr+f*.03,.001) for k in(0,1)]
def shelf_books(x0,x1,y,z,d=.2,seed=0,ry=0):
    r=random.Random(seed); x=x0; cols=['rust','ochre','green','linen','dark','leather','linenw','olive','door']
    while x<x1-.05:
        t=r.uniform(.016,.045); h=r.uniform(.17,.26); 
        if r.random()<.08: x+=.05; continue
        box(r.choice(cols),x,x+t,y,y+h,z-d*r.uniform(.68,.8),z,.002); x+=t+.0015
def frame(m,w,h,x,y,z,ry,art,b=.03):   # a picture on the wall, with a mount
    with at(x,y,z,ry):
        for a in((-w/2,w/2,h/2-b,h/2),(-w/2,w/2,-h/2,-h/2+b),(-w/2,-w/2+b,-h/2+b,h/2-b),(w/2-b,w/2,-h/2+b,h/2-b)): box(m,*a,0,.028,.002)
        box('linenw',-w/2+b,w/2-b,-h/2+b,h/2-b,.004,.012,0); k=.07; plane(art,-w/2+b+k,w/2-b-k,-h/2+b+k,h/2-b-k,.0135)
def plane(m,x0,x1,y0,y1,z):
    bm=bmesh.new(); l=bm.loops.layers.uv.new('uv'); f=bm.faces.new([bm.verts.new(p) for p in((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z))])
    for lp,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1))): lp[l].uv=u
    emit(m,bm,uv='own')
def rug(m,x,y,z,w,d,ry=0):
    with at(x,y,z,ry):
        bm=bmesh.new(); l=bm.loops.layers.uv.new('uv'); n=20; V=[[bm.verts.new(((i/n-.5)*w+noise.noise(Vector((j*.4,i*.1,w)))*.01,.012+abs(noise.noise(Vector((i*.5,j*.5,d))))*.003 if 0<i<n and 0<j<n else .008,(j/n-.5)*d)) for i in range(n+1)] for j in range(n+1)]
        for j in range(n):
            for i in range(n):
                f=bm.faces.new((V[j][i],V[j+1][i],V[j+1][i+1],V[j][i+1]))
                for lp,(a,b) in zip(f.loops,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): lp[l].uv=(a/n,1-b/n)
        emit(m,bm,uv='own',smooth=180); box(m,-w/2,w/2,.0,.008,-d/2,d/2,0)
        for s in(-1,1):
            for i in range(int(d/.035)): zz=-d/2+.02+i*.035; tube('linenw',[(s*w/2,.007,zz),(s*(w/2+.035),.005,zz+rnd.uniform(-.008,.008)),(s*(w/2+.06),.003,zz+rnd.uniform(-.012,.012))],.0025,4)
def tv(w,x,y,z,ry):
    h=w*.565
    with at(x,y,z,ry): box('black',-w/2,w/2,-h/2,h/2,.02,.05,.004); box('blackglass',-w/2+.006,w/2-.006,-h/2+.012,h/2-.006,.0502,.0515,0)
def globe(x,y,z,top,r=.1,w=9):   # hanging glass globe on a brass rod
    tube('brass',[(x,y+r*1.02,z),(x,top,z)],.004,6); lathe('brass',[(0,.0),(.03,0),(.03,.05),(.012,.07),(0,.07)],x,y+r*.86,z,16); ball('bulb',r*.95,x,y,z,18); cyl('brass',.05,.02,x,top-.02,z,20); lamp(x,y,z,w,'point',size=r)
def tablelamp(x,y,z,h=.52,w=10,m='brass',sh='linenw'):
    lathe(m,[(0,0),(.075,0),(.078,.012),(.02,.03),(.045,.09),(.052,.14),(.03,.2),(.012,.24),(.010,h-.12),(0,h-.12)],x,y,z,24); r=.15; bm=bmesh.new()
    a=[bm.verts.new((x+math.cos(i*math.tau/32)*r,y+h-.22,z+math.sin(i*math.tau/32)*r)) for i in range(32)]; b=[bm.verts.new((x+math.cos(i*math.tau/32)*r*.72,y+h,z+math.sin(i*math.tau/32)*r*.72)) for i in range(32)]
    for i in range(32): bm.faces.new((a[i],b[i],b[(i+1)%32],a[(i+1)%32]))
    emit('curtain',bm,smooth=60); ball('bulb',.03,x,y+h-.12,z,10); lamp(x,y+h-.1,z,w,'point',size=.05)
def chain(x,y0,y1,z,m='brass',r=.02):
    n=int((y1-y0)/(r*2.6))
    for i in range(n):
        y=y0+(i+.5)*(y1-y0)/n; h=(y1-y0)/n*.68; ax=i%2; P=[(x+(math.cos(a)*r*.6 if ax else 0),y+math.sin(a)*h,z+(0 if ax else math.cos(a)*r*.6)) for a in [k*math.tau/10 for k in range(11)]]; tube(m,P,r*.17,5)
def lampstand(h=.95):   # kuthu vilakku, the tall brass lamp
    k=h/.95; lathe('brass',[(0,0),(.15,0),(.155,.015),(.13,.035),(.07,.05),(.05,.075),(.03,.09),(.042,.12),(.024,.15),(.018,.3),(.034,.33),(.034,.35),(.018,.38),(.017,.56),(.04,.6),(.04,.62),(.02,.65),(.02,.72),(.09,.755),(.125,.785),(.12,.79),(.03,.775),(.02,.8),(.016,.84),(.03,.87),(.012,.9),(.006,.95),(0,.95)] if k==1 else [(r*k**.7,y*k) for r,y in [(0,0),(.15,0),(.155,.015),(.13,.035),(.05,.075),(.03,.09),(.042,.12),(.018,.3),(.034,.34),(.017,.56),(.04,.61),(.02,.72),(.12,.785),(.03,.775),(.016,.84),(.03,.87),(0,.95)]],seg=32)
    for i in range(5): a=i*math.tau/5; x,z=.1*k**.7*math.cos(a),.1*k**.7*math.sin(a); lathe('bulb',[(0,0),(.004,.004),(.0055,.012),(.003,.024),(0,.034)],x,.792*k,z,8)
    lamp(0,.9*k+.05,0,2.2,'point',size=.06)
def garland(pts,m='marigold',r=.021,seed=0):
    q=random.Random(seed); P=[Vector(p) for p in pts]; 
    for a,b in zip(P,P[1:]):
        n=max(1,int((b-a).length/(r*1.55)))
        for i in range(n): p=a.lerp(b,(i+.5)/n); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r*q.uniform(.85,1.1)); [setattr(v,'co',v.co*(1+noise.noise(v.co*190+p*20)*.22)+p) for v in bm.verts]; emit(m if q.random()>.16 else 'jasmine',bm,smooth=20)
def sag(a,b,d,n=12): a,b=Vector(a),Vector(b); return [a.lerp(b,i/n)-Vector((0,d*4*(i/n)*(1-i/n),0)) for i in range(n+1)]
def plate(x,y,z,ry,n=3):   # switch plate
    with at(x,y,z,ry):
        box('white',-.075,.075,-.045,.045,0,.008,.003)
        for i in range(n): box('white',-.06+i*.042,-.024+i*.042,-.028,.028,.006,.0115,.002)
def basin(x,y,z,ry,w=.9):
    with at(x,y,z,ry):
        base(-w/2,w/2,0,.5,0,.76,'z',1,'walnut','whitestone',w/2); lathe('porcelain',[(.0,.012),(.06,.012),(.15,.05),(.19,.11),(.2,.115),(.205,.11),(.17,.03),(.13,0),(0,0)],0,.796,.27,40); tube('brass',[(0,.79,.05),(0,1.04,.05),(0,1.08,.08),(0,1.08,.2),(0,1.05,.21)],.012,10); box('mirror',-w*.4,w*.4,1.15,2.0,.004,.012,0); [box('brass',a,b,c,d,.0,.016,.001) for a,b,c,d in((-w*.41,w*.41,1.14,1.15),(-w*.41,w*.41,2,2.01),(-w*.41,-w*.4,1.14,2.01),(w*.4,w*.41,1.14,2.01))]
def wc(x,y,z,ry):
    with at(x,y,z,ry):
        with at(0,0,.33,0,1): 
            bm=None; lathe('porcelain',[(0,.16),(.1,.16),(.14,.24),(.18,.36),(.185,.4),(.15,.4),(.12,.38),(.05,.26),(0,.25)],0,0,.02,36); lathe('porcelain',[(.1,.402),(.19,.402),(.192,.415),(.18,.425),(0,.425)],0,0,.02,36)
        pad('porcelain',-.17,.17,.15,.42,0,.3,.05,0,6,0); box('white',-.12,.12,1.0,1.17,0,.01,.002)
