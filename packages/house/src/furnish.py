from pieces import *
import shell
import ground as ground_rooms
PLAN=json.load(open(R+'plan.json')); LMP=shell.D['lamps']
def fit(l):   # skirting, doors, switches, curtains, downlights: every room of one floor
    y=LV[l]; k=0
    for w in [w for w in PLAN['walls'] if w['l']==l]:
        X=w['ax']=='x'; a,b=sorted((w['a'],w['b'])); ops=sorted([sorted(o[:2])+[o[2]] for o in w['ops']]); cuts=[o for o in ops if o[2] in 'dof']; seg=[]; p=a
        for o in cuts: seg.append((p,o[0]-(.07 if o[2]=='d' else 0))); p=o[1]+(.07 if o[2]=='d' else 0)
        seg.append((p,b))
        for s in(-1,1):
            if w['k']=='ext' and s!=(1 if w['c']<(-10 if X else 0) else -1): continue
            f=w['c']+s*.115; g=f+s*.014
            for u,v in seg:
                if v-u>.05: box('step',*((u,v,y,y+.1,min(f,g),max(f,g)) if X else (min(f,g),max(f,g),y,y+.1,u,v)),0)
        for o in ops:
            u,v,t=o; m=(u+v)/2
            if t=='d':
                k+=1; into=INTO.get((l,k),(1 if w['c']>-10 else -1) if X else (1 if w['c']>0 else -1)); W=v-u; ang=OPEN.get((l,k),78)
                with (at(u,y,w['c'],0) if X else at(w['c'],y,v,90)): door(W,2.36,ang,side=into)
                s=into
                if X: plate(v+.22,y+1.2,w['c']+s*.115,0 if s>0 else 180); 
                else: plate(w['c']-s*.115,y+1.2,v+.2,90 if -s>0 else -90)
            if t in'wf' and w['k']=='ext' and l and v-u>1.0 and (l,round(m,1)) not in NOCURT:   # sheer cloth on a brass rod
                s=1 if w['c']<(-10 if X else 0) else -1; f=w['c']+s*.20; lo=y+.03 if t=='f' or v-u>1.8 else y+.78; q=(v-u)*.27
                for e,(p0,p1) in enumerate(((u-.12,u-.12+q),(v+.12-q,v+.12))): 
                    if X: curtain('curtain',p0,p1,lo,y+2.52,f,seed=k*7+e+l)
                    else: curtain('curtain',p0,p1,lo,y+2.52,f,seed=k*7+e+l,axis='z')
                P=[(u-.2,y+2.55,f),(v+.2,y+2.55,f)] if X else [(f,y+2.55,u-.2),(f,y+2.55,v+.2)]; tube('brass',P,.012,10); [ball('brass',.024,*p,12) for p in P]
    for L in LMP:
        if L['f']!=l: continue
        x,yy,z=L['p']
        if not l and (x>-3.6 and x<1.3 and z>-7.7 or any(p-.08<x<q+.08 and u-.08<z<v+.08 for p,q,u,v in ground_rooms.CEIL)): continue
        n=[q for q in LV if q>yy]; 
        if z>-1.2: top=yy+.02
        else: top=(n[0] if n else yy)-.18
        lathe('white',[(.062,-.004),(.066,-.001),(.066,.0),(.05,.0),(.048,.0)][::-1],x,top-.003,z,24); cyl('bulb',.046,.004,x,top-.005,z,20); lamp(x,top-.03,z,26 if z<-1.2 else 34,'spot',size=.04,cone=100)
OPEN={(0,1):0,(0,2):0,(0,5):86}; INTO={(0,5):1}   # doors of the ground floor: shut by the shelves and in the kitchen, turned into the dressing room
NOCURT={(0,-19.3)}
def plant(x,y,z,k=0,s=1,pot='planter_pot_clay'):
    n=[('potted_plant_01',None),('potted_plant_02',None),('potted_plant_04',None)][k]; asset(n[0],x,y,z,rnd.random()*360,s)
