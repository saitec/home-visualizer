# The ground floor rooms, the way the interior drawings show them. Sizes are in feet where the drawings are, x runs left to right as you face the wall.
from pieces import *
F=.3048; Y=LV[0]; TOP=LV[1]-.18; H=TOP-Y   # floor, ceiling, room height
CEIL=[]   # places taken by a made ceiling: no loose downlights there
def wall(x,z,ry): return at(x,Y,z,ry)   # stand at the left end of a wall: x along it, y up, z out into the room
def prism(m,P,z0,z1,smooth=30,uv=None):   # a flat shape cut out of a board
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P))); P=P if a>0 else P[::-1]; bm=bmesh.new(); A=[bm.verts.new((x,y,z0)) for x,y in P]; B=[bm.verts.new((x,y,z1)) for x,y in P]; n=len(P)
    bm.faces.new(B); bm.faces.new(A[::-1]); [bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i])) for i in range(n)]; bm.normal_update(); emit(m,bm,smooth=smooth)
def arc(cx,cy,r,a0,a1,n=16,ry=None): return [(cx+math.cos(math.radians(a0+(a1-a0)*i/n))*r,cy+math.sin(math.radians(a0+(a1-a0)*i/n))*(ry or r)) for i in range(n+1)]
def arch(x0,x1,y0,y1,n=18): r=(x1-x0)/2; return [(x0,y0),(x1,y0)]+arc((x0+x1)/2,y1-r,r,0,180,n)
def bead(m,P,r,z,closed=True): tube(m,[(x,y,z) for x,y in (P+[P[0]] if closed else P)],r,8)
def ring(m,x0,x1,y0,y1,b,z0,z1): [box(m,*a,z0,z1,.002) for a in((x0,x1,y1-b,y1),(x0,x1,y0,y0+b),(x0,x0+b,y0+b,y1-b),(x1-b,x1,y0+b,y1-b))]
def pic(m,x,y,w,h,z=0,wood='dark',b=.02,art_z=.012): ring(wood,x-w/2,x+w/2,y-h/2,y+h/2,b,z,z+.024); box('linenw',x-w/2+b,x+w/2-b,y-h/2+b,y+h/2-b,z,z+.008,0); plane(m,x-w/2+b,x+w/2-b,y-h/2+b,y+h/2-b,z+art_z)
def fret(w,h,x=0,y=0,z=0,m='iron',nx=1,t=.012):   # the straight-line grille in the windows
    for i in range(nx):
        a=x+w*i/nx; c=w/nx; v=lambda q,u0,u1:box(m,a+c*q-t/2,a+c*q+t/2,y+h*u0,y+h*u1,z,z+t,0); k=lambda q,u0,u1:box(m,a+c*u0,a+c*u1,y+h*q-t/2,y+h*q+t/2,z,z+t,0)
        [v(q,0,1) for q in(.02,.98,.2,.8)]; [v(.5,a0,a1) for a0,a1 in((0,.2),(.8,1))]; [k(q,0,1) for q in(.02,.98,.12,.88)]; k(.2,.2,.8); k(.8,.2,.8); [v(q,.32,.68) for q in(.36,.64)]; k(.32,.36,.64); k(.68,.36,.64); k(.5,.2,.36); k(.5,.64,.8); k(.42,.0,.2); k(.58,.8,1)
def lotus(x,y,s=.23,z=.0,stem=0,m='goldleaf'):   # brass lotus on the wall
    for a,L,w in((0,.62,.17),(27,.6,.13),(-27,.6,.13),(52,.58,.11),(-52,.58,.11),(82,.42,.09),(-82,.42,.09)):
        t=math.radians(90-a); c,q=math.cos(t),math.sin(t); P=[(x+(c*u-q*v)*s,y+(q*u+c*v)*s) for u,v in [(.06,0),(.2,w*.6),(L*.55,w),(L*.85,w*.5),(L,0),(L*.85,-w*.5),(L*.55,-w),(.2,-w*.6)]]; prism(m,P,z,z+.006)
    if stem: tube(m,[(x,y-stem,z+.003),(x,y+.01,z+.003)],.0025,5)
def eaves(x0,x1,y,z=0,m='dark',w=8/12*F,h=9/12*F):   # carved fringe under the ceiling
    n=max(1,round((x1-x0)/w)); w=(x1-x0)/n; box(m,x0,x1,y-h*.34,y,z,z+.018,.001)
    for i in range(n):
        a=x0+w*(i+.5); prism(m,[(a-w*.5,y-h*.3),(a-w*.5,y-h*.5),(a-w*.30,y-h*.72),(a-w*.17,y-h*.62),(a,y-h),(a+w*.17,y-h*.62),(a+w*.30,y-h*.72),(a+w*.5,y-h*.5),(a+w*.5,y-h*.3)],z+.001,z+.013); prism('goldleaf',[(a,y-h*.3),(a-.018,y-h*.46),(a,y-h*.62),(a+.018,y-h*.46)],z+.013,z+.0145)
def doors(m,x0,x1,y0,y1,n,z,d=.018,gap=.004,back=True,z0=None):   # a run of plain shutters with a shadow line between
    if back: box('black',x0,x1,y0,y1,(z-.02) if z0 is None else z0,z,0)
    w=(x1-x0)/n; [box(m,x0+i*w+gap/2,x0+(i+1)*w-gap/2,y0+gap/2,y1-gap/2,z,z+d,.0015) for i in range(n)]
def carcass(m,x0,x1,y0,y1,z1,n,z0=0,**k): box(m,x0,x1,y0,y1,z0,z1-.02,.001); doors(m,x0,x1,y0,y1,n,z1-.018,**k)
def framed(x0,x1,y0,y1,n,z,wood='walnutv',fill='rattan',b=.055,fills=None):   # shutters with a wooden frame round cane, glass or mirror
    w=(x1-x0)/n
    for i in range(n):
        a,c=x0+i*w+.002,x0+(i+1)*w-.002; ring(wood,a,c,y0+.002,y1-.002,b,z,z+.02); box((fills or [fill]*n)[i],a+b,c-b,y0+b,y1-b,z,z+.009,0)
        s=c-.02 if i%2==0 else a+.02; h=min(.3,(y1-y0)*.3); box('brass',s-.006,s+.006,(y0+y1)/2-h/2,(y0+y1)/2+h/2,z+.02,z+.032,.002)
def glasscab(x0,x1,y0,y1,n,d,shelves=2,goods=True,seed=0):   # bronze glass, lit from inside, with things on the shelves
    box('creamlam',x0,x1,y0,y1,0,.012,0); [box('goldleaf',a,b,c,e,0,d,.001) for a,b,c,e in((x0,x1,y0,y0+.018),(x0,x1,y1-.018,y1),(x0,x0+.018,y0,y1),(x1-.018,x1,y0,y1))]; r=random.Random(seed)
    for k in range(shelves+1):
        yy=y0+.018+(y1-y0-.018)*k/(shelves+1)
        if k: box('goldleaf',x0+.018,x1-.018,yy-.008,yy,.012,d-.03,0); box('bulb',x0+.03,x1-.03,yy-.013,yy-.009,d*.3,d*.3+.008,0)
        if goods:
            x=x0+.09
            while x<x1-.08: s=r.uniform(.8,1.2); (cyl('porcelain',.045*s,.05*s,x,yy,d*.45,16,.06*s) if r.random()<.5 else lathe('steel',[(.025,0),(.004,.012),(.004,.07),(.034,.10),(.036,.16),(.03,.16),(.0,.10)],x,yy,d*.45,14)); x+=r.uniform(.12,.2)
    w=(x1-x0)/n
    for i in range(n): ring('goldleaf',x0+i*w+.002,x0+(i+1)*w-.002,y0,y1,.022,d,d+.018)
    lamp((x0+x1)/2,y1-.05,d*.6,3,'point',size=.05)
def gridscreen(x0,x1,y1,cols,rows,z,r=.42,b=.03,m='dark',curve='',fillm='fluted'):   # fluted glass in a dark grid, one side of the top rounded
    P=[(x0,0),(x1,0)]+(arc(x1-r,y1-r,r,0,90,10) if 'r' in curve else [(x1,y1)])+(arc(x0+r,y1-r,r,90,180,10) if 'l' in curve else [(x0,y1)]); prism(fillm,P,z-.004,z+.004); bead(m,P,.019,z)
    top=lambda x:y1-(r-math.sqrt(max(0,r*r-(x-(x1-r))**2)) if 'r' in curve and x>x1-r else r-math.sqrt(max(0,r*r-((x0+r)-x)**2)) if 'l' in curve and x<x0+r else 0)
    for x in cols: box(m,x-b/2,x+b/2,0,top(x)-.01,z-.02,z+.02,.001)
    for y in rows: q=0 if y<=y1-r else r-math.sqrt(max(0,r*r-(y-(y1-r))**2)); box(m,x0+(q if 'l' in curve else 0),x1-(q if 'r' in curve else 0),y-b/2,y+b/2,z-.019,z+.019,.001)
    box(m,x0,x1,0,.05,z-.022,z+.022,.001)
def flutebar(m,x0,x1,y0,y1,z,p=.05): n=max(1,int((x1-x0)/p)); w=(x1-x0)/n; [cyl(m,w*.46,y1-y0,x0+w*(i+.5),y0,z,10,e=.001) for i in range(n)]
def woodsofa(w,m='greyhide',seats=3,wood='dark',pil=('linenw','rusthide')):   # low carved frame, rolled arms, hide cushions. Faces +z
    d=.92
    for s in(-1,1):
        for z in(-d/2+.05,d/2-.05): box(wood,s*(w/2-.04)-.035,s*(w/2-.04)+.035,0,.64,z-.035,z+.035,.006)
        box(wood,min(s*w/2,s*(w/2-.08)),max(s*w/2,s*(w/2-.08)),.62,.67,-d/2,d/2,.012); [box(wood,s*(w/2-.04)-.012,s*(w/2-.04)+.012,.22,.62,-d/2+.14+i*.13-.012,-d/2+.14+i*.13+.012,.002) for i in range(6)]
        tube(m,[(s*(w/2-.2),.60,-d/2+.12),(s*(w/2-.2),.60,d/2-.06)],.085,16); [cyl(wood,.05,.012,0,0,0,16) for _ in()]
    box(wood,-w/2,w/2,.17,.25,-d/2,d/2,.008); box(wood,-w/2,w/2,.82,.88,-d/2,-d/2+.05,.01); n=int(w/.13); [box(wood,-w/2+.09+i*(w-.18)/n-.011,-w/2+.09+i*(w-.18)/n+.011,.25,.82,-d/2+.012,-d/2+.036,.002) for i in range(n+1)]
    [box(wood,s*(w/2-.04)-.035,s*(w/2-.04)+.035,.6,.9,-d/2,-d/2+.07,.006) for s in(-1,1)]; iw=(w-.16)/seats
    for i in range(seats): x=-w/2+.08+iw*(i+.5); pad(m,x-iw/2+.004,x+iw/2-.004,.25,.43,-d/2+.08,d/2-.01,.04,.018,7); pad(m,x-iw/2+.01,x+iw/2-.01,.44,.80,-d/2+.05,-d/2+.2,.05,.02,6)
    for i,x in enumerate((-w/2+.42,-w/2+.78,.02,w/2-.78,w/2-.42)): cushion(pil[(i==1 or i==3)],.44,.44,.16,x,.66,-d/2+.33,rnd.uniform(-9,9),66,rnd.uniform(-6,6))
