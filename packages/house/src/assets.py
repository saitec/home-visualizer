# Downloads free (CC0) scans from Poly Haven. python assets.py models|textures|hdris RES name name ...
import sys,json,os,urllib.request,concurrent.futures as cf
H={'User-Agent':'asset-fetch/1.0'}; ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/')
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read()
def save(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); b=get(u); open(p+'.part','wb').write(b); os.replace(p+'.part',p)
def one(kind,res,n):
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+n))
        if kind=='models':
            r=res if res in f['gltf'] else sorted(f['gltf'])[0]; g=f['gltf'][r]['gltf']; d=f'{ROOT}models/{n}/'; save(g['url'],d+n+'.gltf')
            for k,v in g['include'].items(): save(v['url'],d+k)
        elif kind=='textures':
            for m,s in (('Diffuse','d'),('nor_gl','n'),('Rough','r')):
                if m in f: save(f[m][res]['jpg']['url'],f'{ROOT}tex/{n}_{s}.jpg')
        else: save(f['hdri'][res]['hdr']['url'],f'{ROOT}hdri/{n}.hdr')
        return 'ok '+n
    except Exception as e: return f'FAIL {n} {e}'
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as p: print('\n'.join(p.map(lambda n: one(sys.argv[1],sys.argv[2],n),sys.argv[3:])))