def bush(kind,x,y,z,s=1):
    a={'pa':('pachira_aquatica_01',['_a']),'pb':('pachira_aquatica_01',['_b']),'pd':('pachira_aquatica_01',['_d']),'pc':('pachira_aquatica_01',['_c']),'ca':('calathea_orbifolia_01',['_a']),'cb':('calathea_orbifolia_01',['_b']),'cd':('calathea_orbifolia_01',['_d']),'an':('anthurium_botany_01',['01_a']),'ao':('anthurium_botany_01',['04_d']),'fa':('fern_02',['_a']),'fb':('fern_02',['_b']),'fc':('fern_02',['_c']),'sh':('shrub_04',None),'s3':('shrub_03',['_a']),'pw':('periwinkle_plant',None)}[kind]
    asset(a[0],x,y,z,rnd.random()*360,s,only=a[1],center=True)
def ground():
    y=LV[0]; X,Z=(-3.578+1.291)/2,(-14.9-11.09)/2
    # courtyard: black stone cap on the raised edge, river stones, tulsi in the middle, plants in the corners
    x0,x1,z0,z1=-3.578,1.291,-14.9,-11.09; k=.17
    for a in((x0-k,x1+k,z0-k,z0+.02),(x0-k,x1+k,z1-.02,z1+k),(x0-k,x0+.02,z0+.02,z1-.02),(x1-.02,x1+k,z0+.02,z1-.02)): box('blackstone',a[0],a[1],y+.15,y+.175,a[2],a[3],.004)
    box('pebble',x0,x1,y,y+.06,z0,z1,0); r=random.Random(3)
    for i in range(520): 
        u,v=r.uniform(x0+.05,x1-.05),r.uniform(z0+.05,z1-.05); s=r.uniform(.022,.06)
        if max(abs(u-X),abs(v-Z))<.42: continue
        with at(u,y+.055+s*.2,v,r.random()*360,1,r.uniform(-12,12)): lathe(r.choice(['whitestone','pebble','pebble','granite']),[(s*math.sin(i*math.pi/5),-s*.55*math.cos(i*math.pi/5)) for i in range(6)],0,0,0,9)
    for h,a,b in((.12,.46,.46),(.8,.33,.33),(.88,.4,.4),(.95,.44,.44)): pass
    box('whitestone',X-.45,X+.45,y+.05,y+.2,Z-.45,Z+.45,.006); box('whitestone',X-.31,X+.31,y+.2,y+.82,Z-.31,Z+.31,.006); box('whitestone',X-.37,X+.37,y+.82,y+.88,Z-.37,Z+.37,.012); 
    for a in((-.4,.4,-.4,-.32),(-.4,.4,.32,.4),(-.4,-.32,-.32,.32),(.32,.4,-.32,.32)): box('whitestone',X+a[0],X+a[1],y+.88,y+1.0,Z+a[2],Z+a[3],.008)
    box('soil',X-.33,X+.33,y+.86,y+.96,Z-.33,Z+.33,0)
    for i,(rx_,rz_) in enumerate(((0,.311),(0,-.311),(.311,0),(-.311,0))):   # a small lamp niche on each side
        with at(X+rx_,y+.5,Z+rz_,[0,180,90,-90][i]): box('gold',-.13,.13,-.17,.17,-.001,.012,.004); box('rust',-.10,.10,-.14,.14,.011,.014,0)
    bush('sh',X,y+.95,Z,2.6); bush('sh',X+.05,y+.95,Z-.05,2.1)
    for a,b,kn,s in((x0+.75,z0+.75,'pd',1.35),(x1-.7,z0+.7,'pa',1.6),(x0+.6,z1-.6,'an',1.3),(x1-.65,z1-.6,'fb',1.5),(x0+1.3,z0+.5,'fa',1.5),(x0+.45,z0+1.4,'ca',1.35),(x1-1.3,z0+.5,'ao',1.4),(x1-.5,z0+1.35,'cb',1.4),(x0+1.15,z1-.45,'cb',1.1),(x1-1.2,z1-.4,'ca',1.1),(x1-.45,z1-1.3,'fc',1.1),(x0+.4,z1-1.2,'fb',1.1)): bush(kn,a,y+.05,b,s)
    for i,(a,b,h) in enumerate(((-.9,-.5,6.2),(.7,.4,7.1),(-.2,.75,5.4),(.35,-.7,8.4),(-1.3,.35,7.9),(1.35,-.25,5.9),(.05,.05,9.3))): globe(X+a,h,Z+b,12.0,.13,14)
    # oonjal, the swing: a hide seat on knotted ropes
    with at(-2.35,y,-9.35,0):
        box('dark',-.95,.95,.40,.44,-.3,.3,.008,2); pad('rusthide',-.93,.93,.44,.50,-.29,.29,.025,.006,9,.003)
        for a in(-1,1):
            for b in(-1,1):
                tube('dark',[(a*.86,.44,b*.25),(a*.86,2.6,b*.05),(a*.86,3.47,0)],.011,8); [ball('dark',.024,a*.86,h,b*(.25-.2*(h-.44)/2.16),10,.9) for h in(.62,1.1,1.6,2.1)]; lathe('dark',[(0,0),(.03,0),(.034,.01),(.012,.03),(.02,.05),(0,.06)],a*.86,.495,b*.25,14)
            lathe('dark',[(0,0),(.05,.02),(.05,.03),(0,.03)],a*.86,3.45,0,16)
        cushion('taupe',.46,.46,.16,-.6,.60,0,8,0,0); cushion('taupe',.46,.46,.16,.6,.60,.02,-12,0,0)
    rug('rugcarmine',-2.3,y,-9.35,2.7,1.75,0); ground_rooms.rooms()
    # bath and powder
    basin(8.9,y,-15.0,-90,.95); wc(7.95,y,-16.35,0); basin(5.0,y,-12.6,0,.85); wc(7.4,y,-12.85,0); box('steel',LX0,LX1,y,y+2.2,LZ1-.02,LZ1,.002)
    fit(0)
    # stair rail: teak on black steel
    for l in range(2): rail(l)
