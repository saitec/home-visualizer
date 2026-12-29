# Turns scans into this house's own materials: same grain, the house's colours. One picture set for the film and the website.
import numpy as np,os,json
from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(os.path.abspath(__file__))+'/../'; T=R+'assets/tex/'; O=R+'tex/'
rng=np.random.default_rng(4)
lin=lambda a:(np.asarray(a,np.float32)/255)**2.2
def rd(p,s=1024,g=False): return Image.open(p).convert('L' if g else 'RGB').resize((s,s),Image.LANCZOS)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def sv(n,k,a,q=90): Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{O}{n}_{k}.jpg',quality=q)
SPEC={}
def mat(n,src,size,col=None,keep=1.,rough=(.6,.1),nor=1.,res=1024,metal=0,rot=False,sat=1.,**kw):
    """src scan, true size in metres, col = the average colour we want, keep = how much of the scan's variation stays, rough=(mean,variation)"""
    src=f'{T}{src}' if os.path.exists(f'{T}{src}_d.jpg') else f'{R}assets/acg/{src}/{src}_2K-JPG'; a=src.startswith(T)
    f={'d':'_d.jpg','n':'_n.jpg','r':'_r.jpg'} if a else {'d':'_Color.jpg','n':'_NormalGL.jpg','r':'_Roughness.jpg'}
    d=lin(rd(src+f['d'],res)); m=d.mean((0,1)); 
    if col is not None:
        c=lin(hx(col)); rat=d/m; g=rat.mean(2,keepdims=True); rat=g+(rat-g)*sat; d=c*(1+(rat-1)*keep)
    r=np.asarray(rd(src+f['r'],res,True),np.float32)/255 if os.path.exists(src+f['r']) else np.full((res,res),.5); r=rough[0]+(r-r.mean())/(r.std()+1e-3)*rough[1]*.5
    nn=rd(src+f['n'],res)
    if rot: d=np.rot90(d); r=np.rot90(r); q=np.rot90(np.asarray(nn)).copy(); q=np.stack([255-q[:,:,1],q[:,:,0],q[:,:,2]],2) ; nn=Image.fromarray(q)
    out(n,d,r,np.asarray(nn),size,nor,metal,**kw)
def out(n,d,r,nn,size,nor=1.,metal=0,**kw):
    sv(n,'d',np.clip(d,0.0,1)**(1/2.2)*255); sv(n,'r',np.repeat((np.clip(r,.04,1)*255)[:,:,None],3,2))
    if nn is not None and nor>0: q=np.asarray(nn,np.float32)-127.5; q[:,:,:2]*=nor; sv(n,'n',q+127.5,92)
    SPEC[n]=dict(size=size,tex=True,nor=nn is not None and nor>0,metal=metal,**kw)
flat=lambda n,col,rough,metal=0,**kw:SPEC.__setitem__(n,dict(tex=False,col=list(map(float,lin(hx(col)))),rough=rough,metal=metal,**kw))
# plaster and paint
mat('wall','white_stucco',2,'#e9e3d8',.8,(.62,.08),.35)
mat('ceil','white_stucco',2.6,'#ece8df',.7,(.8,.05),.2)
mat('ext','painted_plaster_wall',2,'#ead9bd',.45,(.72,.1),.8)
mat('trim','painted_plaster_wall',1.6,'#eee0c8',.3,(.66,.1),.5)
mat('tan','painted_plaster_wall',2,'#a98a62',.5,(.75,.1),.8)
mat('gold','clay_plaster',1.4,'#c8a673',.4,(.6,.1),.7)
mat('accent','clay_plaster',2,'#b4532b',.55,(.62,.12),.9)
mat('bound','painted_plaster_wall',2.4,'#d9ccb4',.8,(.8,.08),1)
# stone
mat('ashlar','marble_01',1.5,'#d5bf99',1,(.5,.15),1)
mat('stone','ganges_river_pebbles',2.2,None,1,(.7,.15),1.2,sat=.8)
mat('blackstone','Marble016',1.6,'#1d1c1c',.8,(.14,.05),.3)
mat('whitestone','Marble012',2.2,'#dcd9d2',.8,(.12,.05),.2)
mat('granite','Granite002A',1.2,'#b9b4ab',1,(.38,.1),.3)
mat('redgranite','Granite006A',1.2,'#7d4632',1,(.3,.1),.3)
mat('conc','painted_plaster_wall',2,'#a9a297',.9,(.8,.1),1)
def slabs(n,src,col,res,N,size,joint,rough,keep=1.):   # a floor of N x N slabs, each a different piece of the same stone, laid with a thin joint
    p=f'{R}assets/acg/{src}/{src}_2K-JPG'; d=lin(rd(p+'_Color.jpg',2048)); r=np.asarray(rd(p+'_Roughness.jpg',2048,True),np.float32)/255; m=d.mean((0,1)); c=lin(hx(col)); d=c*(1+(d/m-1)*keep); D=np.zeros((res,res,3),np.float32); Q=np.zeros((res,res),np.float32); s=res//N
    for i in range(N):
        for j in range(N):
            k=int(rng.integers(4)); o=rng.integers(0,2048-s-1,2); e=np.rot90(d[o[0]:o[0]+s,o[1]:o[1]+s],k)*(1+rng.normal(0,.022)); D[i*s:(i+1)*s,j*s:(j+1)*s]=e; Q[i*s:(i+1)*s,j*s:(j+1)*s]=np.rot90(r[o[0]:o[0]+s,o[1]:o[1]+s],k)+rng.normal(0,.01)
    Q=rough[0]+(Q-Q.mean())/(Q.std()+1e-3)*rough[1]*.5; w=max(1,round(joint/size*res)); 
    for i in range(N):
        for ax in(0,1): sl=[slice(None)]*2; sl[ax]=slice(i*s,i*s+w); D[tuple(sl)]*=.62; Q[tuple(sl)]=.7
    out(n,D,Q,None,size)
