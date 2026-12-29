# The sky for the website, kept as stops of light.
import bpy,numpy as np; from PIL import Image
import os; R=os.path.dirname(os.path.abspath(__file__))+'/../'; LG=(-10.,3.2)
for k,f,st,wb in(('day','golden_gate_hills',1.7,(1.14,1.,.87)),('eve','kiara_1_dawn',.16,(1,1,1))):
    im=bpy.data.images.load(f'{R}assets/hdri4/{f}.hdr'); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]*1.; l=a.max(2,keepdims=True); cap=14 if k=='day' else 60; a=a*np.minimum(1,cap/np.maximum(l,1e-6)); a=np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)*st*np.array(wb)
    while a.shape[1]>4096: a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
    e=((np.log2(np.maximum(a,2**LG[0]))-LG[0])/(LG[1]-LG[0])*255).round().clip(0,255).astype(np.uint8); Image.fromarray(e).save(f'{R}web/sky_{k}.webp',quality=88,method=6); print(k,a.shape,a.max(),a.mean())
