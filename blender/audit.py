"""Offline geometric QA of both saved .blends. No scene changes are saved."""
import json, bpy, sys, bmesh, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
scene=json.loads((ROOT/'data/scene.json').read_text())
tol=0.0001  # 0.1 mm numerical contact tolerance, not heritage accuracy.
class Block:
    def __init__(self,name,plate,vs,faces):
        self.name=name
        self.plate=plate
        self.lo=[min(axis) for axis in zip(*vs)]
        self.hi=[max(axis) for axis in zip(*vs)]
        self.rep=vs[0]
        self.vertices=vs
        self.tree=BVHTree.FromPolygons(vs,faces,all_triangles=True,epsilon=tol)
        self.links=set()
    def contains(self,v):
        if any(x<lo-tol or x>hi+tol for x,lo,hi in zip(v,self.lo,self.hi)):return False
        p,normal,tri,d=self.tree.find_nearest(v)
        return d<tol or (v-p).dot(normal)<0
    def touches(self,b):
        if self.plate!=b.plate:return False
        if any(a1<b0-tol or b1<a0-tol for a0,a1,b0,b1 in zip(self.lo,self.hi,b.lo,b.hi)):return False
        if self.tree.overlap(b.tree) or b.contains(self.rep) or self.contains(b.rep):return True
        # BVH intersection need not report two coplanar triangle faces.
        return any(self.contains(v) for v in b.vertices) or any(b.contains(v) for v in self.vertices)
    def label(self):
        return [self.name,[round((a+b)/2,3) for a,b in zip(self.lo,self.hi)],[round(h-l,3) for l,h in zip(self.lo,self.hi)]]
def check(mode):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f'data/models/high/{mode}.blend'),load_ui=False)
    assert bpy.context.scene.get('engraving_plate')==15
    s=next(s for s in bpy.data.scenes if s.get('site_master'))
    bpy.context.window.scene=s
    s.frame_set(s.frame_current)
    for ob in s.objects:ob.update_tag(refresh={'OBJECT'})
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    assert s.camera['plate']==15
    for camera in scene['cameras']:
        obj=next(o for o in s.objects if o.type=='CAMERA' and o['plate']==camera['plate'])
        sub=next(v for v in bpy.data.scenes if v.get('engraving_plate')==camera['plate'])
        assert sub.camera==obj and [sub.render.resolution_x,sub.render.resolution_y]==camera['image_size']
        assert set(sub.objects)=={o for o in s.objects if o['plate']==camera['plate']}
        assert abs(obj.data.lens-camera['lens_mm'])<1e-5
        assert max(abs(obj.evaluated_get(graph).matrix_world[i][j]-camera['world_blender'][i][j]) for i in range(4) for j in range(4))<.0001,(s.name,bpy.context.scene.name,obj.name,obj.location[:],list(map(list,obj.matrix_world)),camera['world_blender'])
    blocks=[]
    surfaces={}
    for ob in sorted(s.objects,key=lambda a:a.name):
        if ob.type!='MESH':continue
        mesh=ob.data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        nonmanifold=sum(not edge.is_manifold for edge in bm.edges)
        signed_volume=bm.calc_volume(signed=True)
        bm.free()
        matrix=ob.evaluated_get(graph).matrix_world
        assert ob.parent is None and not ob.constraints
        assert max(abs(matrix[i][j]-ob.matrix_basis[i][j]) for i in range(4) for j in range(4))<tol
        world=[matrix@p.co for p in mesh.vertices]
        assert all(math.isfinite(k) for xyz in world for k in xyz)
        # Capture geometric extents, distinct from individual control boxes.
        bounds=[[round(min(v),5),round(max(v),5)] for v in zip(*world)]
        surfaces[ob.name]=dict(evidence_id=ob['evidence_id'],level=ob['evidence_level'],plate=ob['plate'],
             bounds_blender_m=bounds,nonmanifold_edges=nonmanifold,signed_volume=round(signed_volume,5))
        if nonmanifold or signed_volume<=0:print('CHECK TOPOLOGY',ob.name,nonmanifold,signed_volume)
        rep=list(range(len(world)))
        def find(a):
            while rep[a]!=a:
                rep[a]=rep[rep[a]]
                a=rep[a]
            return a
        for edge in mesh.edges:
            u,v=edge.vertices
            rep[find(u)]=find(v)
        tris=defaultdict(list)
        m=0
        for t in mesh.loop_triangles:
            if t.area<1e-11:m+=1
            tris[find(t.vertices[0])].append(list(t.vertices))
        if m:print('CHECK TRIANGLES',ob.name,m)
        surfaces[ob.name]['degenerate_triangles']=m
        surfaces[ob.name]['solids']=len(tris)
        if ob['evidence_id']=='dashuifa_outlets':assert len(tris)==ob['per_tower']==44
        for i,faces in enumerate(tris.values()):
            ids=sorted(set(v for f in faces for v in f))
            index={key:j for j,key in enumerate(ids)}
            blocks.append(Block(ob.name+'.'+str(i),ob['plate'],[world[v] for v in ids],[[index[u] for u in f] for f in faces]))
    blocks.sort(key=lambda o:o.lo[0])
    for i,a in enumerate(blocks):
        for b in blocks[i+1:]:
            if b.lo[0]>a.hi[0]+tol:break
            if a.touches(b):
                a.links.add(b)
                b.links.add(a)
    # Test all bases on the filled plane and ensure no marker intersects a rim or tower.
    verified=0
    for obj in blocks:
        if not obj.name.startswith('dashuifa_outlets.'):continue
        feet=[v for v in obj.vertices if abs(v.z-obj.lo[2])<=tol]
        contacts=[a for a in obj.links if a.name.startswith('dashuifa_side_pools.')]
        assert feet and len(contacts)==len(obj.links)==1,(obj.name,[a.name for a in obj.links])
        assert all(contacts[0].contains(v) for v in feet),obj.name
        verified+=1
    assert verified==(88 if mode=='restored' else 0)
    touched=set()
    todo=[v for v in blocks if v.lo[2]<=tol]
    def visit(todo):
        while todo:
            a=todo.pop()
            if a not in touched:
                touched.add(a)
                todo.extend(a.links-touched)
    visit(todo)
    disconnected=[]
    for b in blocks:
        if b in touched: continue
        before=set(touched)
        visit([b])
        group=sorted([a.label() for a in (touched-before)])
        disconnected.append(group)
        print('DETACHED',mode,len(group),group[:2])
    print('QA',mode,len(surfaces),'meshes',len(blocks),'solids, detached groups',len(disconnected))
    return dict(meshes=surfaces,solids=len(blocks),detached_groups=disconnected,markers_on_plane=verified)
results={mode:check(mode) for mode in ('restored','ruins')}
(ROOT/'.build/solid-audit.json').write_text(json.dumps(results,indent=2))
if '--strict' in sys.argv:
    for result in results.values():
        assert not result['detached_groups']
        for mesh in result['meshes'].values():
            assert mesh['degenerate_triangles']==mesh['nonmanifold_edges']==0 and mesh['signed_volume']>0
