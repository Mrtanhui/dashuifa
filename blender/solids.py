"""Construction primitives. X left/right, camera along +Y, Z up. All lengths come from cards."""
from math import pi, tau, sin, cos, radians
from contextlib import contextmanager
import bpy, bmesh, stone
from mathutils import Vector, Matrix
from types import SimpleNamespace as NS

def dimensions(m):
    def read(t):
        x,y,z,w,d,h=[t[key+'_m'] for key in ('x','y','z','width','depth','height')]
        return NS(x=x,y=y,z=z,w=w,d=d,h=h,top=z+h,front=y-d/2,back=y+d/2)
    return NS(**{k:read(v) for k,v in m['boxes'].items()})

def sides(): return (-1,1)
def fractions(n): return [i/n for i in range(n+1)]
def lerp(a,b,t): return a+(b-a)*t

class Group:
    def __init__(self,cards,name,mode,high,material):
        self.cards=cards; self.card=cards[name]; self.name=name
        self.model=self.card['model']; self.plate=self.model['plate']
        self.ruin=mode=='ruins'; self.mode=mode
        self.segments=48 if high else 20
        self.mat=material
        self.v=[]; self.f=[]; self.smooth=set()
        self.palette=[]
        self.base_tone='weathered' if self.ruin else self.model.get('finish',{}).get('base','stone')
        self.tone=self.base_tone
        self.pose=Matrix.Identity(4)
        self.b=self.get(name);self.r=NS(**self.model.get('ratios',{}))
        self.c=NS(**self.model.get('counts',{}));self.i=NS(**self.model.get('inferred_counts',{}))
        self.suffix='';self.meta={}
        self.rich=self.model.get('surface_stage',0)>=4 and not self.ruin
        self.d=NS(**self.model.get('detail',{}).get('ratios',{}))
    def get(self,name):return dimensions(self.cards[name]['model'])
    def remnant(self,name=None):
        assert self.ruin
        metadata=self.cards[name or self.name]['model']
        return NS(**{key:metadata['additional_dimensions'][label]['metres']
                     for key,label in metadata['ruin_keys'].items()})
    @contextmanager
    def frame(self,x=0,y=0,z=0,yaw=0):
        before=self.pose
        self.pose=before@Matrix.Translation((x,y,z))@Matrix.Rotation(radians(yaw),4,'Z')
        try:yield
        finally:self.pose=before
    @contextmanager
    def pigment(self,key):
        before=self.tone
        self.tone=key
        try:yield
        finally:self.tone=before
    def face(self,ids,smooth=False):
        if smooth:self.smooth.add(len(self.f))
        self.f.append(tuple(ids))
    def vertex(self,x,y,z):
        self.palette.append(self.tone)
        self.v.append(tuple(self.pose@Vector((x,y,z))))
        return len(self.v)-1
    def stitch(self,rows,loops=False,smooth=False,cap=True):
        last=len(rows) if loops else len(rows)-1
        for j in range(last):
            a,b=rows[j],rows[(j+1)%len(rows)]
            for i in range(len(a)):
                self.face([a[i-1],a[i],b[i],b[i-1]],smooth)
        if cap and not loops:
            self.face(list(reversed(rows[0])))
            self.face(rows[-1])
    def loft(self,x,y,sections,n=4,smooth=False):
        # each section is (absolute height,width,depth); circles use diameters
        profile=[(-1,-1),(1,-1),(1,1),(-1,1)] if n==4 else [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
        self.stitch([[self.vertex(x+w*u/2,y+d*v/2,z) for u,v in profile] for z,w,d in sections],smooth=smooth)
    def box(self,x,y,z,w,d,h):
        assert min(w,d,h)>0,(self.name,'bad box',w,d,h)
        self.loft(x,y,[(z,w,d),(z+h,w,d)])
    def block(self,a):self.box(a.x,a.y,a.z,a.w,a.d,a.h)
    def cyl(self,x,y,z,w,h,d=None,end=1,n=None):
        d=d or w
        self.loft(x,y,[(z,w,d),(z+h,w*end,d*end)],n or self.segments,True)
    def beam(self,start,end,radius,tip=None,n=None):
        # Circular sweep between physical endpoints. Never extrude along a screen normal.
        a=Vector(start);b=Vector(end)
        v=(b-a).normalized()
        assert (b-a).length>1e-6
        perp=v.orthogonal().normalized()
        other=v.cross(perp).normalized()
        size=n or (12 if self.segments>25 else 7)
        rows=[]
        for x,r in ((a,radius),(b,tip or radius)):
            rows.append([self.vertex(*(x+r*(cos(i*tau/size)*perp+sin(i*tau/size)*other))) for i in range(size)])
        self.stitch(rows,smooth=True)
    def orb(self,x,y,z,w,d,h,dome=False,n=None):
        # z at bottom. Domes have a flat base at the equator.
        n=n or (12 if self.rich and self.segments==20 and self.name.endswith('_garden') else self.segments)
        lon=range(n); lat=max(4,n//2)
        steps=[i/lat for i in range(0 if dome else 1,lat)]
        rows=[]
        for t in steps:
            phi=t*pi/2 if dome else (t-0.5)*pi
            height=z+h*(sin(phi) if dome else (1+sin(phi))/2)
            rows.append([self.vertex(x+w*cos(tau*i/n)*cos(phi)/2,y+d*sin(tau*i/n)*cos(phi)/2,height) for i in lon])
        self.stitch(rows,smooth=True,cap=False)
        if dome:self.face(rows[0][::-1])
        else:
            bottom=self.vertex(x,y,z)
            for i in lon:self.face([bottom, rows[0][i], rows[0][i-1]],True)
        top=self.vertex(x,y,z+h)
        for i in lon:self.face([top,rows[-1][i-1],rows[-1][i]],True)
    def xp(self,coords,y,d):
        # extruded XZ profile
        self.stitch([[self.vertex(x,yy,z) for x,z in coords] for yy in (y-d/2,y+d/2)])
    def zp(self,coords,z,h):
        self.stitch([[self.vertex(x,y,zz) for x,y in coords] for zz in (z,z+h)])
    def ring(self,x,y,points,z,h,inner=0,close=True):
        if inner==0:
            self.zp([(x+u,y+v) for u,v in points],z,h)
            return
        rows=[]
        for u,v in points:
            rows.append([self.vertex(x+u*k,y+v*k,zz) for k,zz in [(1,z),(1,z+h),(inner,z+h),(inner,z)]])
        self.stitch(rows,loops=close)
    def arc(self,x,y,z,radx,radz,inner,d,a=0,b=pi,inner_rise=None):
        rows=[]
        for t in fractions(self.segments):
            angle=lerp(a,b,t)
            rows.append([self.vertex(x+radx*cos(angle)*k,yy,z+radz*sin(angle)*(inner_rise if inner_rise is not None and k==inner else k))
                for k,yy in [(1,y-d/2),(1,y+d/2),(inner,y+d/2),(inner,y-d/2)]])
        self.stitch(rows)
    def stamp(self,suffix='',level=None,**tags):
        if not self.f:return
        name=self.name+suffix
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        mesh.update()
        for i in self.smooth: mesh.polygons[i].use_smooth=True
        if mesh.validate(verbose=False): raise ValueError(name+' generated invalid polygons')
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        x,y,z,angle=self.model['origin_xyz_yaw_deg']
        obj.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(angle),4,'Z')
        if self.model.get('finish'):
            stone.colour(mesh,self.palette)
            kind=stone.family(self.name)
            mesh.materials.append(stone.pbr(kind,False))
            tags.update(finish=kind,finish_level='D')
        else:mesh.materials.append(self.mat)
        source=tags.pop('primary_source_override',self.card['primary_source'])
        if self.ruin and self.model.get('ruin_level'):level=self.model['ruin_level']
        properties=dict(evidence_id=self.name,evidence_level=level or self.card['reconstruction']['evidence_level'],
                        shape_level=self.card['reconstruction']['evidence_level'],plate=self.plate,stage='exterior',
                        state=self.mode,dimension_assumptions='D',primary_source=source,**tags)
        for k,v in properties.items():
            obj[k]=v
            mesh[k]=v
        self.v=[]; self.f=[];self.smooth=set()
        self.palette=[]; self.tone=self.base_tone
        return obj

def centred_profile(g,x,y,z,w,d,h,pairs):
    vertices=[(x+sign*w*wid/2,z+h*height) for sign in (-1,1) for height,wid in (pairs if sign<0 else pairs[::-1])]
    g.xp(vertices,y,d)

def layered_tree(g,a):
    r=g.r
    for s in sides():
        x=s*abs(a.x)
        with g.pigment("bark"):g.cyl(x,a.y,0,a.w*r.stem,a.h)
        for i,(top,bottom,width) in enumerate(g.model['layers_h_h_width']):
            tone="leaves" if i%2==0 else "hedge"
            if g.rich:
                from garden import canopy
                canopy(g,x,a.y,a.h*bottom,a.w*width,a.d*width,a.h*(top-bottom),
                       34 if g.segments>25 else 12,i+s,.48,tone,i!=0)
            else:
                with g.pigment(tone):g.orb(x,a.y,a.h*bottom,a.w*width,a.d*width,a.h*(top-bottom),dome=i!=0)

def hipped(g,a,top,depth=None):
    g.loft(a.x,a.y+a.d/2,[(a.z,a.w,a.d),(a.top,a.w*top,a.d*(depth or top))])

def wall_arch(g,x,y,z,w,d,h,opening,spring,fill=True,inner_rise=None):
    # A U-shaped façade with an actual arched opening.
    iw=w*opening; sw=(w-iw)/2; level=z+h*spring
    for s in sides():g.box(x+s*(iw+sw)/2,y,z,sw,d,h*spring)
    g.arc(x,y,level,w/2,h*(1-spring),opening,d,inner_rise=inner_rise)
    if fill:
        coords=[(x-w/2,z+h),(x-w/2,level)]
        coords.extend((x+w*cos(pi*t)/2,level+h*(1-spring)*sin(pi*t)) for t in fractions(g.segments//2)[-2:0:-1])
        coords.extend([(x+w/2,level),(x+w/2,z+h)])
        # split at the tangent so no two faces overlap on the arc
        centre=len(coords)//2
        g.xp(coords[:centre+1],y,d);g.xp(coords[centre:],y,d)
