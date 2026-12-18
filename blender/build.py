"""Blender 4.5 background driver for the registered exterior white masses."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector
from pathlib import Path
import sys, json, math, hashlib

BL=Path(__file__).resolve().parent
ROOT=BL.parent
sys.path.insert(0,str(BL))
import fountain,palace,screen,carving,stone,water,ornament,garden,palace_detail,screen_detail
from solids import Group

DATA=ROOT/'data'; CACHE=ROOT/'.build'
def js(path):return json.loads(path.read_text())
cards={c['id']:c for c in js(CACHE/'cards.json')}
cams=js(CACHE/'cameras.json')
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name="00 · 西洋楼全轴线"
s["site_master"]=True
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=1
s.render.resolution_percentage=100
s.render.film_transparent=False
material=bpy.data.materials.new('White mass')
material.diffuse_color=(0.84,0.84,0.84,1)
material.roughness=1
cameras=[]
for i,key in enumerate(('15','14','16')):
    c=cams[key]
    w,h=c['image_size']
    px,py=c['principal']
    data=bpy.data.cameras.new('Plate '+key)
    obj=bpy.data.objects.new('Camera '+str(i+1)+' · Plate '+key,data)
    bpy.context.collection.objects.link(obj)
    obj.matrix_world=Matrix(c['matrix_world'])
    data.type='PERSP'
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36
    data.lens=c['focal_px']*data.sensor_width/w
    data.shift_x=(w/2-px)/w
    data.shift_y=(py-h/2)/w
    data.clip_start=0.05
    data.clip_end=400
    obj['plate']=int(key)
    obj['evidence_id']=c['source']
    obj['evidence_level']='B'
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.camera=obj
    bpy.context.view_layer.update()
    matrix=obj.matrix_world.copy()
    projection=obj.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h,scale_x=1,scale_y=1)
    screen_point=world_to_camera_view(s,obj,matrix@Vector((0,0,-1)))
    residual=math.hypot(screen_point.x*w-px,(1-screen_point.y)*h-py)
    assert residual<0.005,(key,residual)
    scenes_basis=Matrix.Rotation(-math.pi/2,4,'X')
    def rows(m):return [list(row) for row in m]
    c.update(id='view_'+str(i+1),lens_mm=data.lens,sensor_width_mm=data.sensor_width,
        world_blender=rows(matrix),world_three=rows(scenes_basis@matrix),
        projection=rows(projection),shift=[data.shift_x,data.shift_y],clip=[data.clip_start,data.clip_end],
        principal_check_px=residual,layer=int(key),fspy='calibration/plate-'+key+'.fspy')
    del c['matrix_world']
    cameras.append(c)
s.camera=next(obj for obj in s.objects if obj.type=='CAMERA' and obj['plate']==15)
s.render.resolution_x,s.render.resolution_y=cameras[0]['image_size']
scene={'schema_version':'0.3','site_id':'dashuifa','status':'exterior_review','surface_stage':next(iter(cards.values()))['model']['surface_stage'],'units':'metres',
    'basis':'Blender X east, local Y along axis towards Yuanyingguan, Z up. glTF X, Z, -Y. Row-major matrices.',
    'models':{},'components':[],'cameras':cameras,'clues':[],'omitted':['dashuifa_curled_animals'],
    'plate_visibility':'Narrative views isolate the group in the corresponding plate. All groups share one site coordinate frame.',
    'audit':{}}
for name,c in cards.items():
    scene['components'].append(dict(evidence_id=name,name_zh=c['name_zh'],plate=c['model']['plate'],
        evidence_level=c['reconstruction']['evidence_level'],card='evidence/'+name+'.yaml',primary_source=c['primary_source'],
        per_axis=c['reconstruction']['dimensions']['levels'],confidence=c['confidence']))
def save_views(filepath):
    """Linked per-plate scenes share the meshes and the three registered cameras."""
    work=bpy.context.window
    plate_scenes=[]
    try:
        for i,cam in enumerate(cameras,1):
            plate=cam['plate']
            shot=bpy.data.scenes.new('%02d · %s · 第%d幅' % (i,cam['name'],plate))
            shot['engraving_plate']=plate
            shot['evidence_id']=cam['source']
            shot.unit_settings.system='METRIC'
            shot.world=s.world
            shot.render.resolution_percentage=100
            shot.render.resolution_x,shot.render.resolution_y=cam['image_size']
            shot.render.engine='BLENDER_WORKBENCH'
            shot.display.shading.light='STUDIO'
            shot.display.shading.color_type='VERTEX' if scene['surface_stage']>=2 else 'SINGLE'
            shot.display.shading.single_color=(0.86,0.86,0.86)
            shot.display.shading.show_cavity=True
            shot.display.shading.cavity_type='WORLD'
            for obj in s.objects:
                if obj.get('plate')==plate:
                    shot.collection.objects.link(obj)
                    if obj.type=='CAMERA':shot.camera=obj
            assert shot.camera
            plate_scenes.append(shot)
        work.scene=plate_scenes[0]
        for screen_ui in bpy.data.screens:
            for area in screen_ui.areas:
                if area.type=='VIEW_3D':
                    view=area.spaces.active
                    view.overlay.show_overlays=False
                    view.region_3d.view_perspective='CAMERA'
                    view.region_3d.view_camera_zoom=0
        bpy.ops.wm.save_as_mainfile(filepath=str(filepath),copy=True,compress=True)
    finally:
        work.scene=s
        for shot in plate_scenes:bpy.data.scenes.remove(shot)

def build(mode,quality):
    for obj in list(s.objects):
        if obj.type=='MESH':
            mesh=obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.meshes.remove(mesh)
    bpy.ops.object.select_all(action='DESELECT')
    points=dict(outlets=[],deer=[])
    for name,c in cards.items():
        group=Group(cards,name,mode,quality=='high',material)
        group.water=points
        module={15:fountain,14:palace,16:screen}[group.plate]
        getattr(module,name)(group)
        group.stamp()
        if not group.ruin and group.model.get('water') and name=='dashuifa_deer':
            points['deer']=list(water.antlers(group))
            group.stamp('.antlers',level='D',inferred_relief=True,primary_source_override=group.model['water']['source'])
        if not group.ruin and group.model.get('detail'):
            with group.pigment('trim'):carving.add(group)
        if group.rich:
            ornament.fountain_detail(group)
            garden.add(group)
            palace_detail.add(group)
            screen_detail.add(group)
    bpy.context.view_layer.update()
    if mode=='restored' and scene['surface_stage']>=3:
        result=water.generate(cards,points)
        assert scene.get('water',result)==result
        scene['water']=result
    objs=[o for o in s.objects if o.type=='MESH']
    for obj in objs:
        floor=min((obj.matrix_world@v.co).z for v in obj.data.vertices)
        assert floor>=-1e-5,('Below site plane',obj.name,quality,mode,floor)
        obj.select_set(True)
    count=sum(len(o.data.loop_triangles) for o in objs)
    assert all('evidence_id' in o and 'evidence_level' in o for o in objs)
    if mode=='restored':assert set(o['evidence_id'] for o in objs)==set(cards)
    out=(CACHE/'plain' if quality=='mobile' else DATA/'models/high')/(mode+'.glb')
    out.parent.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
         export_yup=True,export_cameras=False,export_lights=False,export_texcoords=False,
         export_animations=False,export_skins=False,export_morph=False,export_extras=True,
         export_normals=True,export_tangents=False,export_apply=True,export_materials='EXPORT')
    assert 'FINISHED' in result
    scene['models'].setdefault(quality,{})[mode]=f'models/{quality}/{mode}.glb'
    scene['audit'][quality+'/'+mode]={'meshes':len(objs),'triangles':count,
        'source_bytes':out.stat().st_size,'ids':sorted(set(o['evidence_id'] for o in objs))}
    if quality=='high':
        s.render.engine='CYCLES'
        s.cycles.samples=24
        s.world.use_nodes=True
        s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.86,0.86,0.86,1)
        s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.68
        for obj in objs:
            if obj.get('finish'):
                obj.data.materials[0]=stone.pbr(obj['finish'],True)
        save_views(DATA/'models/high'/(mode+'.blend'))
    print('WHITE_MODEL',quality,mode,len(objs),count,out.stat().st_size)
for quality in ('mobile','high'):
    for mode in ('ruins','restored'):build(mode,quality)
assert sum(i['triangles'] for k,i in scene['audit'].items() if k.startswith('mobile/'))<=300000
(DATA/'scene.json').write_text(json.dumps(scene,ensure_ascii=False,indent=2)+'\n')
print('BUILD_VERIFIED',bpy.app.version_string,len(cameras),max(x['principal_check_px'] for x in cameras))