LX0,LX1,LZ1=gx(829)+.12,gx(950)-.12,gz(571)+.0
def rail(l):
    x0,x1,z0,z1=gx(966),gx(1323),gz(266),gz(513); w=1.143; H=LV[l+1]-LV[l]; r=H/26; y=LV[l]; a=(z1-z0-w)/8; b=(x1-x0-2*w)/9
    P=[(x0+w+.03,y+r,z1)]+[(x0+w+.03,y+r*(i+1),z1-a*(i+.5)) for i in range(8)]+[(x0+w+.03,y+9*r,z0+w+.03)]+[(x0+w+b*(i+.5),y+r*(10+i),z0+w+.03) for i in range(9)]+[(x1-w-.03,y+19*r,z0+w+.03)]+[(x1-w-.03,y+r*(20+i),z0+w+a*(i+.5)) for i in range(7)]
    with zone(f'f{l}'):
        box('step',x1-w,x1,LV[l+1]-.2,LV[l+1]-.0006,z1-.34,z1+.1,0)
        for p in P: tube('iron',[(p[0],p[1]-.02,p[2]),(p[0],p[1]+.9,p[2])],.008,8)
        T=[(p[0],p[1]+.92,p[2]) for p in P]; tube('teak',T,.026,14)
        if not l:   # square timber posts, and black bars that step along between them
            for i in(0,4,8,11,14,17,len(P)-1): p=P[i]; box('oakframe',p[0]-.045,p[0]+.045,p[1]-.16,p[1]+1.04,p[2]-.045,p[2]+.045,.006); box('oakframe',p[0]-.055,p[0]+.055,p[1]+1.04,p[1]+1.07,p[2]-.055,p[2]+.055,.006)
            for a,b in zip(P,P[1:]): [tube('iron',[(a[0],a[1]+h,a[2]),(b[0],b[1]+h,b[2])],.007,6) for h in(.14,.34,.66)]
