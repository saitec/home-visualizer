# Packs every surface for the website: colour + roughness in one file, bumps in another. python textures.py [house|scans]
import sys,os,json,pickle,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor as TP
import numpy as np
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__))+'/../'; OUT=R+'web/t/'; TMP=R+'out/ttmp/'; os.makedirs(OUT,exist_ok=True); os.makedirs(TMP,exist_ok=True)
K=os.environ.get('KTX','')+'/' if os.environ.get('KTX') else ''; ENV=dict(os.environ,LD_LIBRARY_PATH=K+'lib') if K else dict(os.environ)
def ktx(png,out,srgb,normal=False):
    if os.path.exists(out): return
    subprocess.run(['nice',K+'bin/toktx','--t2','--genmipmap','--encode','etc1s','--clevel','2','--qlevel','200' if srgb else '150','--threads','1','--assign_oetf','srgb' if srgb else 'linear']+(['--normal_mode'] if normal else [])+[out,png],check=True,env=ENV)
def one(name,d,r,n,size,nsize,rch=0):
    a=Image.open(d).convert('RGB'); s=min(size,max(a.size)); a=a.resize((s,s),Image.LANCZOS); q=Image.open(r).convert('RGB').split()[rch].resize((s,s),Image.LANCZOS) if r else Image.new('L',(s,s),150)
    a.putalpha(q); a.save(TMP+name+'_d.png',compress_level=1); ktx(TMP+name+'_d.png',OUT+name+'.ktx2',True)
    if n: b=Image.open(n).convert('RGB'); s=min(nsize,max(b.size)); b.resize((s,s),Image.LANCZOS).save(TMP+name+'_n.png',compress_level=1); ktx(TMP+name+'_n.png',OUT+name+'_n.ktx2',False,True)
jobs=[]
S=json.load(open(R+'tex/spec.json'))
BIG={**{k:512 for k in('charcoal','panelcream','mustard','nichegold','blind','ceilcork','greenflute','navyflute','fluted','ceillouvre','greyflute','frosted','textured','rattan','greenlam','navy','creamlam','greywall','greyhide','rusthide','taupe','drape','bluelinen','dark_cloth','ceilflat','ceildark','oakframe','mo_red','mo_green','mo_gold','mo_blue','mo_black','mo_cream','mo_lotus','ceilgold','ceilred','ceilgreen','ab_dark','ab_pale','ab_ink','ruggrey','redgranite')},'floor':2048,'door':1024,'walnut':1024,'teak':1024,'ashlar':1024,'wall':512,'ceil':512,'linen':512,'linenw':512,'boucle':512,'curtain':512,'leather':512}
if 'house' in sys.argv or len(sys.argv)<2:
    for m,s in S.items():
        if s.get('tex'): p=f'{R}tex/{m}_'; jobs.append((m,p+'d.jpg',p+'r.jpg',p+'n.jpg' if s.get('nor') else None,BIG.get(m,1024),1024 if m in('wall','ceil','ext') else 512 if m!='floor' else 1024))
if 'scans' in sys.argv or len(sys.argv)<2:
    W=pickle.load(open(R+'out/web_locked.pkl','rb')); seen={}; size={}
    for (z,n),l in W['S'].items():
        m=W['mesh'][n]; V=m['V'][:,:3]; e=max(np.linalg.norm((V.max(0)-V.min(0))*np.linalg.norm(M[:3,:3],axis=0)) for M in l); t=m['mat']
        if 'd' in t: size[t['d']]=max(size.get(t['d'],0),e); seen[t['d']]=t
    out={}
    for d,t in seen.items():
        nm='s_'+os.path.basename(d).replace('_diff_1k','').rsplit('.',1)[0].replace('_1k',''); a=t.get('a'); arm=a and '_arm' in a; s=1024 if size[d]>.9 else 512; jobs.append((nm,d,a if a and('_arm' in a or '_rough' in a) else None,t.get('n'),s,512 if s==1024 else 256,1 if arm else 0)); 
        out[d]=dict(t=nm,n='n' in t,m=float(np.asarray(Image.open(a).convert('RGB').resize((32,32)))[:,:,2].mean()/255) if arm else t.get('m',0))
    json.dump(out,open(R+'out/scantex.json','w'))
with TP(4) as ex: list(ex.map(lambda j:one(*j),jobs))
f=[os.path.getsize(OUT+q) for q in os.listdir(OUT)]; print(len(f),'files',sum(f)/1e6,'MB',max(f)/1e6)
