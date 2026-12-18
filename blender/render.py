"""Render the three registered views directly from the high white models in Blender."""
import sys, bpy, math, json, argparse
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[1]
opts=argparse.ArgumentParser()
opts.add_argument('--preview',action='store_true')
opts.add_argument('--plate',type=int,nargs='+',default=[15,14,16])
opts.add_argument('--mode',nargs='+',default=['restored','ruins'])
opts.add_argument('--samples',type=int)
args=opts.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out=root/('.build/renders' if args.preview else 'docs/compare')
out.mkdir(exist_ok=True,parents=True)
def studio(scene,plate):
    scene.render.engine='CYCLES'
    scene.cycles.samples=args.samples or (5 if args.preview else 32)
    scene.cycles.use_denoising=True
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=0.035
    scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=2
    scene.cycles.seed=15
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.resolution_percentage=50 if args.preview else 100
    scene.render.film_transparent=False
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=0.2
    # Studio objects are temporary. They never enter either GLB or the evidence inventory.
    bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-0.003))
    plane=bpy.context.object
    plane.name='Studio floor'
    mat=bpy.data.materials.new('Neutral horizon')
    mat.diffuse_color=(0.305,0.355,0.365,1)
    mat.roughness=1
    plane.data.materials.append(mat)
    bpy.ops.object.light_add(type='SUN')
    light=bpy.context.object
    light.name='Soft sunlight'
    light.rotation_euler=Vector((0.95,0.61,-0.78) if plate!=16 else (-0.95,-0.61,-0.78)).to_track_quat('-Z','Y').to_euler()
    light.data.energy=3.32
    light.data.color=(1,0.96,0.89)
    light.data.angle=math.radians(10)
    world=scene.world;world.use_nodes=True
    tree=world.node_tree; nodes=tree.nodes; link=tree.links.new
    nodes.clear()
    def node(t):return nodes.new('ShaderNode'+t)
    output=node('OutputWorld')
    environment=node('Background'); environment.inputs[0].default_value=(0.65,0.80,1,1);environment.inputs[1].default_value=0.31
    backdrop=node('Background')
    direction=node('TexCoord'); z=node('SeparateXYZ')
    link(direction.outputs['Normal'],z.inputs[0])
    rng=node('MapRange')
    rng.inputs['From Min'].default_value=-0.34
    rng.inputs['From Max'].default_value=0
    link(z.outputs[2],rng.inputs['Value'])
    sky=node('MixRGB'); sky.inputs[1].default_value=(0.065,0.124,0.150,1)
    sky.inputs[2].default_value=(0.182,0.257,0.284,1)
    link(rng.outputs[0],sky.inputs[0]);link(sky.outputs['Color'],backdrop.inputs[0])
    ray=node('LightPath');mix=node('MixShader')
    link(ray.outputs['Is Camera Ray'],mix.inputs[0])
    link(environment.outputs[0],mix.inputs[1]);link(backdrop.outputs[0],mix.inputs[2]);link(mix.outputs[0],output.inputs[0])
for mode in args.mode:
    for plate in args.plate:
        bpy.ops.wm.open_mainfile(filepath=str(root/f'data/models/high/{mode}.blend'),load_ui=False)
        scene=next(s for s in bpy.data.scenes if s.get('engraving_plate')==plate)
        bpy.context.window.scene=scene
        scene.world=next(s for s in bpy.data.scenes if s.get('site_master')).world
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()
        assert scene.camera['plate']==plate
        assert all(o.get('plate')==plate for o in scene.objects)
        obs=json.loads((root/'data/calibration/observations.json').read_text())[str(plate)]
        scene.render.resolution_x,scene.render.resolution_y=obs['pixels']
        studio(scene,plate)
        scene.render.filepath=str(out/f"{plate}-{'render' if mode=='restored' else 'ruins'}.png")
        bpy.ops.render.render(write_still=True)
        print('FRAME',scene.render.filepath,flush=True)