def softsofa(w,m='linenw',seats=3,leg='black',d=.95):   # pale low sofa on a thin dark base
    box(leg,-w/2+.04,w/2-.04,.15,.18,-d/2+.05,d/2-.05,.004); [tube(leg,[(s*(w/2-.12),.16,q*(d/2-.12)),(s*(w/2-.03),0,q*(d/2-.03))],.014,8) for s in(-1,1) for q in(-1,1)]; pad(m,-w/2,w/2,.18,.33,-d/2,d/2,.04,.006,8); iw=(w-.36)/seats
    for s in(-1,1): pad(m,min(s*w/2,s*(w/2-.17)),max(s*w/2,s*(w/2-.17)),.2,.6,-d/2,d/2-.02,.06,.01,7)
    pad(m,-w/2,w/2,.2,.76,-d/2,-d/2+.2,.07,.01,8)
    for i in range(seats): x=-w/2+.18+iw*(i+.5); pad(m,x-iw/2+.004,x+iw/2-.004,.32,.47,-d/2+.18,d/2,.05,.025,7); cushion(m,iw*.95,.46,.2,x,.64,-d/2+.3,0,76,0,.4)
def club(m='rusthide',c='linenw'):   # square armchair: hide outside, linen inside
    [pad(m,min(s*.42,s*.36),max(s*.42,s*.36),.12,.62,-.4,.36,.02,.0,5,0) for s in(-1,1)]; pad(m,-.42,.42,.12,.70,-.42,-.36,.02,0,5,0); pad(m,-.36,.36,.14,.28,-.36,.36,.02,0,5,0); [cyl('black',.011,.14,s*.36,0,z,8) for s in(-1,1) for z in(-.36,.32)]; pad(c,-.355,.355,.28,.46,-.34,.37,.05,.02,7); pad(c,-.345,.345,.46,.88,-.35,-.17,.06,.02,7); cushion('bluelinen',.42,.42,.15,.04,.62,-.05,8,64,5)
