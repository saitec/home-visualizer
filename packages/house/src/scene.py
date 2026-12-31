import sys,time; sys.path.insert(0,__file__.rsplit('/',1)[0])
from kit import *
import shell
def world(day=True,rot=0):
    import numpy as np
    sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputWorld'); b=N('ShaderNodeBackground'); b.name='BG'; e=N('ShaderNodeTexEnvironment'); mp=N('ShaderNodeMapping'); mp.name='MAP'; tc=N('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],e.inputs[0]); wb=N('ShaderNodeMix'); wb.data_type='RGBA'; wb.blend_type='MULTIPLY'; wb.inputs[0].default_value=1; wb.inputs[7].default_value=(1.14,1.0,.87,1) if day else (1,1,1,1); nt.links.new(e.outputs[0],wb.inputs[6]); nt.links.new(wb.outputs[2],b.inputs[0]); nt.links.new(b.outputs[0],o.inputs[0])
    im=bpy.data.images.load(R+f'assets/hdri/{"day" if day else "dusk"}.hdr'); e.image=im; mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); return b
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=10; c.diffuse_bounces=6; c.glossy_bounces=4; c.transparent_max_bounces=24; c.transmission_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=8; c.use_light_tree=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Base Contrast'; sc.render.use_persistent_data=True
SUNDIR=(-math.cos(math.radians(43))*math.cos(math.radians(28)),math.sin(math.radians(43)),math.cos(math.radians(43))*math.sin(math.radians(28)))  # a June morning: from the dining side, a little from the road
def light(kind):
    """day: one sun, one sky, no lamps. eve: the sky after sunset and the lamps that are really there."""
    day=kind=='day'; b=world(day,SKYROT[kind]); b.inputs[1].default_value=1.7 if day else .16
    if day: l=bpy.data.lights.new('sun','SUN'); l.energy=6.2; l.angle=math.radians(.6); l.color=(1,.91,.78); o=bpy.data.objects.new('sun',l); o.rotation_euler=(FLIP.to_3x3()@Vector(SUNDIR)).to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    for i,L in enumerate(LAMPS):
        k=1 if not day else L.get('day',0)
        if not k: continue
        l=bpy.data.lights.new('l','SPOT' if L['k']=='spot' else 'POINT'); l.energy=L['w']*k; l.color=(1,.71,.42); l.shadow_soft_size=L['size']; 
        if L['k']=='spot': l.spot_size=math.radians(L['cone']); l.spot_blend=.7
        o=bpy.data.objects.new('l',l); o.location=FLIP@Vector(L['p']); o.rotation_euler=(-(FLIP.to_3x3()@Vector(L['to']))).to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    m=bpy.data.materials.get('bulb'); 
    if m: m.node_tree.nodes['E'].inputs[1].default_value=.6 if day else 14
SKYROT=dict(day=0,eve=0)
def cam(p,to,mm=24,fs=5.6,focus=None,name='c'):
    d=bpy.data.cameras.new(name); d.lens=mm; d.sensor_width=36; d.clip_start=.05; d.clip_end=2000; o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); p,to=FLIP@Vector(p),FLIP@Vector(to); v=p-to
    h=Vector((v.x,v.y,0)); o.location=p; o.rotation_euler=h.to_track_quat('Z','Y').to_euler(); o.rotation_euler[0]=math.pi/2; sh=-v.z/h.length*mm/36; d.shift_y=max(-.45,min(.45,sh))   # verticals stay vertical: look up or down by shifting the lens, as architecture photographers do
    if fs: d.dof.use_dof=True; d.dof.aperture_fstop=fs; d.dof.focus_distance=focus or v.length
    bpy.context.scene.camera=o; return o
def shot(path,w=960,h=600,spp=48,ex=0.):
    sc=bpy.context.scene; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.cycles.samples=spp; sc.view_settings.exposure=ex; sc.render.filepath=path; sc.render.image_settings.file_format='PNG'; t=time.time(); bpy.ops.render.render(write_still=True); print('SHOT',path,'%.0fs'%(time.time()-t),flush=True)
