# Photographs each big tree once, with nothing behind it, by day and in the evening.
from scene import *
import pickle,json
from PIL import Image
W=pickle.load(open(R+'out/web_locked.pkl','rb')); LG=(-10.,3.2); T=W['trees']; kinds=sorted({t[0] for t in T}); out=dict(pictures=[],at=[]); size={}
for kind in('day','eve'):
    for n in kinds:
        reset(); import kit; kit._lib.clear(); LAMPS[:]=[]; light(kind); kit_asset=asset(n,0,0,0,0,1); sc=bpy.context.scene; bpy.context.view_layer.update()
        obs=[o for o in sc.objects if o.type=='MESH']; P=np.array([(FLIP.inverted()@(o.matrix_world@Vector(c)))[:] for o in obs for c in o.bound_box]); lo,hi=P.min(0),P.max(0); w=max(hi[0]-lo[0],hi[2]-lo[2])*1.04; h=(hi[1])*1.03; size[n]=(w,h)
        d=bpy.data.cameras.new('c'); d.type='ORTHO'; d.ortho_scale=max(w,h); o=bpy.data.objects.new('c',d); sc.collection.objects.link(o); cx,cz=(lo[0]+hi[0])/2,(lo[2]+hi[2])/2; o.location=FLIP@Vector((cx,h/2,cz+60)); o.rotation_euler=(math.pi/2,0,0); d.clip_end=300; sc.camera=o
        sc.render.film_transparent=True; X=1024; rx,ry=(X,int(X*h/w)) if w>h else (int(X*w/h),X); sc.render.resolution_x,sc.render.resolution_y=rx,ry; sc.cycles.samples=24; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_mode='RGBA'; f=f'{R}out/tree_{n}_{kind}.exr'; sc.render.filepath=f; os.path.exists(f) or bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(f); a=np.empty(rx*ry*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(ry,rx,4)[::-1]; al=a[...,3:]; c=np.where(al>.02,a[...,:3]/np.maximum(al,.02),0)
        from scipy import ndimage as nd
        i=nd.distance_transform_edt(al[...,0]<.5,return_distances=False,return_indices=True); c=c[i[0],i[1]]; e=((np.log2(np.maximum(c,2**LG[0]))-LG[0])/(LG[1]-LG[0])*255).round().clip(0,255); Image.fromarray(np.dstack([e,al[...,0].clip(0,1)*255]).astype(np.uint8),'RGBA').save(f'{R}web/{n.split("_")[0]}_{kind}.webp',quality=82,method=6,alpha_quality=80); print('TREE',n,kind,rx,ry,w,h,flush=True)
out['pictures']=[dict(name=n.split('_')[0]) for n in kinds]
for i,(n,M) in enumerate(T):
    M=np.array(M); s=np.linalg.norm(M[:3,0]); w,h=size[n]; out['at'].append([kinds.index(n),*[round(float(v),2) for v in M[:3,3]],round(w*s,2),round(h*s,2),i%2])
json.dump(out,open(R+'web/trees.json','w'))