def kolam(x,y,z,s=.2):
    arc=lambda r0,r1,a0,a1,b,n=22:[(x+math.cos(a0+(a1-a0)*t+b*math.sin(t*math.pi))*(r0+(r1-r0)*t),y,z+math.sin(a0+(a1-a0)*t+b*math.sin(t*math.pi))*(r0+(r1-r0)*t)) for t in[i/n for i in range(n+1)]]
    ring=lambda r,m,w:ribbon(m,[(x+math.cos(i*math.tau/72)*r,y,z+math.sin(i*math.tau/72)*r) for i in range(73)],w)
    ring(s*.55,'rust',.012); ring(s*.75,'kolam',.012)
    for k in range(8):   # an eight-petal lotus, with a smaller one between
        a=k*math.tau/8
        for g in(-1,1): ribbon('kolam',arc(s*.95,s*3.2,a,a,g*.36),.014); ribbon('kolam',arc(s*.95,s*2.3,a,a,g*.2),.009); ribbon('rust',arc(s*2.05,s*2.9,a+math.pi/8,a+math.pi/8,g*.13),.012)
        cyl('kolam',.017,.0008,x+math.cos(a)*s*1.5,y,z+math.sin(a)*s*1.5,12,e=0); cyl('kolam',.017,.0008,x+math.cos(a+math.pi/8)*s*3.3,y,z+math.sin(a+math.pi/8)*s*3.3,12,e=0)
def ribbon(m,P,w):
    bm=bmesh.new(); V=[]
    for i,p in enumerate(P): a=Vector(P[max(i-1,0)]); b=Vector(P[min(i+1,len(P)-1)]); t=(b-a).normalized(); s=t.cross(Vector((0,1,0)))*w/2; V.append((bm.verts.new(Vector(p)+s),bm.verts.new(Vector(p)-s)))
    for a,b in zip(V,V[1:]): bm.faces.new((a[0],b[0],b[1],a[1]))
    bm.normal_update(); [f.normal_flip() for f in bm.faces if f.normal.y<0]; emit(m,bm)
