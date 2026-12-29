import sys; from scene import *
import pickle; from cams import C
kind,out,w,h,spp=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); names=sys.argv[6:]
reset(); s=[bpy.context.scene]
bpy.ops.wm.open_mainfile(filepath=R+'out/home.blend'); LAMPS[:]=pickle.load(open(R+'out/lamps.pkl','rb')); light(kind); os.makedirs(R+'out/'+out,exist_ok=True)
for n in names: p,to,mm,ed,ee=C[n]; cam(p,to,mm,fs=0); shot(f'{R}out/{out}/{n}.png',w,h,spp,ed if kind=='day' else ee)