def shellchair(m='taupe'):   # rounded dining chair on thin dark legs. Faces +z
    pad(m,-.23,.23,.42,.50,-.22,.24,.035,.012,7); [tube('black',[(s*.17,.43,z*.8),(s*.21,0,z)],.010,8) for s in(-1,1) for z in(-.2,.2)]
    bm=bmesh.new(); V=[]; n=18
    for i in range(n+1):
        a=math.radians(180+8+(164)*i/n); e=1-abs(i/n*2-1)**4; lo=.56-.05*(1-e); hi=.60+.22*e; V.append([bm.verts.new((math.cos(a)*r*1.0,y,math.sin(a)*r+.03)) for r,y in((.245,lo),(.285,lo),(.30,(lo+hi)/2),(.29,hi),(.265,hi+.008),(.245,hi),(.25,(lo+hi)/2))])
    for a,b in zip(V,V[1:]): [bm.faces.new((a[k],b[k],b[(k+1)%7],a[(k+1)%7])) for k in range(7)]
    bm.faces.new(V[0]); bm.faces.new(V[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); emit(m,bm,smooth=60); [tube('black',[(s*.2,.47,-.05),(s*.245,.60,-.06)],.009,8) for s in(-1,1)]
def carpet(m,x,z,w,d,ry=0,h=.009):   # flat woven rug
    with at(x,Y,z,ry):
        bm=bmesh.new(); l=bm.loops.layers.uv.new('uv'); f=bm.faces.new([bm.verts.new(p) for p in((-w/2,h,d/2),(w/2,h,d/2),(w/2,h,-d/2),(-w/2,h,-d/2))]); [setattr(lp[l],'uv',u) for lp,u in zip(f.loops,((0,0),(1,0),(1,1),(0,1)))]; emit(m,bm,uv='own'); box(m,-w/2,w/2,0,h-.001,-d/2,d/2,0)
def roundrug(m,x,z,r,h=.008):
    bm=bmesh.new(); l=bm.loops.layers.uv.new('uv'); n=64; f=bm.faces.new([bm.verts.new((x+math.cos(-i*math.tau/n)*r,Y+h,z+math.sin(-i*math.tau/n)*r)) for i in range(n)]); [setattr(lp[l],'uv',(.5+.5*math.cos(-i*math.tau/n),.5-.5*math.sin(-i*math.tau/n))) for i,lp in enumerate(f.loops)]; emit(m,bm,uv='own'); tube(m,[(x+math.cos(i*math.tau/n)*r,Y+h/2,z+math.sin(i*math.tau/n)*r) for i in range(n+1)],.004,5)
def disc(m,r,h,n=32):   # a round picture lying flat, printed edge to edge
    bm=bmesh.new(); l=bm.loops.layers.uv.new('uv'); f=bm.faces.new([bm.verts.new((math.cos(-i*math.tau/n)*r,h,math.sin(-i*math.tau/n)*r)) for i in range(n)]); [setattr(lp[l],'uv',(.5+.46*math.cos(-i*math.tau/n),.5+.46*math.sin(-i*math.tau/n))) for i,lp in enumerate(f.loops)]; emit(m,bm,uv='own')
def baluster(x,y,h,z,m='dark',r=.02): lathe(m,[(r,0),(r,h*.08),(r*.55,h*.1),(r*.8,h*.13),(r*.5,h*.17),(r*.95,h*.33),(r*.6,h*.46),(r*.85,h*.5),(r*.6,h*.54),(r*.95,h*.67),(r*.5,h*.83),(r*.8,h*.87),(r*.55,h*.9),(r,h*.92),(r,h)],x,y,z,8)
def cove(x0,x1,z0,z1,y,b=.012): [box('bulb',*a,0) for a in((x0,x1,y,y+.005,z0,z0+b),(x0,x1,y,y+.005,z1-b,z1),(x0,x0+b,y,y+.005,z0+b,z1-b),(x1-b,x1,y,y+.005,z0+b,z1-b))]
def slab(m,x0,x1,z0,z1,y0,y1,r=.002): box(m,x0,x1,y0,y1,z0,z1,r)
def takes(x0,x1,z0,z1): CEIL.append((x0,x1,z0,z1))
def sconce(x,y,z=.0): box('brass',x-.03,x+.03,y-.06,y+.06,z,z+.012,.003); tube('brass',[(x,y+.03,z+.01),(x,y+.1,z+.06),(x,y+.13,z+.09)],.006,8); cyl('bulb',.032,.2,x,y-.12,z+.09,16); cyl('brass',.034,.012,x,y+.08,z+.09,16); lamp(x,y-.02,z+.09,6,'point',size=.05)
def pot(x,z,k=0,s=1.): asset(('potted_plant_01','potted_plant_02','potted_plant_04')[k],x,Y,z,rnd.random()*360,s)
# ---------- doors ----------
def maindoor(w,h):   # two dark leaves with brass, drawn from the middle, seen from both sides
    [box('dark',a,b,c,d,-.09,.09,.004) for a,b,c,d in((-w/2,-w/2+.07,0,h),(w/2-.07,w/2,0,h),(-w/2,w/2,h-.07,h))]; W=w/2-.07
    box('black',-.03,.03,.01,h-.07,-.012,.012,0)
    for s in(-1,1):
        box('darkv',min(s*.003,s*W),max(s*.003,s*W),.01,h-.07,-.025,.025,.003)
        for f in(-1,1):
            with at(0,0,0,0 if f>0 else 180):
                q=s; c=q*W/2
                for y,g in((h*.14,1),(h*.76,-1)):   # a pair of scrolls
                    for e in(-1,1): tube('goldleaf',[(c+e*(.02+.13*t),y+g*(.05*math.sin(t*3.1)+.03*t),.027) for t in[i/9 for i in range(10)]]+[(c+e*(.15+.035*math.cos(a)),y+g*(.03+.03*math.sin(a)),.027) for a in[i*.7 for i in range(7)]],.0055,6)
                    lotus(c,y-.01,.13,.025)
                [lathe('brass',[(.018,0),(.014,.008),(0,.012)],c+e*.16,y,0,12) for e in() for y in()]
                for y in(h*.27,h*.66):
                    for e in(-1,1):
                        with at(c+e*.14,y,.025,0,1,90): lathe('brass',[(0,0),(.02,0),(.016,.01),(0,.014)],0,0,0,12)
                box('goldleaf',q*.05-.012,q*.05+.012,h*.38,h*.56,.05,.062,.004); [box('goldleaf',q*.05-.008,q*.05+.008,yy,yy+.02,.025,.05,.001) for yy in(h*.4,h*.53)]
def carved(w,h,m='door',opn=(0,0)):   # the pooja's carved double door in its frame. Leaves turn away from the viewer
    b=.15
    for f in(1,):
        for a in((-w/2,-w/2+b,0,h),(w/2-b,w/2,0,h),(-w/2,w/2,h-b,h)): box(m,*a,-.24,.05,.01,2)
        for s in(-1,1):
            for i in range(int((h-.1)/.11)): y=.1+i*.11; ball(m,.032,s*(w/2-b/2),y,.05,8,.9); [tube(m,[(s*(w/2-b/2)+e*.022,y+.03,.05),(s*(w/2-b/2)+e*.05,y+.06,.056),(s*(w/2-b/2)+e*.03,y+.085,.05)],.009,5) for e in(-1,1)]
        for i in range(int((w-.2)/.12)): ball(m,.034,-w/2+.16+i*.12,h-b/2,.05,8)
        P=[(-.42,h)]+[(.42*math.cos(math.radians(180-i*10)),h+.24*math.sin(math.radians(i*10))) for i in range(1,18)]+[(.42,h)]; prism(m,P,-.05,.05); bead(m,P,.02,.05); [tube(m,[(0,h+.01,.055),(.33*math.cos(math.radians(a)),h+.19*math.sin(math.radians(a)),.055)],.016,6) for a in range(20,170,20)]; box(m,-w/2-.05,w/2+.05,h-.02,h+.035,-.05,.085,.01,2); ball(m,.05,0,h+.26,.02,12)
    W=w/2-b
    for s,o in zip((-1,1),opn):
        with at(s*W,0,-.03,(o if s<0 else -o)):
            A,B=(0,W-.003) if s<0 else (-(W-.003),0); box(m,A,B,.01,h-b,-.022,.022,.002); nx,ny=4,12; dx=(B-A-.06)/nx; dy=(h-b-.1)/ny
            for i in range(nx):
                for j in range(ny):
                    x,y=A+.03+dx*(i+.5),.06+dy*(j+.5)
                    for q in(-1,1): box(m,x-dx*.42,x+dx*.42,y-dy*.42,y+dy*.42,min(q*.02,q*.034),max(q*.02,q*.034),.006); box('dark',x-dx*.2,x+dx*.2,y-dy*.2,y+dy*.2,min(q*.03,q*.042),max(q*.03,q*.042),.004)
            [tube('black',[((W-.05)*(1 if s<0 else -1),.95,q*.03),((W-.05)*(1 if s<0 else -1),1.0,q*.075),((W-.05)*(1 if s<0 else -1),1.12,q*.075),((W-.05)*(1 if s<0 else -1),1.17,q*.03)],.009,8) for q in(-1,1)]
# ---------- rooms ----------
def sitout():
    x0,x1,zb,zf=-3.578,1.291,-4.117,-.32; L=x1-x0
    box('floor',-2.78,.52,Y-.2,Y,-.33,.12,0)   # floor under the arch, where the front door used to stand
    for h,z in((.155,.903),(.308,.666),(.461,.427)): box('redgranite',-2.5,.371,.0,h,.1,z,.004)   # three red granite steps
    for x,ry in((x0,90),(x1,-90)):   # tiles on both side walls
        with wall(x,zf if ry>0 else zb,ry): box('claytile',0,zf-zb,0,H-.35,.0,.022,0)
    with wall(x0,zb,0):
        d0,d1=2.056,2.056; c=x0*-1-1.143; box('panelcream',0,.45,0,H,0,.012,0) if 0 else None; hole=[(.449,1.014),(1.5,3.37),(3.84,4.406)]
        for x in [i*L/22+.03 for i in range(23)]:
            y=0 if not any(a-.06<x<b+.06 for a,b in hole) else 2.72; box('ceilbatten',x-.025,x+.025,y,H-.02,.0,.045,.002)
        for x,y in((.14,1.55),(.36,1.1),(1.25,.75),(1.27,2.65),(1.72,2.95),(2.18,2.86),(2.62,3.05),(3.05,2.86),(3.5,2.7),(3.62,.75),(4.52,1.1),(4.74,1.55)): box('ceilbatten',x-.09,x+.09,y,y+.09,.0,.10,.003); box('bulb',x-.07,x+.07,y-.005,y,.02,.08,0); lamp(x,y-.03,.06,2.2,'spot',size=.03,cone=120)
        for a,b in((.449,1.014),(3.84,4.406)): fret(b-a,2.3,a,.33,-.06); ring('black',a-.02,b+.02,.3,2.66,.035,-.1,.02)
    for x in [x0+i*L/22+.03 for i in range(23)]: box('ceilbatten',x-.013,x+.013,TOP-.03,TOP-.002,zb,-1.2,.001)
    for a,b in((x0+.74,-3.5),(x1-.74,-3.5),(x0+.74,-1.55),(x1-.74,-1.55)): cyl('black',.05,.1,a,TOP-.13,b,20); cyl('bulb',.038,.004,a,TOP-.134,b,16); lamp(a,TOP-.16,b,30,'spot',size=.04,cone=90)
    for s,x,ry in((-1,x0+.45,62),(1,x1-.45,-62)):
        with at(x,Y,-3.05,ry):   # low carved bench
            box('dark',-.62,.62,.36,.42,-.32,.32,.012,2); [lathe('dark',[(0,0),(.03,0),(.045,.05),(.03,.1),(.05,.2),(.04,.3),(.05,.36),(0,.36)],a*.52,0,b*.24,16) for a in(-1,1) for b in(-1,1)]; [baluster(-.56+i*.14,.42,.32,-.28,r=.018) for i in range(9)]; [baluster(e*.57,.42,.24,-.2+i*.13,r=.018) for e in(-1,1) for i in range(4)]; box('dark',-.62,.62,.74,.80,-.31,-.25,.012,2); [box('dark',e*.57-.025,e*.57+.025,.66,.70,-.3,.26,.008) for e in(-1,1)]; pad('linenw',-.54,.54,.42,.48,-.24,.28,.025,.01,7); cushion('linenw',.42,.42,.16,-.28,.64,-.12,12,68,4); cushion('green',.38,.38,.14,.26,.62,-.12,-14,68,-4)
    pot(x0+.36,-3.86,1,1.35); pot(x1-.36,-3.86,0,1.3); carpet('rugpale',-1.143,-2.6,2.6,1.6)
def yaazhi():   # the temple lion that carries the ceiling, carved in dark wood. Wall at x=0, it looks into the hall
    m='door'; box(m,0,.07,1.52,3.30,-.27,.27,.01,2); ring_=lambda y0,y1,x1,w:box(m,0,x1,y0,y1,-w,w,.012,2); ring_(1.52,1.60,.62,.25); ring_(1.60,1.66,.70,.27); ring_(1.44,1.52,.42,.2); ring_(3.20,3.30,.84,.27); ring_(3.10,3.20,.72,.23)
    P=[(.05,.0),(.50,.0),(.57,.05),(.50,.10),(.41,.13),(.46,.24),(.50,.34),(.46,.45),(.49,.55),(.60,.58),(.71,.55),(.77,.61),(.68,.68),(.55,.71),(.51,.80),(.53,.90),(.62,.93),(.74,.89),(.82,.95),(.73,1.01),(.64,1.03),(.74,1.06),(.84,1.13),(.80,1.22),(.68,1.28),(.60,1.36),(.46,1.42),(.30,1.42),(.05,1.44)]
    with at(0,1.66,0): 
        prism(m,P,-.10,.10,40); E=lambda x,y,a,b,t,q:(lambda c,s_:prism(m,[(x+c*a*math.cos(k*math.tau/22)-s_*b*math.sin(k*math.tau/22),y+s_*a*math.cos(k*math.tau/22)+c*b*math.sin(k*math.tau/22)) for k in range(22)],-t,t,60))(math.cos(math.radians(q)),math.sin(math.radians(q)))
        E(.27,.27,.25,.19,.135,60); E(.27,.27,.17,.12,.155,60); E(.30,.76,.20,.15,.13,-60); E(.30,.76,.13,.09,.15,-60); E(.53,1.17,.20,.15,.125,-15); E(.55,1.19,.12,.09,.145,-15); E(.60,.63,.13,.035,.12,0); E(.46,.045,.13,.04,.135,0)
        for f in(-1,1):
            ball('white',.028,.62,1.21,f*.135,10); ball('black',.014,.632,1.212,f*.158,8); [prism('white',[(.66+i*.03,1.03),(.675+i*.03,.985),(.69+i*.03,1.03)],f*.08-.008,f*.08+.008) for i in range(4)]; lathe('white',[(0,0),(.018,.0),(.012,.06),(0,.1)],.70,.92,f*.09,8)
            for x,y,r in((.12,1.32,.075),(.27,1.34,.07),(.41,1.32,.055),(.13,1.17,.075),(.28,1.18,.065),(.12,1.02,.075),(.26,1.03,.06),(.12,.87,.06),(.13,.52,.06),(.40,.95,.05)):   # curls of the mane
                tube(m,[(x+r*(1-t/22)*math.cos(t*.55),y+r*(1-t/22)*math.sin(t*.55),f*(.10+.035*math.sin(t/22*2.4))) for t in range(21)],.013,6)
            tube(m,[(.60+.05*math.cos(t*.3),1.24+.035*math.sin(t*.3),f*.135) for t in range(12)],.011,6)   # brow
            for i in range(9): ball(m,.018,.40+.13*math.cos(-.9+i*.24),.98+.13*math.sin(-.9+i*.24)-.02,f*.105,8)   # a string of bells
            [tube(m,[(.5+i*.028,.03,f*.10),(.545+i*.018,.012,f*.13)],.012,6) for i in range(3)]
        lathe(m,[(0,0),(.09,0),(.10,.05),(.07,.10),(.085,.16),(.05,.22),(.055,.26),(0,.31)],.66,0,0,16)   # small lotus bud under the paw
        lathe(m,[(0,0),(.05,0),(.09,.05),(.06,.10),(.02,.12),(0,.14)],.60,-.20,0,14)
def foyer():
    x0,x1=-3.578,1.291; zb=-4.347
    with at((-2.056-.23)/2,Y,-4.232,0): maindoor(1.826,2.44); box('wall',-.92,.92,2.43,H-.33,-.1,.1,0)
    for x in(-3.129,.263):
        with at(x,Y,zb-.012,180): fret(.565,2.3,-.565,.33,.03); box('blind',-.60,.035,1.15,2.7,.05,.062,0); [box('blind',-.60,.035,1.15+i*.22,1.165+i*.22,.05,.07,.002) for i in range(4)]
    with wall(x1-.06,-7.55,-90):   # console, mirror, and the panel that hides the switchboard
        box('panelcream',0,3.19,.1,H-.35,-.05,.014,0); a=.06; box('oakframe',a,a+1.83,.16,.95,.02,.42,.008); w=1.83/4; [cyl('oakframe',.018,.17,a+.08+i*.835,0,z,10) for i in range(3) for z in(.08,.36)]
        for i in range(4): x=a+w*i; P=arch(x+.05,x+w-.05,.21,.89); prism('rattan',P,.42,.428); bead('oakframe',P,.012,.43); s=x+w-.025 if i%2==0 else x+.025; box('brass',s-.005,s+.005,.5,.64,.42,.44,.002)
        asset('ornate_mirror_01',a+.92,1.62,.03,0,1.45); asset('brass_vase_02',a+.35,.95,.22,20,.9); bush_('s3',a+1.45,.95,.22,1.5); asset('book_encyclopedia_set_01',a+.95,.95,.22,90,.8)
        for i in range(3):
            for j in range(13): x,y=2.05+i*.2,.12+j*.235; box('whitestone',x+.004,x+.196,y,y+.228,.014,.03,.004); ring('whitestone',x+.04,x+.16,y+.05,y+.18,.018,.03,.042)
    with wall(x0+.06,zb-.02,90):   # a small carved shrine on the wall, under its own tower
        box('panelcream',0,3.19,.1,H-.35,-.05,.014,0); c=1.55; box('door',c-.81,c+.81,.92,1.0,.014,.42,.01,2); box('door',c-.42,c+.42,.8,.92,.014,.34,.006); [ball('brass',.016,c+s*.2,.86,.35,10) for s in(-1,1)]; [prism('door',[(0,0)]*0 or [(c+s*.6-.04,.55),(c+s*.6+.04,.55),(c+s*.6+.04,.92),(c+s*.6-.04,.92)],.02,.12) for s in(-1,1)]
        for s in(-1,1): lathe('door',[(0,0),(.05,0),(.05,.04),(.03,.07),(.042,.12),(.026,.2),(.03,.75),(.045,.8),(.055,.9),(.06,.95),(0,.95)],c+s*.68,1.0,.33,18)
        t=1.95
        for i,(w,d,h) in enumerate(((1.66,.46,.07),(1.78,.52,.05),(1.46,.4,.1),(1.56,.45,.04),(1.18,.34,.1),(1.28,.38,.04),(.86,.27,.12),(.95,.31,.04))): box('door' if i%2 else 'dark',c-w/2,c+w/2,t,t+h,.014,.014+d,.006,2); t+=h
        [lathe('door',[(0,0),(.03,0),(.038,.03),(.02,.07),(0,.1)],c-.8+i*.16,2.07,.5,10) for i in range(11)]; [lathe('brass',[(0,0),(.028,0),(.022,.03),(.03,.05),(.012,.08),(0,.13)],c-.4+i*.133,t,.17,12) for i in range(7)]
        pic('mo_red',c-.31,1.42,.56,.62,.02,'goldleaf'); pic('mo_gold',c+.31,1.42,.56,.62,.02,'goldleaf'); asset('brass_vase_03',c-.55,1.0,.2,0,1); asset('brass_vase_03',c+.55,1.0,.2,0,1)
        with at(c,1.0,.24): lathe('brass',[(0,0),(.05,0),(.03,.02),(.05,.04),(.075,.075),(.07,.075),(.03,.05),(0,.05)],0,0,0,20); lathe('bulb',[(0,0),(.005,.005),(.006,.014),(0,.036)],0,.075,0,8)
        lamp(c,1.9,.3,4,'point',size=.05)
    for x,ry in((x0+.05,0),(x1-.05,180)):   # the pair of yaazhi, high on each side where the hall opens
        with at(x,Y,-7.80,ry): yaazhi()
    X,Z=-1.143,-5.95; takes(X-1.3,X+1.3,Z-1.3,Z+1.3); q=1.22; [slab('ceillouvre',*a,TOP-.05,TOP-.004,.002) for a in((X-q,X+q,Z-q,Z-.95),(X-q,X+q,Z+.95,Z+q),(X-q,X-.95,Z-.95,Z+.95),(X+.95,X+q,Z-.95,Z+.95))]; slab('ceilstretch',X-.95,X+.95,Z-.95,Z+.95,TOP-.03,TOP-.004); cove(X-.93,X+.93,Z-.93,Z+.93,TOP-.045)
    slab('ceilwood',X-.8,X+.8,Z-.8,Z+.8,TOP-.13,TOP-.06,.004); [cove(X+a-.31,X+a+.31,Z+b-.31,Z+b+.31,TOP-.135,.012) for a in(-.4,.4) for b in(-.4,.4)]; lamp(X,TOP-.3,Z,34,'point',size=.3)
    for a,b in((-3.0,-6.9),(.7,-6.9),(-3.0,-5.0),(.7,-5.0)): lamp(a,TOP-.04,b,20,'spot',size=.04,cone=95)
def bush_(k,x,y,z,s):
    import furnish; furnish.bush(k,x,y,z,s)
def drawing():
    x0,x1,zb,zf=1.52,8.92,-10.965,-6.105
    with wall(3.51,zb,0):   # woven panels either side of plain ones
        a=4*F; b=13*F; e=17*F; [box('herring',p,q,.0,H,-.1,.03,.002) for p,q in((0,a),(b,e))]; [box('creamlam',a+i*F*3+.003,a+(i+1)*F*3-.003,0,H,-.1,.024,.003) for i in range(3)]; box('black',a,b,0,H,0,.012,0)
        for i,m in enumerate(('ab_dark','ab_pale','ab_dark')): pic(m,a+1.37-.72+i*.72,5.83*F+.05,.68,1.1,.025,'rust',.008)
    with wall(x1,zf,-90 if 0 else 180): pass
    with wall(x1,zf,180): box('brickred',.0,x1-x0-.5,0,H,-.1,.022,0)
    with wall(x1,zf-.022,180):
        for i in range(5):
            for j in range(3):   # hand painted plates
                x=2.52+(i-0)*.385; y=6*F+(j-1)*.385; c=('mo_green','mo_gold','mo_red','mo_blue','mo_cream','mo_lotus')[(i*2+j*3)%6]
                with at(x,y,0,0,1,90): lathe('porcelain',[(0,.004),(.07,.004),(.115,.016),(.13,.026),(.127,.03),(.112,.021),(.07,.009),(0,.009)],0,0,0,28); disc(c,.108,.0245)
        for x in(1.48,5.05): sconce(x,5.42*F+.15)
    with wall(x0-.0,zf,90):   # open shelves on the pillar side
        W=4*(14/12*F)+.1; D=.5; w=W/4; box('creamlam',0,W,0,H,0,.012,0); [box('darkv',i*w-.02,i*w+.02,0,H,0,D,.002) for i in range(5)]; R=((1.92,5.5,9.08),(1.92,3.67,5.42,7.17),(3.67,7.25),(1.92,5.5,9.08)); r=random.Random(4)
        for i,ys in enumerate(R):
            for y in ys:
                box('dark',i*w,(i+1)*w,y*F-.018,y*F+.018,.01,D,.002)
                if r.random()<.8: asset(r.choice(['ceramic_vase_01','ceramic_vase_03','brass_vase_04','ceramic_vase_04','antique_ceramic_vase_01','carved_wooden_elephant']),(i+.5)*w,y*F+.018,D*.5,r.uniform(-30,30),.85)
        box('dark',0,W,0,.08,0,D-.02,.002)
    # the screen of long rings across the corner, open in the middle
    A=Vector((1.62,0,-7.62)); B=Vector((3.44,0,-10.9)); d=(B-A); L=d.length; ang=math.degrees(math.atan2(-d.z,d.x)); w=.385
    with at(A.x,Y,A.z,ang):
        for k,x in enumerate((.21,.62,L-1.45,L-1.045,L-.64,L-.235)):
            s=(k%2==0); h=H-.3; a=.15; m=a+h*(.58 if s else .40)
            for y0,y1,mm in((a,m,'silk' if s else 'rattan'),(m,a+h,'rattan' if s else 'silk')):
                r=w/2-.012; P=arc(x,y0+r,r,180,360,12)+arc(x,y1-r,r,0,180,12); prism(mm,P,-.005,.005); bead('dark',P,.013,0)
            [cyl('dark',.012,.15,x,y,0,10) for y in(0,H-.15)]; [cyl('dark',.035,.012,x,y,0,14) for y in(0,H-.012)]
    carpet('ruggrid',5.55,-8.5,4.5,3.3)
    with at(5.35,Y,-10.34,0): woodsofa(2.75)
    with at(5.35,Y,-6.72,180): woodsofa(2.75)
    with at(8.05,Y,-8.5,-90): woodsofa(2.3,seats=2)
    with at(5.4,Y,-8.5):
        box('darkv',-.72,.72,.14,.33,-.42,.42,.006); [box('dark',a*.72-.035,a*.72+.035,0,.36,b*.42-.035,b*.42+.035,.004) for a in(-1,1) for b in(-1,1)]; box('whitestone',-.76,.76,.35,.385,-.46,.46,.004); asset('book_encyclopedia_set_01',-.2,.385,.05,20,1,only=['book01']); asset('brass_vase_04',.32,.385,-.08,0,1.1)
    for x,z in((3.45,-6.5),(7.25,-6.5),(7.25,-10.5)):
        with at(x,Y,z): box('dark',-.27,.27,.5,.535,-.27,.27,.004); [box('dark',a*.24-.02,a*.24+.02,0,.5,b*.24-.02,b*.24+.02,.002) for a in(-1,1) for b in(-1,1)]; box('dark',-.25,.25,.14,.16,-.25,.25,.002)
        tablelamp(x,Y+.535,z,.46,9)
    pot(8.3,-6.6,1,1.5); pot(2.75,-6.5,1,1.4); pot(8.35,-10.6,0,1.25)
    for p,q in((-10.9,-9.9),(-7.1,-6.2)): curtain('drape',p,q,Y+.03,TOP-.38,8.62,axis='z',seed=int(-p),amp=.05)
    curtain('curtain',-9.95,-9.2,Y+.03,TOP-.38,8.7,axis='z',seed=5,amp=.03,wave=.1); curtain('curtain',-7.8,-7.05,Y+.03,TOP-.38,8.7,axis='z',seed=7,amp=.03,wave=.1)
    X,Z=6.18,-8.54; a,b=7.125*F,5.17*F; takes(X-a,X+a,Z-b,Z+b); t=TOP-.002; slab('ceilstretch',X-a,X+a,Z-b,Z+b,t-.03,t-.01); [slab('ceilwood',*q,t-.09,t,.004) for q in((X-a,X+a,Z-b,Z-b+.08),(X-a,X+a,Z+b-.08,Z+b),(X-a,X-a+.08,Z-b,Z+b),(X+a-.08,X+a,Z-b,Z+b))]; slab('ceillouvre',X-a,X+a,Z-F,Z+F,t-.07,t-.03)
    [lamp(X+i*1.3,t-.16,Z+s*.95,15,'point',size=.35) for i in(-1,1) for s in(-1,1)]
    for s in(-1,1):
        for i in(-1.5,0,1.5): zz=Z+s*(b+.05); cyl('white',.028,.11,X+i,t-.13,zz,14); lamp(X+i,t-.12,zz,30,'spot',size=.03,cone=55,to=(0,-.75,s*.66))
def living():
    zf=-7.782; x0=-8.852; X=(-7.274-5.448)/2
    with wall(-3.7,zf,180):   # mustard wall round the carved door
        W=5.21; c=-3.7-X; dw=2.13; top=2.6
        for p,q,u,v in((.0,c-dw/2,0,H),(c+dw/2,W,0,H),(c-dw/2,c+dw/2,top,H)): box('mustard',p,q,u,v,0,.02,0)
        for x in(.08,W-.08): box('door',x-.06,x+.06,0,H,.0,.04,.004); [ball('door',.03,x,.1+i*.105,.045,8) for i in range(int((H-.1)/.105))]
        with at(c,0,.02): carved(dw,top,opn=(0,82))
    with wall(x0,zf,90):   # pillars and pictures
        def pillar(x): [box('dark',x-w/2,x+w/2,y0,y1,0,d,.006,2) for w,y0,y1,d in((.17,0,.16,.10),(.11,.16,H-.36,.07),(.15,H-.36,H-.28,.09),(.12,H-.28,H-.2,.08),(.2,H-.2,H-.1,.12),(.27,H-.1,H,.15))]
        a=.127; b=a+2.58*F; c=b+4.83*F+.1; d=c+2.67*F; pillar(a-.02); [pillar(x) for x in(b,c,d)]; [box('mustard',p,q,0,H,-.06,.02,0) for p,q in((a,b),(c,d))]
        box('dark',b,c,.84,.95,0,.05,.004); [ball('dark',.028,b+.09+i*.1,.895,.05,8) for i in range(int((c-b-.1)/.1))]
        m=(b+c)/2; pic('ab_dark',m-.38,1.85,.62,.95,.0,'oakframe'); pic('ab_pale',m+.38,1.85,.62,.95,.0,'oakframe'); [sconce(x,1.75,.02) for x in((a+b)/2,(c+d)/2)]
        with at(m,0,.58): softsofa(2.3,'linenw',3); cushion('green',.42,.42,.15,-.75,.68,.02,14,66,4); cushion('bluelinen',.42,.42,.15,.72,.68,.02,-14,66,-4)
        for x in((a+b)/2,(c+d)/2): cyl('white',.13,.22,x,.62,.3,24); tube('black',[(x+.13,.62,.3),(x+.15,0,.3)],.008,6); tube('black',[(x-.13,.62,.3),(x-.15,0,.3)],.008,6); tube('black',[(x,.62,.17),(x,0,.13)],.008,6); bush_('ca',x,.82,.3,.8)
    roundrug('ruggrey',-6.6,-9.7,1.35); asset('coffee_table_round_01',-6.75,Y,-9.75,20,.75)
    for x,z,r in((-7.0,-11.15,8),(-5.75,-11.05,-10)):
        with at(x,Y,z,r): club()
    X,Z=-6.24,-9.6; coffer(X,Z); asset('ceiling_fan',X,TOP-.1,Z,15,.95)
def coffer(X,Z,fan=0):
    a,b=2.33*F,2.62*F; takes(X-a,X+a,Z-b,Z+b); slab('ceilwood',X-a,X+a,Z-b,Z+b,TOP-.1,TOP-.05,.004); [slab('ceilwood',*q,TOP-.125,TOP-.03,.003) for q in((X-a,X+a,Z-b,Z-b+.05),(X-a,X+a,Z+b-.05,Z+b),(X-a,X-a+.05,Z-b,Z+b),(X+a-.05,X+a,Z-b,Z+b))]; cove(X-1.33*F,X+1.33*F,Z-1.62*F,Z+1.62*F,TOP-.105,.014); lamp(X,TOP-.3,Z,16,'point',size=.25)
def dining():
    zb=-17.829; x0=-8.912
    with wall(x0,zb,0):   # plain wall now, where the kitchen hatch was
        s0=x0*-1-6.83; box('wall',.0,s0-.02,0,H-.0,.0,.012,0)
        for y in(4.58,6.42,8.25,10.0): box('dark',.02,1.22,y*F-.02,y*F+.02,.012,.3,.004)
        box('dark',.02,1.45,2.75*F-.025,2.75*F+.025,.012,.36,.006); box('dark',.98,1.03,2.75*F,H-.12,.012,.07,.003); baluster(1.32,0,2.75*F-.025,.26,r=.035)
        r=random.Random(9); [asset(n,x,y*F+.02,.16,q,s) for n,x,y,q,s in(('ceramic_vase_04',.35,4.58,0,.8),('brass_vase_04',.7,4.58,20,1),('carved_wooden_elephant',.4,6.42,-20,1.2),('ceramic_vase_02',.75,8.25,0,.7),('brass_vase_03',.35,8.25,0,1),('mantel_clock_01',.6,2.77,0,.7))]
        a=s0; b=[a,a+2.42*F,a+4.92*F,a+7.42*F,a+9.83*F]; h=10.5*F; rows=[i*1.4*F for i in range(1,8)]
        # two fixed ends, one sliding leaf shut and one slid away
        gridscreen(b[0],b[1],h,[b[0]+1.1*F],rows,.05,curve='l'); gridscreen(b[3],b[4],h,[b[4]-1.1*F],rows,.05,curve='r'); gridscreen(b[1],b[2],h-.02,[b[1]+1.25*F],rows,.095); gridscreen(b[3]-.05,b[4]-.36,h-.36,[b[3]+1.25*F],rows[:-1],-.0+.012); box('dark',b[1],b[3],h-.03,h+.02,.03,.12,.003)
        c=(b[0]+b[4])/2; 
        for s in(-1,1): tube('dark',[(c+s*(b[4]-b[0])/2-s*.02+0*i,0,0) for i in range(2)],.001,4) if 0 else None
    with wall(-3.665,-18.36,0):   # console and two drawings by the lift
        c=.93; [pic(m,c+s*.36,1.72,.58,.78,.0,'dark',.045) for s,m in((-1,'mo_cream'),(1,'mo_cream'))]; box('dark',c-.72,c+.72,.83,.875,.02,.38,.006); P=arc(c,.83,.52,180,360,18,.68); tube('dark',[(x,y,.2) for x,y in P],.045,10); box('dark',c-.4,c+.4,.0,.05,.06,.34,.01,2); box('dark',c-.05,c+.05,.05,.17,.12,.28,.004)
        tablelamp(c-.55,.875,.2,.38,6); pic('ab_ink',c+.15,1.02,.24,.2,.16,'black',.02); asset('ceramic_vase_02',c+.52,.875,.2,0,.8)
    with wall(x0,-15.52,90): pic('ab_ink',.56,1.75,.82,.98,.0,'black',.02)
    X,Z=-6.24,-14.45
    with at(X,Y,Z):
        box('whitestone',-.55,.55,.725,.76,-1.5,1.5,.008,2); [box('teakv',a*.28-.09,a*.28+.09,0,.725,s*.85-.05,s*.85+.05,.006) for a in(-1,1) for s in(-1,1)]; box('teak',-.09,.09,.62,.725,-1.3,1.3,.004)
        for i in range(4):
            z=-1.08+i*.72
            for s in(-1,1):
                with at(s*(.70+rnd.uniform(-.01,.02)),0,z,-90*s+rnd.uniform(-5,5)): shellchair()
                box('black',s*.33-.15,s*.33+.15,.76,.7625,z-.2,z+.2,0); lathe('porcelain',[(0,.004),(.08,.004),(.12,.014),(.125,.018),(.122,.012),(.08,0),(0,0)],s*.33,.763,z,30)
        asset('ceramic_vase_03',0,.76,-.3,0,.7); bush_('s3',0,1.0,-.3,1.3); asset('wooden_bowl_01',0,.76,.42,0,.9); [asset(f,a,.79,.42+b,rnd.random()*360,1) for f,a,b in(('food_apple_01',.05,.03),('food_lime_01',-.05,.02),('food_pomegranate_01',0,-.06))]
    pot(-8.45,-16.2,1,1.25)
    for p,q in((-15.6,-14.75),(-12.3,-11.5)): curtain('drape',p,q,Y+.03,TOP-.38,-8.72,axis='z',seed=int(-p),amp=.05)
    # painted squares over the table, a wooden coffer before the kitchen
    Zc=-13.38; nx,nz=5,7; s=1.4*F; b=s*nz/2; a=s*nx/2; takes(X-a,X+a,Zc-b,Zc+b); slab('ceilwood',X-a,X+a,Zc-b,Zc+b,TOP-.07,TOP-.02,.004); M=('ceilgold','ceilred','ceilgreen')
    for i in range(nx+1): x=X-a+i*s; slab('ceilwood',x-.018,x+.018,Zc-b,Zc+b,TOP-.105,TOP-.06,.002)
    for j in range(nz+1): z=Zc-b+j*s; slab('ceilwood',X-a,X+a,z-.018,z+.018,TOP-.104,TOP-.06,.002)
    for i in range(nx):
        for j in range(nz):
            if (i+j)%2==0:
                x,z=X-a+(i+.5)*s,Zc-b+(j+.5)*s; m=M[0] if j%3==0 else M[1+(i//2+j)%2]
                with at(x,TOP-.074,z,0,1,90): plane(m,-s/2+.02,s/2-.02,-s/2+.02,s/2-.02,0)
    [lamp(X+u,TOP-.14,Zc+v,13,'spot',size=.04,cone=110) for u in(-.6,.6) for v in(-1.05,0,1.05)]; [cyl('bulb',.022,.006,X+u,TOP-.112,Zc+v,12) for u in(-.64,.64) for v in(-1.07,0,1.07)]
    coffer(X,-16.35)
def kitchen():
    L,Bk,Rt,Fr=-8.912,-23.016,-3.897,-18.06; m='creamlam'; ct,cb=.86,.895; up0,up1=6.25*F,9*F; D=.6
    def lower(x0,x1,n,drawers=()):
        box('black',x0,x1,0,.1,.0,D-.06,0); box(m,x0,x1,.1,ct-.03,0,D-.02,.001); box('black',x0,x1,ct-.035,ct,0,D-.03,0); w=(x1-x0)/n
        for i in range(n):
            if i in drawers: [doors(m,x0+i*w,x0+(i+1)*w,u,v,1,D-.018,back=False) for u,v in((.1,.44),(.45,ct-.035))]; box('black',x0+i*w,x0+(i+1)*w,.44,.45,D-.03,D-.005,0)
            else: doors(m,x0+i*w,x0+(i+1)*w,.1,ct-.035,1,D-.018,back=False)
    def loft(x0,x1,n): carcass(m,x0,x1,up1,H-.002,D-.02,n); box('bulb',x0,x1,up1-.006,up1-.001,D-.09,D-.075,0); [lamp(x0+(x1-x0)*(i+.5)/2,up1-.05,D-.12,5,'point',size=.08) for i in range(2)]
    def splash(x0,x1,y0=cb,y1=up1): box('whitestone',x0,x1,y0,y1,0,.012,0)
    with wall(L,Fr,90):   # hob wall
        W=Fr-Bk; lower(D,W-D,8,(4,5)); box('whitestone',0,W,ct,cb,0,D+.015,.003); a,b=-18.668-Fr,-19.886-Fr; a,b=-a,-b; splash(0,a-.04); splash(b+.04,W); splash(a-.04,b+.04,cb,1.13); loft(D,W-D,8)
        s0=b+.10; box(m,s0,s0+.82,up1-.5,up1,0,.34,.002); box(m,s0,s0+.82,up0,up0+.02,0,.34,.001); [box(m,x-.01,x+.01,up0,up1-.5,0,.34,0) for x in(s0+.01,s0+.81)]; [lathe('rust' if i%2 else 'ochre',[(0,0),(.05,0),(.05,.12),(0,.12)],s0+.12+i*.145,up0+.02,.18,16) for i in range(5)]
        h0=s0+.84; box(m,h0,h0+.94,up1-.3,up1,0,.34,.002); prism('blackglass',[(h0+.02,up0),(h0+.92,up0),(h0+.92,up1-.31),(h0+.02,up1-.31)],.02,.30); s1=h0+.96; e=W-D-.02; box(m,s1,e,up1-.5,up1,0,.34,.002); box(m,s1,e,up0,up0+.02,0,.34,.001); [lathe('rust' if i%2 else 'ochre',[(0,0),(.05,0),(.05,.12),(0,.12)],s1+.1+i*.145,up0+.02,.18,16) for i in range(3)]
        box('blackglass',h0+.05,h0+.89,cb,cb+.008,.07,.53,.002)
        for x,z in((.2,.18),(.2,.42),(.47,.3),(.74,.18),(.74,.42)): cyl('iron',.05,.012,h0+x,cb+.008,z,18); [box('iron',h0+x+c-.05,h0+x+c+.05,cb+.022,cb+.03,z-.004,z+.004,0) for c in(0,)]; box('iron',h0+x-.004,h0+x+.004,cb+.022,cb+.03,z-.05,z+.05,0)
        asset('pot_enamel_01',h0+.2,cb+.03,.42,30,.9); lamp(h0+.47,up0-.02,.2,5,'spot',size=.03); fret(b-a-.1,1.05,a+.05,1.2,-.1,'dark',2,.018); asset('potted_plant_04',b+.2,cb,.2,0,.8); asset('vintage_electric_kettle',.35,cb,.3,-60,.95)
        box('whitestone',.02,.62,1.45,1.475,.012,.3,.002); lathe('rust',[(0,0),(.09,0),(.17,.08),(.18,.16),(.165,.16),(.15,.08),(.0,.02)],.32,1.475,.16,28)
    with wall(L,Bk,0):   # window wall
        W=Rt-L; lower(D,W-D,10); box('whitestone',0,W-D,ct,cb,0,D+.015,.003); a,b=-7.3178-L,-5.4915-L; splash(0,a-.04); splash(b+.04,W-D); splash(a-.04,b+.04,cb,1.13); loft(D,W-.62,8)
        fret(b-a-.1,1.15,a+.05,1.2,-.1,'iron',3,.014); [box('white',a+.03,b-.03,1.2+i*.05,1.204+i*.05,-.05,-.015,0) for i in range(24)]
        with at(b+.05,0,0): glasscab(0,.94,up0,up1,2,.34,seed=3)
        t0=W-D; box(m,t0,W,.0,up1,0,D-.02,.001); box('steel',t0+.02,W-.02,.12,ct,D-.02,D,.003); [(box('blackglass',t0+.02,W-.02,u,u+.52,D-.02,D+.002,.004),box('steel',t0+.07,W-.07,u+.44,u+.455,D+.02,D+.035,.004)) for u in(1.0,1.55)]; carcass(m,t0,W,up1,H-.002,D-.02,1); doors(m,t0,W,2.1,up1-.004,1,D-.018,back=False)
        c=(a+b)/2; box('steel',c-.4,c+.4,.72,cb+.002,.1,.5,.02); box('black',c-.37,c+.37,cb+.0015,cb+.003,.13,.47,0); tube('steel',[(c,cb,.07),(c,cb+.32,.07),(c,cb+.38,.10),(c,cb+.38,.2),(c,cb+.33,.24)],.012,12); [lathe('dark',[(0,0),(.045,0),(.045,.1),(0,.1)],a-.6+i*.12,cb,.2,16) for i in range(4)]
    with wall(Rt,Bk,-90):   # store wall: door, crockery, fridge, tall cupboard
        d0=-21.509-Bk; d1=-20.668-Bk; splash(D,d0-.08,0,up1); W=Fr-Bk; loft(D,W,9); c0=d1+.08; c1=c0+1.0
        with at(c0,0,0): glasscab(0,c1-c0,.1,up1-.01,2,.5,5,seed=6)
        box('goldleaf',c0,c1,0,.1,0,.5,.001); f0=c1+.02; f1=f0+.95; box(m,f1+.01,W,.0,up1,0,D-.02,.001); doors(m,f1+.01,W,.1,up1,1,D-.018,back=False); box(m,f0,f1,2.1,up1,0,D-.02,.001); doors(m,f0,f1,2.1,up1,2,D-.018,back=False)
        box('steel',f0+.02,f1-.02,.03,2.05,.02,.68,.012,2); c=(f0+f1)/2-.08; box('black',c-.003,c+.003,.05,2.04,.67,.683,0); [box('chrome',c+s*.05-.01,c+s*.05+.01,.75,1.75,.71,.73,.005) for s in(-1,1)]; box('blackglass',c-.29,c-.12,1.05,1.42,.675,.684,.004)
    with wall(-6.23+.0,Fr,180):   # entrance wall
        W=-6.23-L; lower(.0,W-D,6); box('whitestone',0,W,ct,cb,0,D+.015,.003); splash(0,W); loft(.0,W-D,5)
        with at(0,0,.012): glasscab(0,1.95,up0,up1,4,.34,seed=8)
        box(m,1.96,W,up0,up1,.012,.352,.002); [lathe('steel',[(0,0),(.05,0),(.05,h),(0,h)],.2+i*.14,cb,.2,18) for i,h in enumerate((.2,.12,.12))]; asset('brass_pot_01',1.2,cb,.28,10,.7)
    # island: on the floor plan, black topped in the picture
    ix0,ix1,iz0,iz1=-7.05,-5.95,-21.35,-19.75
    with at((ix0+ix1)/2,Y,(iz0+iz1)/2): pad('creamlam',-.45,.45,.0,.86,-.74,.74,.12,0,5,0); pad('blackstone',-.56,.56,.86,.905,-.82,.82,.02,0,9,0); asset('wooden_bowl_01',.05,.905,.1,0,1.05); [asset(f,.05+a,.94,.1+b,i*50,1) for i,(f,a,b) in enumerate((('food_apple_01',.05,.02),('food_lime_01',-.05,.04),('food_apple_01',-.02,-.06)))]
    asset('bar_chair_round_01',-5.62,Y,-20.95,-90,.9); asset('bar_chair_round_01',-5.62,Y,-20.15,-90,.9)
def pooja():
    x0,xr,zb,zf=-8.852,-3.875,-7.55,-1.52; X=(x0+xr)/2; Zc=(zb+zf)/2; L=zf-zb; g='greenflute'
    def unit(a,b,n,d,flu=True):
        box('black',a,b,0,.08,0,d-.05,0); box('greenlam',a,b,.08,.72,0,d-.02,.001); w=(b-a)/n
        for i in range(n):
            for u,v in(((.085,.40),(.405,.715)) if flu else ((.085,.715),)):
                box(g if flu else 'greenlam',a+i*w+.002,a+(i+1)*w-.002,u,v,d-.02,d,.002)
                if flu: ball('goldleaf',.014,a+(i+.5)*w,(u+v)/2,d+.012,10)
        box('whitestone',a-.01,b+.01,.72,.755,0,d+.015,.004)
    with wall(x0,zf,90):   # idol wall, between the two windows
        c=L/2; w=8.5*F/2; box('whitestone',c-w,c+w,0,H-.0,-.06,.04,.002); wins=[(1.985678-1.52,3.203174-1.52),(5.783106-1.52,7.015096-1.52)]
        for p,q in((0,c-w),(c+w,L)):
            a,b=[t for t in wins if p-.2<t[0]<q+.2][0]; a-=.03; b+=.03; [box('charcoal',*t,-.06,.02,0) for t in((p,q,0,.32),(p,q,2.62,H),(p,a,.32,2.62),(b,q,.32,2.62))]; box('blind',a,b,.36,2.6,.002,.012,0); [box('blind',a,b,.36+i*.32,.375+i*.32,.002,.02,.003) for i in range(7)]; ring('whitestone',a-.03,b+.03,.3,2.65,.03,-.06,.03)
        for p,q in((0,c-w),(c+w,L)): eaves(p,q,H-.0,.03)
        P=arch(c-1.02,c+1.02,.98,3.05); bead('goldleaf',P[2:],.022,.045,False); [tube('goldleaf',[(c+s*1.02,.98,.045),(c+s*1.02,3.05-1.02,.045)],.022,8) for s in(-1,1)]; Q=arch(c-.65,c+.65,.98,2.72); prism('nichegold',Q,.04,.05); [bead('bulb',Q[2:],.012,.056,False)]; [tube('bulb',[(c+s*.65,.98,.056),(c+s*.65,2.72-.65,.056)],.012,6) for s in(-1,1)]; bead('whitestone',[(x*1.0,y) for x,y in arch(c-.70,c+.70,.98,2.77)][2:],.02,.06,False); lamp(c,2.3,.35,6,'point',size=.15)
        lotus(c,2.18,.3,.052,1.1); lotus(c-.36,1.75,.24,.052,.7); lotus(c+.36,1.75,.24,.052,.7)
        with at(c-w,0,.0): unit(0,2*w,4,.91)
        P=[(c+math.cos(math.radians(a))*1.02,math.sin(math.radians(a))*.80) for a in range(180,-1,-10)]
        with at(0,.755,.04,0,1,0):   # curved pedestal
            bm=bmesh.new(); A=[bm.verts.new((x,0,z)) for x,z in P]; B=[bm.verts.new((x,.2,z)) for x,z in P]; [bm.faces.new((A[i+1],A[i],B[i],B[i+1])) for i in range(len(P)-1)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update(); f=bm.faces[len(bm.faces)//2] if 0 else None; bm.faces.ensure_lookup_table(); [q.normal_flip() for q in bm.faces if q.calc_center_median().z*q.normal.z<0]; emit('greenlam',bm,smooth=60)
            bm=bmesh.new(); A=[bm.verts.new((c+(x-c)*1.02,.225,z*1.02)) for x,z in P]; B=[bm.verts.new((c+(x-c)*1.02,.2,z*1.02)) for x,z in P]; bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(len(P)-1)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces); emit('whitestone',bm,smooth=30)
        with at(c,.98,.3): pic('mo_lotus',0,.29,.42,.56,0,'goldleaf',.045); box('goldleaf',-.16,.16,0,.03,-.08,.04,.004)
        for s in(-1,1):
            with at(c+s*1.13,.755,.42): lampstand(.75)
            asset('brass_vase_03',c+s*.55,.98,.42,0,1.1); [tube('goldleaf',[(c+s*(w+u),H-.02,.12),(c+s*(w+u),H-v,.12)],.003,5) for u,v in((.2,1.0),(.36,.8))]; [lathe('brass',[(.045,0),(.042,.02),(.03,.07),(.012,.09),(0,.095)],c+s*(w+u),H-v-.09,.12,16) for u,v in((.2,1.0),(.36,.8))]
        with at(c-.98,.755,.62): asset('wooden_bowl_01',0,0,0,0,.8); [asset(f,a,.03,b,40,.9) for f,a,b in(('food_apple_01',.04,.02),('food_pomegranate_01',-.04,0))]
        lathe('brass',[(0,0),(.05,0),(.03,.02),(.05,.04),(.075,.075),(.07,.075),(.03,.05),(0,.05)],c+.5,.755,.78,20); lathe('bulb',[(0,0),(.005,.005),(.006,.014),(0,.036)],c+.5,.83,.78,8)
        [ball(['marigold','jasmine'][i%3==0],.02,c+.18+.09*math.cos(i*2.4)*math.sqrt(i/9),.995,.45+.09*math.sin(i*2.4)*math.sqrt(i/9),8) for i in range(10)]
    with wall(xr,zb,-90):   # wall of pictures, long cupboard below
        c=L/2; w=8.5*F/2
        for p,q in((0,c-w),(c+w,L)): box('charcoal',p,q,0,H,-.06,.02,0); eaves(p,q,H,.02)
        box('whitestone',c-w,c+w,.755,H,-.06,.04,.002); ring('bulb',c-w+.08,c+w-.08,1.25,H-.22,.012,.04,.046); unit(0,c-w,2,.74,False); unit(c+w,L,2,.74,False); unit(c-w,c+w,4,.74)
        for i,d in enumerate((.6,.4,.22)): box('whitestone',c-w,c+w,.755+i*.15,.905+i*.15,.0,d,.005)
        M=('mo_red','mo_gold','mo_blue','mo_lotus','mo_green','mo_cream')
        for i in range(5):
            for j in range(5): pic(M[(i*2+j*3)%6],c+(i-2)*.4,1.48+j*.37,.25,.31,.04,'black',.014)
        for s in(-1,1):
            for u,y in((.35,2.25),(1.05,2.25),(.7,1.88),(.35,1.52),(1.05,1.52)): x=c+s*(w+.12+u); box('dark',x-.15,x+.15,y,y+.03,.02,.26,.004); lathe('porcelain',[(0,0),(.05,0),(.055,.03),(.03,.06),(.035,.09),(.022,.12),(.025,.15),(0,.17)],x,y+.03,.14,14)
            with at(c+s*(w-.12),.755,.62): lampstand(.75)
            for u,v in((1.5,1.0),(1.68,.8)): tube('goldleaf',[(c+s*(w+u),H-.02,.14),(c+s*(w+u),H-v,.14)],.003,5); lathe('brass',[(.045,0),(.042,.02),(.03,.07),(.012,.09),(0,.095)],c+s*(w+u),H-v-.09,.14,16)
            [lotus(c+s*(w+u),y,.2,.022,y-.76) for u,y in((.25,1.25),(.45,1.42),(1.62,1.12))]; lamp(c+s*.6,H-.3,.35,6,'point',size=.1)
        [ball(['marigold','jasmine'][i%3==0],.02,c-.3+.09*math.cos(i*2.4)*math.sqrt(i/9),.92,.5+.09*math.sin(i*2.4)*math.sqrt(i/9),8) for i in range(12)]; asset('brass_pot_02',c+.45,.905,.5,0,.7); asset('brass_goblets',c-.7,.905,.5,0,.8)
    with at(X,Y,zb,0): [lotus(x,y,.24,.0,y) for x,y in((-1.95,1.0),(-1.7,1.35),(-1.42,.85),(1.45,.95),(1.7,1.4),(1.95,1.05))]
    roundrug('rugmandala',X+.05,Zc,1.0)
    for x,z,m in((X-.95,Zc-.75,'green'),(X-.95,Zc+.75,'linenw'),(X+1.0,Zc-.8,'linenw'),(X+1.0,Zc+.8,'green')): cushion(m,.55,.55,.12,x,Y+.06,z,90+rnd.uniform(-8,8),0,0,.3)
    with at(X-.95,Y,Zc,90): [box('door',-.14,.14,.14,.155,-.1,.1,.002)]; tube('door',[(-.12,0,-.09),(-.12,.15,.09)],.01,6); tube('door',[(.12,0,-.09),(.12,.15,.09)],.01,6); tube('door',[(-.12,0,.09),(-.12,.15,-.09)],.01,6); tube('door',[(.12,0,.09),(.12,.15,-.09)],.01,6); box('linenw',-.11,.11,.156,.172,-.08,.08,.002)
    curtain('curtain',x0+.1,x0+1.25,Y+.03,TOP-.38,zf-.16,seed=3,amp=.055); curtain('curtain',xr-1.35,xr-.8,Y+.03,TOP-.38,zf-.16,seed=4,amp=.055)
    # two shallow vaults overhead, lit from their edges
    a=3*F; takes(X-a,X+a,zb,zf); y0,y1=TOP-.26,TOP-.004; e=[-3,-2.25,-.5,.5,2.25,3]; [slab('ceilflat',X+e[i]*F,X+e[i+1]*F,zb+.01,zf-.35,y0,y1,.002) for i in(0,2,4)]
    for i in(1,3):
        p,q=X+e[i]*F,X+e[i+1]*F; r=(q-p)/2; bm=bmesh.new(); V=[[bm.verts.new((x,y,z)) for x,y in arc((p+q)/2,y0+.02,r,0,180,14,.22)] for z in(zb+.01,zf-.35)]; [bm.faces.new((V[0][k],V[0][k+1],V[1][k+1],V[1][k])) for k in range(14)]; bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.dot(Vector(((p+q)/2,y0-.4,0))-Vector((f.calc_center_median().x,f.calc_center_median().y,0)))<0]; emit('ceilcork',bm,smooth=60); [slab('bulb',s,s+.012,zb+.02,zf-.36,y0+.012,y0+.022,0) for s in(p+.004,q-.016)]; [lamp((p+q)/2,y0+.03,zb+(k+.5)*(L-.35)/3,8,'point',size=.1) for k in range(3)]
def bedroom():
    x0,x1,zb,zf=3.727,8.916,-23.016,-16.697
    with wall(x0,zb,0):   # window and cane wardrobes
        W=x1-x0; a=W-8.33*F; box('walnutv',a,W,0,H,0,.36,.002); framed(a,W,.62,H-.3,4,.36); framed(a,W,.1,.61,4,.36); box('walnutv',a,W,H-.3,H,.34,.375,.002)
    with wall(x0,zb,0): pad('white',.95,1.85,2.72,3.02,.0,.22,.05,0,4,0); box('black',1.0,1.8,2.735,2.745,.2,.226,0); box('grey',1.0,1.8,2.78,2.783,.215,.2215,0)
    curtain('drape',x0+.12,x0+.62,Y+.03,TOP-.4,zb+.16,seed=2,amp=.05); curtain('drape',6.0,6.34,Y+.03,TOP-.4,zb+.16,seed=6,amp=.05); curtain('curtain',x0+.6,x0+1.05,Y+.03,TOP-.4,zb+.1,seed=8,amp=.03,wave=.1); curtain('curtain',5.6,6.02,Y+.03,TOP-.4,zb+.1,seed=9,amp=.03,wave=.1)
    with wall(x1-.06,zb,-90):   # head of the bed: stepped panel of printed cork
        c=2.57; h=6.17*F; y0=3*F; y1=2.62; y2=y1+.33; y3=min(y2+.2,H-.12); s=.36; s2=.72; box('darkv',.38,6.31,0,y0,-.06,.035,.002); n=int(5.9/.12); [box('dark',.4+i*.12,.408+i*.12,.05,y0-.04,.035,.04,0) for i in range(n)]; box('dark',.38,6.31,y0-.05,y0,0,.055,.006)
        r=.1; st=lambda x,y,a0,a1:arc(x,y,r,a0,a1,5); P=[(c-h,y0),(c+h,y0)]+st(c+h-r,y1-r,0,90)+st(c+h-s-0+r,y1+r,270,180)[0:0]+[(c+h-s,y1)]+st(c+h-s-r,y2-r,0,90)+[(c+h-s2,y2)]+st(c+h-s2-r,y3-r,0,90)+st(c-h+s2+r,y3-r,90,180)+[(c-h+s2,y2)]+st(c-h+s+r,y2-r,90,180)+[(c-h+s,y1)]+st(c-h+r,y1-r,90,180); prism('floral',P,-.06,.02); bead('dark',P,.026,.02)
        with at(c,0,1.12):   # four short posts, linen and a dark throw
            w,l=1.85,2.05; box('dark',-w/2-.04,w/2+.04,.2,.36,-l/2,l/2,.012,2)
            for sx_ in(-1,1):
                lathe('dark',[(0,0),(.05,0),(.05,.3),(.035,.36),(.055,.42),(.03,.55),(.05,.75),(.03,.95),(.045,1.1),(.026,1.25),(.04,1.45),(.022,1.6),(.035,1.72),(.012,1.8),(0,1.86)],sx_*(w/2+.02),0,-l/2+.02,16); lathe('dark',[(0,0),(.045,0),(.05,.3),(.03,.36),(.05,.42),(.0,.5)],sx_*(w/2+.02),0,l/2-.02,16)
            P=[(-w/2,.5),(w/2,.5),(w/2,1.12)]+arc(w/2-.28,1.12,.16,0,90,6)+arc(-w/2+.28,1.12,.16,90,180,6)+[(-w/2,1.12)]; prism('bluelinen',P,-l/2+.0,-l/2+.05); bead('dark',P,.022,-l/2+.05)
            pad('linenw',-w/2+.02,w/2-.02,.34,.56,-l/2+.05,l/2-.02,.06,.008); duvet('bluelinen',w,l/2+.18,.53,.08,-.5,seed=4,over=.3); duvet('dark_cloth',w+.05,l/2-.15,.62,.06,.15,seed=3,over=.2)
            for s in(-1,1): cushion('bluelinen',.7,.48,.2,s*.45,.68,-l/2+.3,s*3,20,0); cushion('linenw',.6,.44,.17,s*.42,.8,-l/2+.27,s*-5,52,0)
            cushion('taupe',.55,.3,.14,0,.82,-l/2+.5,3,58,0)
        for s in(-1,1): x=c+s*1.32; box('dark',x-.25,x+.25,.42,.56,.06,.5,.006); [box('dark',x+a*.22-.018,x+a*.22+.018,0,.42,.28+b*.18-.018,.28+b*.18+.018,.002) for a in(-1,1) for b in(-1,1)]; ball('brass',.013,x,.49,.512,10); tablelamp(x,.56,.24,.4,8)
        d=4.98; box('dark',d-.2,6.2,.72,.78,.04,.5,.006); fret(1.1,1.0,d-.1,1.05,-.1); box('blind',d-.15,d+1.08,1.7,2.72,.0,.012,0)
        with at(d+.5,0,.85,180): lathe('oakframe',[(0,0),(.012,0),(.02,.43),(0,.43)],.19,0,.18,10); lathe('oakframe',[(0,0),(.012,0),(.02,.43),(0,.43)],-.19,0,.18,10); lathe('oakframe',[(0,0),(.012,0),(.02,.43),(0,.43)],.17,0,-.18,10); lathe('oakframe',[(0,0),(.012,0),(.02,.43),(0,.43)],-.17,0,-.18,10); pad('green',-.23,.23,.43,.5,-.22,.22,.03,.01,6); P=arc(0,.8,.21,0,360,24,.24)[:-1]; prism('rattan',P,-.235,-.225); bead('oakframe',P,.016,-.23)
    with wall(x1,zf,180):   # deep blue panels, fluted round the wardrobe door
        W=x1-x0; d0,d1=x1-6.958834,x1-6.161664; a,b=d0-.19,d1+.19; [box('navy',p+.002,q-.002,.1,H-.02,0,.018,.002) for p,q in((0,a*.5),(a*.5,a),(b,(b+W)/2),((b+W)/2,W))]; [box('navyflute',p,q,u,v,0,.03,.001) for p,q,u,v in((a,d0-.07,.0,H-.02),(d1+.07,b,.0,H-.02),(d0-.07,d1+.07,2.43,H-.02))]; box('white',.0,a,0,.1,0,.02,.002); box('white',b,W,0,.1,0,.02,.002)
    with wall(x0,-17.94,90):   # arched panel opposite the bed
        p=.82; w=10.67*F; c=p+w/2; s=.26; r=.12; h1=2.55; P=[(p,.1),(p+w,.1),(p+w,h1-r)]+arc(p+w-r,h1-r,r,0,90,5)+[(p+w-s,h1)]+[(c+math.cos(math.radians(t))*(w/2-s),h1+.12+.52*math.sin(math.radians(t))) for t in range(0,181,10)]+[(p+s,h1)]+arc(p+r,h1-r,r,90,180,5); prism('floral',P,0,.02); bead('dark',P,.026,.02)
        pic('ab_pale',c,1.72,1.25,.85,.02,'goldleaf',.035); box('dark',c-1.04,c+1.04,.72,.78,.03,.43,.012,2)
        for s_ in(-1,1): cyl('darkv',.13,.72,c+s_*.72,0,.23,24); [cyl('dark',.012,.7,c+s_*.72+math.cos(k*math.tau/16)*.13,0,.23+math.sin(k*math.tau/16)*.13,6) for k in range(16)]; sconce(c+s_*(w/2+.2),6*F-.1)
        asset('ceramic_vase_03',c-.7,.78,.23,0,.7); asset('brass_pot_02',c-.35,.78,.23,0,.8); asset('mantel_clock_01',c+.5,.78,.23,0,.8); asset('book_encyclopedia_set_01',c+.05,.78,.22,0,.8)
    asset('Rockingchair_01',4.65,Y,-22.05,40,1); asset('side_table_tall_01',5.55,Y,-22.3,0,.85); asset('tea_set_01',5.55,Y+.61,-22.3,0,1,only=['teapot'],center=True); carpet('rugpale',6.55,-20.45,3.4,2.7,90)
    X0,X1,Z0,Z1=4.44,8.2,-21.8,-19.11; takes(X0-.05,X1+.05,Z0,Z1); t=TOP-.002; [slab('ceildark',*q,t-.14,t,.008) for q in((X0,X1,Z0,Z0+.12),(X0,X1,Z1-.12,Z1),(X0,X0+.12,Z0,Z1),(X1-.12,X1,Z0,Z1))]; [slab('ceildark',X0+.12+(X1-X0-.24)*i/8-.038,X0+.12+(X1-X0-.24)*i/8+.038,Z0+.1,Z1-.1,t-.10,t-.02,.004) for i in range(1,8)]; slab('ceillouvre',x0+.02,x1-.02,-18.35,-16.98,t-.05,t,.002); takes(x0,x1,-18.35,-16.98)
    for z in(-22.15,-18.75):
        for i in range(4): x=4.7+i*1.1; cyl('white',.06,.006,x,TOP-.008,z,20); cyl('bulb',.045,.004,x,TOP-.011,z,16); lamp(x,TOP-.04,z,20,'spot',size=.04,cone=100)
    asset('ceiling_fan',(X0+X1)/2,TOP-.06,(Z0+Z1)/2,30,1.0)
def dress():
    x0,x1,zb,zf=3.727,7.017,-16.465,-13.146; m='walnutv'
    with wall(x0,zb,0): box(m,0,2.24,0,H,0,.58,.002); framed(0,2.24,.08,2.44,4,.58,fills=['rattan','bronzeglass','rattan','rattan']); framed(0,2.24,2.45,H-.02,4,.58,fill='walnut'); box('ceillouvre',2.245,2.40,.05,H-.02,0,.58,.002)
    with wall(x1,zf,180): W=x1-x0; box(m,0,W,0,H,0,.58,.002); framed(0,W,.08,2.44,6,.58,fills=['rattan','rattan','bronzeglass','mirror','rattan','rattan']); framed(0,W,2.45,H-.02,6,.58,fill='walnut')
    with wall(x0,zf-.58-.62,90):   # dressing table with its mirror
        box(m,0,.92,2.55,H-.02,0,.5,.002); framed(0,.92,2.55,H-.02,2,.5,fill='walnut'); box(m,0,.92,.3,.9,0,.5,.004); [(ring(m,.03,.89,u,u+.27,.05,.5,.518),box('rattan',.08,.84,u+.05,u+.22,.5,.508,0),box('brass',.36,.56,u+.13,u+.142,.518,.53,.002)) for u in(.32,.61)]; [box(m,a,a+.03,0,.3,b,b+.04,.002) for a in(0,.89) for b in(.02,.44)]; box(m,0,.92,.9,2.55,0,.02,0); box('mirror',.06,.62,1.05,2.35,.02,.03,0); ring('walnut',.04,.64,1.03,2.37,.02,.02,.036); [box(m,a,a+.022,.9,2.55,.02,.28,.001) for a in(.66,.898)]; [box(m,.66,.92,1.15+i*.27,1.17+i*.27,.02,.28,.001) for i in range(5)]; [cyl(c,.02,h,.74+(i%2)*.09,1.17+(i//2)*.27,.14,12) for i,(c,h) in enumerate((('green',.1),('rust',.13),('brass',.09),('porcelain',.12),('ochre',.1),('steel',.1)))]; asset('brass_vase_04',.2,.9,.25,0,.8); lamp(.46,2.5,.35,12,'spot',size=.04,cone=100); box('bulb',.4,.52,2.543,2.549,.3,.4,0)
    for x in(4.9,6.4): lamp(x,TOP-.04,-14.8,26,'spot',size=.04,cone=110); cyl('white',.06,.006,x,TOP-.008,-14.8,20); cyl('bulb',.045,.004,x,TOP-.011,-14.8,16)
def stairs():
    x0,x1,zb=-1.68,3.494,-23.016; W=x1-x0
    with wall(x0,zb,0):   # ivory brick up the tall wall
        a,b=-1.447686-x0,-.693998-x0; c,d=2.509176-x0,3.277358-x0; lo,hi=.33,2.4; [box('brickivory',*q,0,.025,0) for q in((0,a,0,H),(b,c,0,H),(d,W,0,H),(a,b,0,lo),(a,b,hi,H),(c,d,0,lo),(c,d,hi,H))]; fret(b-a,hi-lo,a,lo,-.08); fret(d-c,hi-lo,c,lo,-.08); box('blind',a-.01,b+.01,1.45,hi+.05,.025,.034,0)
        for i,(x,r) in enumerate(((1.75,.24),(2.15,.3),(2.6,.24))): tube('dark',[(x+math.cos(t*math.tau/40)*r,3.0+math.sin(t*math.tau/40)*r,.05) for t in range(41)],.007,6) if 0 else None
        for x,r in((2.55,.17),(2.95,.22),(3.38,.17)): tube('dark',[(x+math.cos(t*math.tau/40)*r,2.86+math.sin(t*math.tau/40)*r,.05) for t in range(41)],.006,6)
        r_=random.Random(3); T=[2.25+i*.09 for i in range(16)]; up=[2.81+.11*math.sin(i*1.7)**2+.07*math.sin(i*.9+1) for i in range(16)]; prism('goldleaf',[(x,2.74+.02*math.sin(i)) for i,x in enumerate(T)]+[(x,y) for x,y in list(zip(T,up))[::-1]],.055,.07); prism('brass',[(x,2.75) for x in T[2:13]]+[(x,y-.05) for x,y in list(zip(T,up))[2:13][::-1]],.07,.08)   # gilded hills
        cx=2.6; [prism('goldleaf',[(cx+.09*math.cos(t),1.2+.09*math.sin(t)),(cx+.3*math.cos(t+.05),1.2+.3*math.sin(t+.05)),(cx+.09*math.cos(t+.1),1.2+.09*math.sin(t+.1))],.03,.036) for t in[i*math.tau/30 for i in range(30)]]
        with at(cx,1.2,.036,0,1,90): lathe('blackglass',[(0,.01),(.1,.01),(.115,0)],0,0,0,32)
    with wall(x1,zb,-90):   # grey boxed wall with the television
        a=1.2; E=-17.84-zb; h=2.2; s0,s1=1.68,2.19; t0,t1=2.19,4.22; u0,u1=4.22,4.73; D=.23
        for p,q,y0,y1 in((a,s0,0,h),(s0,s1,0,.55),(s0,s1,2.0,h),(s1,t1,0,h),(u0,u1,0,.55),(u0,u1,2.0,h),(u1,E,0,h),(3.62,E,h,H)): box('greyflute',p,q,y0,y1,0,D,.002)
        for p,q in((s0,s1),(u0,u1)):
            box('oakframe',p,q,.55,2.0,0,.02,0)
            for i in range(4): y=.55+i*.36; box('oakframe',p,q,y,y+.025,.02,D-.01,.001); box('bulb',p+.02,q-.02,y+.335,y+.34,.05,.06,0) if i<4 else None
            [asset(n,(p+q)/2,y,.12,k,.75) for n,y,k in(('ceramic_vase_02',.575,0),('brass_vase_04',.935,20),('potted_plant_04',1.295,0))]; lamp((p+q)/2,1.9,.16,3,'point',size=.04)
        c=(t0+t1)/2; tv(1.65,c,1.3,D-.02,0); box('walnut',c-.95,c+.95,.32,.45,D,D+.3,.004)
        for i in range(2): P=arch(.12+i*.5,.55+i*.5,.12,1.95); prism('rattan',P,.23,.238); bead('greywall',P,.012,.24)
        box('greywall',.02,1.19,0,2.15,0,.23,.002)
    [lamp(x,TOP-.05,z,46,'spot',size=.05,cone=110) for x,z in((.6,-18.4),(2.4,-18.4),(-1.0,-17.4))]
    box('teak',-.50,3.26,Y+.001,Y+.05,-21.85,-17.86,.004); global_y=Y+.05   # the timber floor, two inches up
    with at(.15,global_y,-20.15,90): softsofa(1.9,'linenw',2); cushion('green',.42,.42,.15,-.55,.68,.0,14,66,4)
    with at(1.6,global_y,-18.42,180): softsofa(2.3,'linenw',3)
    carpet('rugpale',1.55,-19.8,2.2,1.6,0,.06); asset('round_wooden_table_01',1.5,global_y,-19.85,0,(.55,.42,.55)); asset('ceramic_vase_02',1.5,Y+.48,-19.85,0,.7); cyl('white',.13,.6,3.05,global_y,-18.08,24,.19); bush_('ca',3.08,Y+.6,-18.08,1.1)
def feature():   # the patchwork screen facing the courtyard. Its last two bays slide, to reach the washroom behind
    C=['X2.5 T2.25 F3.17 V1.5 B1','B1 V1.5 F1.25 STF2.83 X3.75','X2.67 F5.17 B1 V1.5','T4.08 B1 V1.5 X3.92','B1 V1.5 X4.75 STX1.42 F1.67','F2.67 SXT4.08 F1.08 V1.5 B1','X4.25 V1.5 B1 T3.75','T2.42 T2.25 F3.17 V1.5 B1','B1 V1.5 F1 SXT2.83 X3.75','X2.67 F5 B1 V1.5']; G=dict(F='fluted',X='frosted',T='textured'); V=['mo_blue','mo_black','mo_cream','mo_green','mo_gold','mo_lotus','mo_red','mo_blue','mo_black','mo_cream']
    with wall(3.49,-16.80,-90):
        W=5.70; h=11*F; w=W/10; b=.05; z0,z1=.07,.12
        for i,s in enumerate(C):
            z=0 if i<8 else -.035; Q=s.split(); q=[(c[:3] if c[0]=='S' else c[0],float(c[3:] if c[0]=='S' else c[1:])) for c in Q]; k=(h-b)/sum(n for _,n in q); y=h-b/2; x=i*w; box('darkv',x-b/2,x+b/2,0,h,z0+z,z1+z,.002)
            for t,n in q:
                n*=k; lo=y-n; box('dark',x,x+w,lo-b/2 if lo>.06 else 0,lo+b/2,z0+z+.001,z1+z-.001,.002); a,c,u,v=x+b/2,x+w-b/2,lo+b/2,y-b/2
                if t[0]=='V': box('dark',a,c,u,v,z0+z+.01,z0+z+.02,0); plane(V[i],a+.004,c-.004,u+.004,v-.004,z1+z-.012)
                elif t[0]=='B': [baluster(a+(c-a)*(j+.5)/6,u,v-u,(z0+z1)/2+z,r=.026) for j in range(6)]
                elif t[0]=='S': m=(a+c)/2; box('dark',m-b*.4,m+b*.4,u,v,z0+z+.001,z1+z-.001,.002); box(G[t[1]],a,m-b*.4,u,v,z0+z+.02,z0+z+.028,0); box(G[t[2]],m+b*.4,c,u,v,z0+z+.02,z0+z+.028,0)
                else: box(G[t[0]],a,c,u,v,z0+z+.02,z0+z+.028,0)
                y=lo
        box('darkv',W-b/2,W+b/2,0,h,z0-.035,z1-.035,.002); box('dark',-b/2,W+b/2,h-b,h,z0-.03,z1+.002,.002); [lamp(W*(i+.5)/3,H-.06,.75,24,'spot',size=.04,cone=80,to=(0,-.9,-.42)) for i in range(3)]
def rooms():
    for f,day in((sitout,0),(foyer,.3),(drawing,.3),(living,.12),(dining,.12),(kitchen,.2),(pooja,.15),(bedroom,.32),(dress,.4),(stairs,.6),(feature,.3)):   # the scheme keeps its hidden lights on by day, at this much of the evening
        n=len(LAMPS); f(); [L.update(day=day) for L in LAMPS[n:]]