def upper(l):
    y=LV[l]; fit(l); top=LV[l+1]-.18; v=l-1; A=[('rust','ochre'),('green','rust')][v]
    # three bedrooms
    def room(cx,cz,ry,wx,seed,spread='linenw'):
        with at(cx,y,cz,ry): bed(1.8,2.05,['walnut','dark'][(v+seed)%2],spread,A[(seed)%2] if A[0]!='green' or seed else 'green',['ochre','rust','green'][(seed+v)%3]); [asset('side_table_01',s*1.27,0,-.78,0,.9) for s in(-1,1)]; [tablelamp(s*1.27,.497,-.82,.46,9) for s in(-1,1)]; rug('rugsoft' if seed%2 else 'rugblue',0,0,.75,3.0,1.9)
        asset('ceiling_fan',cx,top,cz,seed*20,.92)
    room(sx(489),-21.72,0,0,0); room(7.72,-19.7,-90,0,1); room(7.72,sz(1100),-90,0,2)
    frame('dark',.95,.7,sx(489),y+1.98,-22.98,0,['art1','art3'][v]); frame('dark',.95,.7,8.86,y+1.98,-19.7,-90,['art2','art1'][v]); frame('dark',.95,.7,8.86,y+1.98,sz(1100),-90,['art3','art2'][v])
    tall(sx(493),sx(636),sz(549),sz(583),y,2.5,'z',-1,'walnutv',5); tall(sx(1216),8.88,sz(308),sz(338),y,2.5,'z',1,'walnutv',5); tall(sx(1180),8.88,sz(972),sz(998),y,2.4,'z',1,'lacquer',6); tall(sx(1065),sx(1093),sz(674),sz(855),y,2.4,'x',1,'walnutv',6)
    asset('mid_century_lounge_chair',-8.2,y,sz(555)-.6,130,.9); asset('modern_arm_chair_01',4.3,y,-22.2,40,.9)
    for z in(sz(480),sz(1115)):
        with at(sx(1057)+.115,y,z,90): base(-.9,.9,0,.42,0,.5,'z',1,'walnut','walnut',.9); tv(1.2,0,1.3,0,0); asset('ceramic_vase_01',-.7,.535,.2,0,.8)
    for a,b in((sx(660),sz(330)),(sx(1080),sz(1240)-.3)): plant(a-.6 if b<-18 else a+.45,y,b,0,1)
    # baths
    basin(8.86,y,sz(765),-90,.95); wc(7.9,y,sz(690),0); basin(sx(1105),y,sz(870)+.06,0,.8); wc(sx(1294),y,sz(880),0); basin(sx(755)-.12,y,sz(430),-90,.7); wc(sx(700),y,sz(322),0)
    # study by the morning windows
    with at(-8.52,y,sz(870),90): box('walnut',-2.3,2.3,.72,.755,-.3,.36,.004); [box('dark',a-.03,a+.03,0,.72,-.28,.32,.004) for a in(-2.2,0,2.2)]; asset('classic_laptop',-1.15,.755,.02,6,.62,only=['classic_laptop','screen']) if 0 else None; laptop(-1.15,.755,.05,6); laptop(1.2,.755,.05,-8); asset('desk_lamp_arm_01',-.35,.84,-.12,60,.62); asset('book_encyclopedia_set_01',.25,.755,-.12,0,.95); asset('potted_plant_04',2.0,.755,-.05,0,.9)
    for z,t in((sz(806),0),(sz(934),16)): asset('modern_arm_chair_01',-7.55,y,z,-90+t,.85)
    with at(sx(568)-.115,y,sz(790),-90): shelf(2.0,2.1,.3,seed=l*9+1)
    rug('rugblue' if v else 'rugred',-6.7,y,sz(880),2.6,1.9,90); asset('Rockingchair_01',-5.95,y,sz(1010),-130,1); globe(-6.9,y+2.2,sz(870),top,.12,14)
    # the garden sitting room behind the arch
    cx=(sx(648)+sx(933))/2; rug('rugred' if v else 'rugblue',cx,y,sz(1356),3.0,2.2,0)
    with at(cx-1.55,y,sz(1356),90): sofa(2.2,.9,['linen','boucle'][v],A,2)
    with at(cx+1.55,y,sz(1356),-90): sofa(2.2,.9,['linen','boucle'][v],A[::-1],2)
    asset('round_wooden_table_01',cx,y,sz(1356),0,(.62,.45,.62)); asset('ceramic_vase_02',cx+.05,y+.455,sz(1356),0,.8); bush('s3',cx+.05,y+.64,sz(1356),1.0)
    zz=sz(1500)
    for i in range(3):
        x=cx-1.55+i*1.55; asset('planter_box_02',x,y,zz-.0,0,(.98,1,.9)); box('soil',x-.52,x+.52,y+.3,y+.38,zz-.16,zz+.16,0)
        if i!=1: bush(['pb','pd','pa'][(i+v)%3],x,y+.37,zz,1.0)
        bush('ca',x-.25,y+.36,zz,.95); bush('fa' if i%2 else 'an',x+.28,y+.36,zz+.03,.95); bush('pw',x+.05,y+.36,zz+.08,.8)
    plant(sx(668),y,sz(1205),0,1.15); plant(sx(913),y,sz(1205),1,1.4); globe(cx-.5,y+2.25,sz(1340),top,.13,13); globe(cx+.4,y+2.5,sz(1380),top,.11,11)
    # front office
    with at(sx(552),y,sz(1339),90):
        box('walnut',-1.15,1.15,.72,.76,-.42,.42,.006,2); [box('dark',s*1.0-.05,s*1.0+.05,0,.72,-.36,.36,.004) for s in(-1,1)]; box('dark',-.95,.95,.25,.68,.3,.32,.002); laptop(-.05,.76,-.1,180); asset('desk_lamp_arm_01',.8,.845,.1,150,.62); asset('carved_wooden_elephant',-.75,.76,.1,160,1.5)
    asset('mid_century_lounge_chair',sx(552)-1.0,y,sz(1339),88,.86); asset('modern_arm_chair_01',sx(552)+1.05,y,sz(1310),-84,.85); asset('modern_arm_chair_01',sx(552)+1.05,y,sz(1372),-97,.85); rug('rugsoft',sx(552),y,sz(1339),3.0,2.6,0)
    with at(sx(552),y,sz(1164)+.115,0): shelf(2.6,2.1,.3,seed=l*5+2)
    plant(-8.35,y,sz(1500),0,1.15); globe(sx(552),y+2.1,sz(1339),top,.13,16)
    # front right: a table for eight and a screen
    with at(sx(1160),y,sz(1400)):
        box('walnut',-1.7,1.7,.72,.765,-.55,.55,.01,2); [box('dark',s*1.2-.06,s*1.2+.06,0,.72,-.35,.35,.006) for s in(-1,1)]
        for i in range(4):
            for s in(-1,1): asset('dining_chair_02',-1.23+i*.82+rnd.uniform(-.02,.02),0,s*.82,(180 if s>0 else 0)+rnd.uniform(-5,5),.95)
        asset('wooden_bowl_01',.1,.765,0,0,1); [asset(f,.1+a,.8,b,i*50,1) for i,(f,a,b) in enumerate((('food_apple_01',.05,.02),('food_lime_01',-.05,.04),('food_apple_01',-.02,-.06)))]
        for a in(-1.0,0,1.0): globe(a,1.75,0,top-y,.11,13)
    tv(1.6,8.88,y+1.5,sz(1400),-90); 
    with at(8.88,y,sz(1400),-90): base(-1.0,1.0,0,.42,0,.6,'z',1,'walnut','walnut',1.0)
    plant(sx(985),y,sz(1500),1,1.35); frame('dark',1.1,.82,sx(1200),y+1.65,sz(1264)+.115,0,['art2','art1'][v]); frame('dark',.8,.62,sx(790),y+1.6,sz(700),90,'art2') if 0 else None
    # around the courtyard
    asset('Rockingchair_01',sx(600)+.5,y,sz(1110),60,1); asset('side_table_tall_01',sx(590)+.3,y,sz(1060),0,.8); plant(sx(1030),y,sz(1120),1,1.3); plant(sx(1040),y,sz(300)+7.0,0,1.05); frame('dark',.95,.72,sx(568)+.115,y+1.65,sz(840),90,'art1'); frame('dark',.8,1.0,sx(1057)-.115,y+1.65,sz(780),-90,'art3')
