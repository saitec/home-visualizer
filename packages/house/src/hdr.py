# The sky picture without its sun disc (the sun is a separate lamp, so shadows stay clean).
import sys,os; import bpy,numpy as np
R=os.path.dirname(os.path.abspath(__file__))+'/../'
for src,dst,cap in(('golden_gate_hills','day',14),('kiara_1_dawn','dusk',60)):
    im=bpy.data.images.load(R+f'assets/hdri/{src}.hdr'); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4); l=a[:,:,:3].max(2,keepdims=True); a[:,:,:3]*=np.minimum(1,cap/np.maximum(l,1e-6)); o=bpy.data.images.new(dst,w,h,float_buffer=True); o.pixels.foreach_set(a.ravel()); o.filepath_raw=R+f'assets/hdri/{dst}.hdr'; o.file_format='HDR'; o.save(); print(dst,a[:,:,:3].mean((0,1)))
