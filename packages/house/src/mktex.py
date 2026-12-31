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
# ---- the ground floor's own surfaces, drawn here from the interior scheme ----
NS=lambda h,w,k:np.asarray(Image.fromarray((rng.random((max(2,h//k),max(2,w//k)))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
def bump(H,k=60): gy,gx=np.gradient(H); return np.stack([127-gx*k,127+gy*k,np.full(H.shape,235.)],2).clip(0,255)
def draw(n,col,H,size,rough=(.6,.08),k=60,**kw):   # col: linear colour per dot, H: height per dot
    h,w=H.shape; g=NS(h,w,24); out(n,np.clip(col*(.93+.14*g[...,None]),0,1),rough[0]+(g-.5)*rough[1]*2,bump(H,k),size,1.,kw.pop('metal',0),**kw)
def stripes(n,col,size,count,rough=(.35,.05),depth=1.,sharp=1.,shade=.25,res=512,ax=1):   # flutes, all along one side
    t=np.arange(res)/res*count; p=np.abs(np.sin(np.pi*t))**sharp; H=np.tile(p,(res,1)); H=H if ax else H.T; draw(n,lin(hx(col))*(1-shade+shade*H[...,None]),H*depth*4,size,rough)
def bricks(n,cols,joint,size,rows,per,res=1024,gap=.05,rag=0.,rough=(.75,.1)):
    y,x=np.mgrid[0:res,0:res]/res; r=(y*rows).astype(int); u=x*per+(r%2)*.5; c=np.floor(u).astype(int)%per; fy=y*rows%1; fx=u%1; wob=(NS(res,res,16)-.5)*rag; g=gap; e=np.minimum(np.minimum(fy,1-fy),np.minimum(fx,1-fx)*rows/per)+wob*.2; m=np.clip((e-g/2)/(g*.35),0,1); pick=rng.integers(0,len(cols),(rows,per)); tint=1+rng.normal(0,.09,(rows,per)); C=np.array([lin(hx(q)) for q in cols]); d=C[pick[r,c]]*tint[r,c][...,None]*(.85+.3*NS(res,res,6))[...,None]; d=d*m[...,None]+lin(hx(joint))*(1-m[...,None]); draw(n,d,m*3+NS(res,res,5)*1.4,size,rough)
bricks('brickred',['#a34a2e','#8f3b25','#b35a39','#7d3322','#a8512f'],'#8d6a55',1.2,16,5)
bricks('brickivory',['#eee6d8','#e6dac7','#f3ecdf','#e2d0b8','#ecd9bf'],'#c79b74',1.3,26,6,gap=.10,rag=1.)
def sheet(res=1024): return np.mgrid[0:res,0:res]/res
def patchwork(n,size=1.2,k=4,res=1024):   # hand-pressed terracotta tiles, each quarter turned
    y,x=sheet(res); i,j=(y*k).astype(int),(x*k).astype(int); v,u=y*k%1-.5,x*k%1-.5; t=(i+j)%2; u,v=np.where(t,v,u),np.where(t,u,v); r=np.maximum(abs(u),abs(v)); a=np.arctan2(v,u); q=np.hypot(u,v); H=np.where((i*3+j)%4==0,(np.cos(q*42)>.1)*(r<.42)*1.+(np.cos(a*8)*.13+.24>q),(np.abs((u*6)%1-.5)>.2)*1.); H=np.where(r>.475,0,H+.6); c=np.where(H[...,None]>1,lin(hx('#c99a7d')),lin(hx('#b37a5f'))); c=np.where(r[...,None]>.475,lin(hx('#d9c4ae')),c); draw(n,c*(.9+.2*NS(res,res,7)[...,None]),H*2,size,(.8,.06))
patchwork('claytile')
def herring(n,a,b,size,k=6,res=1024): y,x=sheet(res); c=(x*k).astype(int); f=x*k%1; s=np.where(c%2,f,1-f); t=(y*k*4+s*2.2)%1; H=np.minimum(t,1-t)*2; H=np.where((f<.02)|(f>.98),0,H.clip(0,.5)*2); d=lin(hx(a))*(H[...,None])+lin(hx(b))*(1-H[...,None]); draw(n,d,H*2,size,(.5,.08))
herring('herring','#7f5b38','#5c3f27',.9)
def weave(n,a,b,size,k,res=512): y,x=sheet(res); X,Y=x*k,y*k; o=(np.floor(X)+np.floor(Y))%2; f=np.where(o,np.sin(np.pi*(X%1)),np.sin(np.pi*(Y%1))); hole=((X%1-.5)**2+(Y%1-.5)**2)<.035; d=lin(hx(a))*(.55+.45*f[...,None]); d=np.where(hole[...,None],lin(hx(b)),d); draw(n,d,np.where(hole,0,f)*2,size,(.6,.05))
weave('rattan','#d8b98a','#8a6238',.16,8)
def dots(n,bg,fg,size,k,res=512,rough=(.5,.06),kind=0):
    y,x=sheet(res); r=(y*k).astype(int); u,v=(x*k+(r%2)*.5)%1-.5,y*k%1-.5; q=np.hypot(u,v); a=np.arctan2(v,u); m={0:q<.2,1:(q<.26+.1*np.cos(4*a))&(q>.1),2:np.abs(np.abs(u)+np.abs(v)-.42)<.045}[kind]; draw(n,np.where(m[...,None],lin(hx(fg)),lin(hx(bg))),m*1.5,size,rough)
dots('charcoal','#968a5a','#a9984f',.3,12); dots('panelcream','#d9c6a5','#cdb68f',.36,6,kind=2); dots('mustard','#c9a05c','#bd9049',.4,8,kind=1); dots('nichegold','#e9dcc0','#cfb177',.4,4,kind=1); dots('blind','#d6bfa3','#c3a37f',.6,4,kind=1); dots('ceilcork','#d08a4a','#b3592b',.5,8,kind=1)
stripes('greenflute','#4a6348',.3,8,shade=.55); stripes('navyflute','#25406b',.4,4,(.55,.05),sharp=.4,shade=.6); stripes('fluted','#c9c2b2',.24,12,(.14,.03),shade=.35); stripes('ceillouvre','#7a4c2c',.5,10,(.45,.06),sharp=.35,shade=.6,ax=0); stripes('greyflute','#7b7c80',.9,2,(.6,.04),sharp=.06,shade=.4)
dots('frosted','#d8cfbd','#e8e2d5',.12,6,256,(.3,.03)); weave('textured','#d9d0be','#c6bba5',.1,8,256)
mat('greenlam','grey_lati_veneer',1,'#40573f',.2,(.4,.05),.1); mat('navy','grey_lati_veneer',1,'#1f3458',.3,(.55,.05),.2); mat('creamlam','grey_lati_veneer',1,'#f0e4c6',.12,(.24,.03),.05); mat('greywall','painted_plaster_wall',2,'#7b7c80',.3,(.6,.06),.2); mat('ceilwood','walnut_veneer_02',1,'#6d4327',1.1,(.42,.1),.6); mat('oakframe','teak_veneer',1,'#a77c4f',.8,(.45,.1),.5)
mat('greyhide','brown_leather',.5,'#4f4b47',.8,(.45,.1),1); mat('rusthide','brown_leather',.5,'#b2552c',.7,(.5,.1),.8); mat('taupe','rough_linen',.5,'#9b8472',1,(.9,.05),1,sat=0,sheen=.4); mat('drape','rough_linen',.5,'#a99c90',1,(.95,.03),1,sat=0,cloth=.25); mat('bluelinen','rough_linen',.5,'#c4c9d2',1,(.92,.05),1.2,sat=0,sheen=.4)
def floral(n,size=.55,res=1024):   # blue, yellow and white flowers all over, for the bedroom's cork panels
    im=Image.new('RGB',(res,res),'#3b6fa6'); d=ImageDraw.Draw(im); r=np.random.default_rng(12); P=['#e8c14b','#f1ead6','#2b4f86','#6aa3b8','#d98f3a']
    for q in range(230):
        x,y=r.random(2)*res; s=r.uniform(16,52); c=P[r.integers(5)]; k=int(r.integers(5,9)); a0=r.random()*6
        for ox in(-res,0,res):
            for oy in(-res,0,res):
                X,Y=x+ox,y+oy
                if not(-80<X<res+80 and -80<Y<res+80): continue
                for i in range(k): a=a0+i*math.tau/k; e=s*.42; px,py=X+math.cos(a)*s*.62,Y+math.sin(a)*s*.62; d.ellipse([px-e,py-e,px+e,py+e],fill=c,outline='#24446f',width=2)
                e=s*.3; d.ellipse([X-e,Y-e,X+e,Y+e],fill=P[(q+1)%5],outline='#24446f',width=2)
    a=lin(im.filter(ImageFilter.GaussianBlur(.8))); draw(n,a*(.88+.24*NS(res,res,3)[...,None]),NS(res,res,3),size,(.85,.05),30)
import math
floral('floral')
def crane(n,size=1.,res=1024):   # pale silk with thin branches and leaves
    im=Image.new('RGB',(res,res),'#cfc2a8'); d=ImageDraw.Draw(im); r=np.random.default_rng(5)
    for b in range(7):
        x,y=r.random()*res,res*(b+1)/7; a=-1.2+r.random()*.6
        for i in range(46):
            X,Y=x+math.cos(a)*13,y+math.sin(a)*13; d.line([x,y,X,Y],fill='#6b5236',width=5-i//12); x,y=X,Y; a+=r.normal(0,.16)
            if i%4==2: t=a+r.choice([-1,1])*r.uniform(.6,1.2); L=r.uniform(22,40); px,py=x+math.cos(t)*L,y+math.sin(t)*L; w=9; d.polygon([(x,y),((x+px)/2-math.sin(t)*w,(y+py)/2+math.cos(t)*w),(px,py),((x+px)/2+math.sin(t)*w,(y+py)/2-math.cos(t)*w)],fill=['#7c8562','#5d6a4c','#b7674a'][r.integers(3)])
            if i%11==7: d.ellipse([x-13,y-13,x+13,y+13],fill=['#f0e6d6','#c4664a'][r.integers(2)])
    draw(n,lin(im.filter(ImageFilter.GaussianBlur(.8))),NS(res,res,3)*.6,size,(.7,.05),30)
crane('silk')
def motif(n,bg,fg,ac,kind,res=512):   # block-printed squares: a flower, a paisley or a lotus
    im=Image.new('RGB',(res,res),bg); d=ImageDraw.Draw(im); c=res/2; d.rectangle([18,18,res-18,res-18],outline=fg,width=5)
    def petal(cx,cy,a,L,w,f): p=[(cx,cy)]+[(cx+math.cos(a)*L*t-math.sin(a)*w*math.sin(math.pi*t**.8)*s,cy+math.sin(a)*L*t+math.cos(a)*w*math.sin(math.pi*t**.8)*s) for s,ts in((1,[.15,.3,.5,.7,.85,1]),(-1,[.85,.7,.5,.3,.15])) for t in ts]; d.polygon(p,fill=f)
    if kind=='flower':
        for k,(L,w,f) in enumerate(((190,34,fg),(130,26,ac),(74,17,bg))): [petal(c,c,i*math.tau/8+k*math.pi/8,L,w,f) for i in range(8)]
        d.ellipse([c-20,c-20,c+20,c+20],fill=fg)
    elif kind=='lotus':
        for k,(L,w,f) in enumerate(((215,46,fg),(160,34,ac),(100,22,bg))): [petal(c,c+95,-math.pi/2+i*.42,L*(1-.07*abs(i)),w,f) for i in(-3,3,-2,2,-1,1,0)]
        d.line([c,c+95,c,res-60],fill=fg,width=8)
    else:
        for k,(q,f) in enumerate(((1,fg),(.78,bg),(.6,ac),(.36,bg))): d.polygon([(c-8+q*(105*math.sin(t)*(1-.0*t)+55*max(0,(t-2.6))**1.6),c+40-q*(150*math.cos(t*.5)**1 if t<math.pi else 0)-q*0+q*(75 if t<.0 else 0)) if False else (c+q*(118*math.sin(t)*(math.sin(t/2)**1.3)+34*math.cos(t/2)**5),c+45-q*175*math.cos(t)*1.) for t in [i*math.tau/48 for i in range(48)]],fill=f)
    a=lin(im.filter(ImageFilter.GaussianBlur(1)))*(.86+.26*NS(res,res,4)[...,None]); out(n,a,np.full((res,res),.8),None,1,fit=True)
motif('mo_red','#7d1f22','#e6c79a','#c9743f','flower'); motif('mo_green','#4a5c2e','#e3d3a2','#c39a4a','flower'); motif('mo_gold','#c98a2b','#f3e3bd','#8a3a1f','flower'); motif('mo_blue','#9fc0c4','#c4502c','#2f6a4f','lotus'); motif('mo_black','#1d1512','#c98a52','#a8432b','paisley'); motif('mo_cream','#eadfc8','#a8763c','#cfae7c','paisley'); motif('mo_lotus','#efe3cc','#b63a35','#d98a5a','lotus')
def abstract(n,bg,cs,seed,W=640,H=800):   # soft poured shapes
    r=np.random.default_rng(seed); y,x=np.mgrid[0:H,0:W]/W; a=np.ones((H,W,3),np.float32)*lin(hx(bg)); f=sum(np.sin(x*r.uniform(2,6)+y*r.uniform(2,6)+r.random()*6)*r.uniform(.4,1) for _ in range(6))
    for i,c in enumerate(cs): m=np.clip((f-(i-.6)*.75)/.05,0,1)*np.clip(((i+.25)*.75-f)/.05,0,1); a=a*(1-m[...,None])+lin(hx(c))*m[...,None]
    out(n,a*(.92+.16*NS(H,W,3)[...,None]),np.full((H,W),.7),None,1,fit=True)
abstract('ab_dark','#e9e2d6',['#23262b','#c9763c','#1b1d20','#e2c7a3'],3); abstract('ab_pale','#efeae0',['#a9c3bf','#dcb98a','#efe6d6','#55787a'],8); abstract('ab_ink','#efece6',['#141414','#8d8a85','#1f1f1f'],21,800,640)
def gridrug(n,W,H,bg,ln,k,res=1024):
    w,h=res,int(res*H/W); y,x=np.mgrid[0:h,0:w]/w; m=(np.minimum(x*k%1,1-x*k%1)<.035)|(np.minimum(y*k%1,1-y*k%1)<.035); wv=.86+.14*np.sin(np.arange(h)*np.pi/2.2)[:,None]; d=np.where(m[...,None],lin(hx(ln)),lin(hx(bg)))*(wv*(.84+.3*NS(h,w,40)))[...,None]; out(n,d,np.full((h,w),.95),bump(np.broadcast_to(wv,(h,w))+m*.6,60),1,1.,fit=True)
gridrug('ruggrid',4.2,3.0,'#8d3b22','#d9b48c',14); gridrug('ruggrey',3,3,'#77777a','#8c8c8e',40,512); gridrug('rugpale',3.4,2.6,'#8f949c','#c9ccd1',26)
def mandala(n,res=1024):
    y,x=np.mgrid[0:res,0:res]/res*2-1; q=np.hypot(x,y); a=np.arctan2(y,x); m=np.zeros((res,res),bool)
    for k,(r0,r1,c) in enumerate(((.05,.16,8),(.2,.33,12),(.37,.52,20),(.57,.72,28),(.77,.94,36))): t=(q-r0)/(r1-r0); m|=(t>0)&(t<1)&(np.abs(np.cos(a*c/2))>.25+.7*np.abs(t-.35)); m|=np.abs(q-r1-.018)<.007
    out(n,np.where(m[...,None],lin(hx('#4b423b')),lin(hx('#ded2bf')))*(.88+.22*NS(res,res,5)[...,None]),np.full((res,res),.95),bump(NS(res,res,3),20),1,1.,fit=True)
mandala('rugmandala'); rug('rugcarmine',2.7,1.75,'#7a1f22',['#e2d2b4','#4a1417','#c98f5a'])
for a_,b_ in(('ceilgold','mo_gold'),('ceilred','mo_red'),('ceilgreen','mo_green')):   # the same squares overhead. Anything called ceil... is lifted off when the film looks down from above
    for k_ in 'dr': Image.open(f'{O}{b_}_{k_}.jpg').save(f'{O}{a_}_{k_}.jpg',quality=92)
    SPEC[a_]=dict(SPEC[b_])
mat('ceilflat','white_stucco',2,'#cdb894',.5,(.7,.06),.2); mat('ceildark','walnut_veneer_02',1,'#3b2418',1.1,(.42,.1),.6); mat('dark_cloth','rough_linen',.5,'#4a3f3b',1,(.92,.05),1.2,sat=0,sheen=.4)
flat('ceilstretch','#f2ede0',.5); flat('ceilbatten','#8a6034',.5); flat('bronzeglass','#6e4a28',.08); flat('goldleaf','#cda04e',.34,1)
json.dump(SPEC,open(O+'spec.json','w')); print(len(SPEC),'materials',sum(os.path.getsize(O+f) for f in os.listdir(O))//1000000,'MB')