slabs('floor','Marble014','#d8cbb4',2048,3,3.6,.003,(.13,.06))
slabs('step','Marble014','#d3c4aa',1024,1,1.2,.0,(.2,.08))
slabs('bathfloor','Marble020','#b9a690',1024,2,1.2,.003,(.3,.08))
# wood
mat('door','rosewood_veneer1',1.1,'#5e2f1c',.8,(.34,.12),.5)
mat('dark','walnut_veneer_02',1,'#3b2418',1.1,(.4,.12),.6)
mat('darkv','walnut_veneer_02',1,'#3b2418',1.1,(.4,.12),.6,rot=True)
mat('walnut','walnut_veneer_02',1,'#7a5136',1.2,(.42,.14),.6)
mat('walnutv','walnut_veneer_02',1,'#7a5136',1.2,(.42,.14),.6,rot=True)
mat('teak','teak_veneer',1,'#a06a3c',.9,(.4,.12),.6)
mat('teakv','teak_veneer',1,'#8d5a32',.9,(.42,.12),.6,rot=True)
mat('soffit','teak_veneer',1,'#7c4a28',.9,(.45,.12),.6)
mat('lacquer','grey_lati_veneer',1,'#d8cfbf',.25,(.35,.05),.1)
mat('olive','grey_lati_veneer',1,'#5d6149',.25,(.45,.06),.1)
# cloth
mat('linen','rough_linen',.5,'#cfc3ad',1.2,(.92,.05),1.2,sat=0,sheen=.4)
mat('linenw','rough_linen',.5,'#e2dccf',1,(.92,.05),1.2,sat=0,sheen=.4)
mat('rust','rough_linen',.5,'#a4502c',1.2,(.9,.05),1.2,sat=0,sheen=.5)
mat('ochre','velour_velvet',.5,'#b9822f',1,(.8,.08),1,sat=.3,sheen=.8)
mat('green','velour_velvet',.5,'#4b5b41',1,(.8,.08),1,sat=.3,sheen=.8)
mat('boucle','curly_teddy_natural',.35,'#d9cfbe',.9,(.95,.03),1.2,sheen=.5)
mat('curtain','rough_linen',.5,'#e6dcc8',1,(.95,.03),1,sat=0,cloth=.45)
mat('jute','hessian_230',.35,'#b39467',1.1,(.95,.03),1.5)
mat('leather','brown_leather',.5,'#6b3d20',1,(.45,.12),1)
# out of doors
mat('grass','leafy_grass',2,'#6f7f35',1,(.95,.03),1,sat=.9)
mat('earth','red_laterite_soil_stones',3,'#8a5a3c',1,(.95,.03),1)
mat('road','asphalt_02',3,'#6b6966',.8,(.8,.1),1)
mat('paving','stone_tile_wall',2,'#b8ab98',1,(.55,.12),1)
mat('tile','clay_plaster',1,'#a8492a',1.4,(.7,.12),1)
mat('pebble','clean_pebbles',2,'#cfc8bc',1,(.6,.1),1)
flat('iron','#1c1b1b',.45,.6); flat('grey','#3e3c3b',.45,.6); flat('white','#e4e1d8',.32); flat('brass','#c59244',.24,1); flat('steel','#b9bab8',.26,1); flat('chrome','#d5d6d6',.08,1); flat('black','#111112',.3); flat('blackglass','#050506',.05); flat('porcelain','#e6e5e0',.08)
flat('jaali','#5a2110',.4,.5); flat('mirror','#e8eae8',.02,1); flat('cream','#e8dfcd',.4); flat('wax','#ece2c8',.4); flat('marigold','#d9760f',.8); flat('jasmine','#ecebd8',.8); flat('leaf','#3f5a27',.55); flat('kolam','#e9e6dd',.8); flat('soil','#2f2219',.95)
# a handwoven rug: rows of diamonds, faded unevenly
def rug(n,W,H,bg,cs,res=1024):
    w,h=res,int(res*H/W); im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); b=w//16
    for i,c in enumerate([cs[0],bg,cs[1]]): d.rectangle([b*(.35+i*.3),b*(.35+i*.3),w-b*(.35+i*.3),h-b*(.35+i*.3)],outline=c,width=int(b*.22))
    x0,y0,x1,y1=b*1.9,b*1.9,w-b*1.9,h-b*1.9; nx=5; s=(x1-x0)/nx; ny=max(2,round((y1-y0)/s)); t=(y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            cx,cy=x0+(i+.5)*s,y0+(j+.5)*t
            for k,(q,c) in enumerate([(.48,cs[(i+j)%2]),(.36,bg),(.26,cs[2]),(.12,bg)]): d.polygon([(cx-s*q,cy),(cx,cy-t*q),(cx+s*q,cy),(cx,cy+t*q)],fill=c)
    a=lin(im.filter(ImageFilter.GaussianBlur(1))); y,x=np.mgrid[0:h,0:w]; wv=.86+.14*np.sin(y*np.pi/2.2)*np.sign(np.sin(x*np.pi/3)); no=np.asarray(Image.fromarray((rng.random((h//40+2,w//40+2))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
    a=a*(wv*(.82+.3*no)*(1+rng.normal(0,.05,(h,1)))*(1+rng.normal(0,.05,(h,w))))[:,:,None]; hh=wv+rng.normal(0,.12,(h,w)); gy,gx=np.gradient(hh); nn=np.stack([127-gx*70,127+gy*70,np.full((h,w),235)],2); out(n,a,np.full((h,w),.95),nn,1,1.,fit=True)
rug('rugred',3.4,2.4,'#d9c8a6',['#8f3a22','#33404a','#b9822f']); rug('rugblue',2.8,2.2,'#d8cdb8',['#41505a','#8d5a3c','#9b9478']); rug('rugsoft',3,1.8,'#d3c6ae',['#b59a72','#a98f6b','#8f7550'])
# pictures for the walls, made here: hills at four times of day, and a banana leaf
def hills(n,sky,cols,sun,W=1024,H=720):
    y,x=np.mgrid[0:H,0:W]/float(W); a=lin(hx(sky[0]))*(1-y[...,None]*1.4)+lin(hx(sky[1]))*y[...,None]*1.4; r=np.hypot(x-sun[0],y-sun[1]); a=np.where((r<sun[2])[...,None],lin(hx(sun[3])),a)
    for i,c in enumerate(cols):
        l=.30+i*.085+sum(np.sin(x*f*(1+i*.3)+i*2.1+f)*.045/(k+1)**1.2 for k,f in enumerate([4,9,17,31])); a=np.where((y>l)[...,None],lin(hx(c))*(1-.25*np.clip((y-l)*4,0,1))[...,None],a)
    p=np.asarray(Image.fromarray((rng.random((H//3,W//3))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),np.float32)/255; a=a*(.9+.2*p[...,None]); out(n,a,np.full((H,W),.85),None,1,fit=True)
hills('art1',['#e8c69a','#f0dcc0'],['#c9a27c','#a87552','#7d4b36','#4c2f27'],(.68,.2,.07,'#d9703a')); hills('art2',['#c5d0cb','#ece5d2'],['#9fb0a0','#728a72','#4d6650','#2c3f33'],(.3,.18,.055,'#f0dfa8')); hills('art3',['#3b4560','#b98a7c'],['#7b6070','#554758','#352f42','#1f1c2a'],(.74,.16,.045,'#f2e6cf'))
json.dump(SPEC,open(O+'spec.json','w')); print(len(SPEC),'materials',sum(os.path.getsize(O+f) for f in os.listdir(O))//1000000,'MB')
