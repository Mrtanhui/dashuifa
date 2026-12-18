"""A D-level palette shared by losslessly packed glTF and Cycles, zero texture downloads."""
import json, bpy
from pathlib import Path
data=json.loads((Path(__file__).resolve().parents[1]/'.build/finishes.json').read_text())
tuning=data['grain']
def rgb(h):
    return [i/255 for i in bytes.fromhex(str(h))]+[1.0]
paint={key:rgb(h) for key,h in data['swatches'].items()}
def family(id):
    if id in ('dashuifa_outlets','dashuifa_deer','dashuifa_hounds'):return 'metal'
    if id.endswith(('_garden','_base','_steps')):return 'ground'
    if id.endswith(('_arch','_towers','_columns','_crown','_screen','_basins','_wings')):return 'carved'
    return 'other'

def colour(mesh,swatches):
    assert len(mesh.vertices)==len(swatches)
    c=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
    mesh.color_attributes.active_color=c
    mesh.color_attributes.render_color_index=0
    for index,key in enumerate(swatches):
        c.data[index].color_srgb=paint[key]

def pbr(key,procedural):
    prefix='Cycles · ' if procedural else 'GLB · '
    name=prefix+key
    if name in bpy.data.materials:return bpy.data.materials[name]
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.roughness=data['roughness'][key]
    mat.metallic=0.68 if key=='metal' else 0.0
    tree=mat.node_tree
    bsdf=tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value=mat.roughness
    bsdf.inputs['Metallic'].default_value=mat.metallic
    def new(name,x,y):
        n=tree.nodes.new('ShaderNode'+name)
        n.location=x,y
        return n
    link=tree.links.new
    col=new('VertexColor',-450,470)
    col.layer_name='Pigment'
    if not procedural:
        link(col.outputs['Color'],bsdf.inputs['Base Color'])
        return mat
    # Coordinates in metres keep tooling marks independent of component box dimensions.
    coord=new('NewGeometry',-1600,80)
    mapnode=new('VectorMath',-1380,260)
    mapnode.operation='MULTIPLY'
    mapnode.inputs[1].default_value=(.51,.77,1.24)
    link(coord.outputs['Position'],mapnode.inputs[0])
    def noise(x,y,scale,detail,warp,vector):
        n=new('TexNoise',x,y)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.63
        n.inputs['Distortion'].default_value=warp
        link(vector,n.inputs['Vector'])
        return n.outputs['Fac']
    veins=noise(-1140,300,tuning['veins'],4.5,.62,mapnode.outputs[0])
    fine=noise(-1140,-60,tuning['pores'],2,.13,coord.outputs['Position'])
    base=new('ValToRGB',-880,270)
    ramp=base.color_ramp
    ramp.interpolation='EASE'
    ramp.elements[0].position=.20
    ramp.elements[0].color=(.54,.51,.43,1)
    ramp.elements[1].position=.79
    ramp.elements[1].color=(1.03,1.03,1.01,1)
    for t,v in [(.434,(.89,.855,.803,1)),(.446,(.63,.61,.54,1)),(.458,(.91,.892,.86,1)),(.61,(1.03,1.025,1.006,1))]:
        ramp.elements.new(t).color=v
    link(veins,base.inputs[0])
    speckle=new('MixRGB',-530,150)
    speckle.blend_type='OVERLAY'
    speckle.inputs[0].default_value=tuning['tint']
    link(base.outputs['Color'],speckle.inputs[1])
    link(fine,speckle.inputs[2])
    tint=new('MixRGB',-235,360)
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=.74 if key!='ground' else .98
    link(col.outputs['Color'],tint.inputs[1])
    link(speckle.outputs['Color'],tint.inputs[2])
    link(tint.outputs[0],bsdf.inputs['Base Color'])
    bump=new('Bump',-250,-120)
    bump.inputs['Strength'].default_value=.25
    bump.inputs['Distance'].default_value=tuning['relief']
    link(fine,bump.inputs['Height'])
    link(bump.outputs['Normal'],bsdf.inputs['Normal'])
    if key=='ground' and 'foliage' in tuning:
        # Only the planted areas use the green-dominant swatches in this family.
        channels=new('SeparateColor',-930,1000)
        link(col.outputs['Color'],channels.inputs[0])
        mask=new('Math',-680,1000)
        mask.operation='GREATER_THAN'
        link(channels.outputs[1],mask.inputs[0])
        link(channels.outputs[0],mask.inputs[1])
        leaf=noise(-1240,790,tuning['foliage'],3.5,.29,coord.outputs['Position'])
        shade=new('ValToRGB',-930,780)
        ramp=shade.color_ramp
        ramp.interpolation='EASE'
        ramp.elements[0].position=.337
        ramp.elements[0].color=(.43,.51,.50,1)
        ramp.elements[1].position=.667
        ramp.elements[1].color=(1.98,1.67,1.12,1)
        link(leaf,shade.inputs[0])
        color=new('MixRGB',-520,600)
        color.blend_type='MULTIPLY'
        color.inputs[0].default_value=1
        link(col.outputs['Color'],color.inputs[1])
        link(shade.outputs[0],color.inputs[2])
        final=new('MixRGB',-55,567)
        link(mask.outputs[0],final.inputs[0])
        link(tint.outputs[0],final.inputs[1])
        link(color.outputs[0],final.inputs[2])
        link(final.outputs[0],bsdf.inputs['Base Color'])
        detail=new('Bump',-75,-330)
        detail.inputs['Distance'].default_value=tuning['twig']
        link(mask.outputs[0],detail.inputs['Strength'])
        link(leaf,detail.inputs['Height'])
        link(bump.outputs[0],detail.inputs['Normal'])
        link(detail.outputs[0],bsdf.inputs['Normal'])
    return mat
