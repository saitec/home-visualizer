from scene import *
import furnish
reset(); t=time.time(); furnish.everything(); bpy.ops.file.pack_all if 0 else None; import pickle; pickle.dump(LAMPS,open(R+'out/lamps.pkl','wb')); bpy.ops.wm.save_as_mainfile(filepath=R+'out/home.blend',compress=False); print('BUILT %.0fs'%(time.time()-t),len(LAMPS),'lamps',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')//1000,'k faces',len(INST),'instances')
