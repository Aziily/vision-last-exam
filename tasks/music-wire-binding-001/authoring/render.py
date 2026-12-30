import bpy,os,sys
from pathlib import Path
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:
 d.use=d.type=='METAL'
 print(d.name,d.type)
s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU'
s.cycles.samples=int(os.getenv('SPP','3'));s.cycles.use_denoising=True
s.render.use_persistent_data=True;s.render.use_motion_blur=False;s.camera.data.dof.use_dof=False
s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1
s.render.resolution_x=int(os.getenv('RES','960'));s.render.resolution_y=s.render.resolution_x*9//16
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
s.render.filepath=str(Path(os.environ['OUT']).resolve())+'/f####'
s.frame_start=int(os.getenv('BEGIN','25'));s.frame_end=int(os.getenv('END','28'))
bpy.ops.render.render(animation=True)