def laptop(x,y,z,ry):
    with at(x,y,z,ry):
        box('grey',-.16,.16,0,.012,-.11,.11,.004); box('black',-.14,.14,.012,.0128,-.09,.02,0)
        with at(0,.01,-.11,0,1,-18): box('grey',-.16,.16,0,.215,-.006,0,.003); box('blackglass',-.152,.152,.008,.207,0,.001,0)
def shelf(w,h,d,seed=0,n=5):
    c=3; [box('walnutv',-w/2+w*i/c-.012,-w/2+w*i/c+.012,0,h,0,d,.002) for i in range(c+1)]; [box('walnut',-w/2,w/2,i*h/n,i*h/n+.022,0,d,.002) for i in range(n+1)]; box('walnutv',-w/2,w/2,0,h,0,.008,0); r=random.Random(seed)
    for i in range(n):
        for j in range(c):
            a,b=-w/2+w*j/c+.02,-w/2+w*(j+1)/c-.02; yy=i*h/n+.022; q=r.random()
            if q<.62: shelf_books(a,a+(b-a)*r.uniform(.5,.98),yy,d*.78,.18,r.randrange(999))
            elif q<.9: asset(r.choice(['ceramic_vase_02','brass_vase_04','ceramic_vase_04','brass_goblets' if 0 else 'brass_vase_03','carved_wooden_elephant']),(a+b)/2,yy,d*.5,r.uniform(-30,30),r.uniform(.8,.95))
TREES=((-17.5,6.5,.52,20,'jacaranda_tree'),(18.5,-7,.55,120,'jacaranda_tree'),(-15.5,-15,2.2,200,'island_tree_02'),(16,-18,2.2,300,'island_tree_02'),(7,-31,2.4,60,'island_tree_02'),(-7,-32,2.2,10,'island_tree_02'),(1,24,2.,70,'island_tree_02'),(-14,27,2.4,170,'island_tree_02'),(14,28,2.2,250,'island_tree_02'),(26,8,2.3,20,'island_tree_02'),(-27,6,2.3,90,'island_tree_02'))
def outside():
    rnd.seed(5)
    # beds against the house and along the wall, the way the picture shows them
    for i in range(16): x=-8.8+i*.32; bush(['fa','an','ca','fb','pw','fc'][i%6],x,0.02,.55+rnd.uniform(-.12,.2),rnd.uniform(1.0,1.7))
    for x,k,s in((-8.6,'pd',1.2),(-4.2,'pb',1.7),(-6.4,'pa',1.2)): bush(k,x,.0,.75,s)
    for i in range(9): bush(['fa','ca','an'][i%3],-11.3+i*.33,.0,1.6+i*.02+rnd.uniform(-.2,.2),rnd.uniform(1,1.8))
    for z in(-1.5,-3.6,-5.6): bush(['pd','pa','pc'][int(-z)%3],-10.9,0,z,1.5); [bush(['fa','an','ca','fb'][j%4],-11.0+rnd.uniform(-.3,.3),0,z-.4-j*.42,rnd.uniform(1,1.7)) for j in range(4)]
    asset('Rockingchair_01',gx(330),.06,gz(850),25,1); asset('Rockingchair_01',gx(400),.06,gz(850),-20,1); asset('side_table_01',gx(366),.06,gz(900),10,.8); plant(gx(420),.05,gz(1080),0,1.2); plant(gx(205),.42,gz(800),1,1); cushions('rust',gx(200),.62,gz(900),90,62); cushions('ochre',gx(200),.62,gz(975),84,62)
    plant(-2.9,.457,-.75,1,1.3); plant(1.0,.457,-.75,1,1.3)
    for x,z in((-3.75,1.75),(1.75,1.6)): bush('pd',x,0,z,1.0); bush('fa',x+.3,0,z+.2,1.3)
    r=random.Random(8)
    for i in range(11): a=r.uniform(0,1); lamp(-8.6+i*1.7,.35,1.05,1.6,'point',size=.06) if i in(0,2,4) else None
    for x in(-8.4,-6.2,-4.1,2.4,9.2):
        cyl('iron',.012,.32,x,0,1.0 if x<0 else .2,10); lathe('iron',[(0,.03),(.06,.02),(.062,.012),(0,.012)],x,.32,1.0 if x<0 else .2,20); lathe('bulb',[(0,0),(.02,0),(.02,.02),(0,.02)],x,.31,1.0 if x<0 else .2,12); lamp(x,.3,1.0 if x<0 else .2,3,'point',size=.05)
    for x,z,s,ry,k in TREES: asset(k,x,-.5,z,ry,s)
def everything(parts=('shell','f0','f1','f2','out')):
    if 'shell' in parts: shell.shell()
    if 'f0' in parts:
        with zone('f0'): ground()
    for l in(1,2):
        if f'f{l}' in parts:
            with zone(f'f{l}'): upper(l)
    if 'out' in parts:
        with zone('out'): outside()
    flush()
