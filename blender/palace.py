"""Plate 14. Front court and palace on a raised platform."""
from math import pi
from solids import sides, wall_arch, fractions, lerp

def yuanyingguan_base(g):
    a,b,w=g.b.platform,g.b.podium,g.b.outer;r=g.r
    # The front edge is the contact plane behind the fountain in the shared site.
    if g.ruin:
        g.box(0,a.y+a.d/2,a.z,a.w,a.d,a.h)
    else:
        # Leave two open sectors for the descending flights rather than bury them in a slab.
        cut=g.cards['yuanyingguan_rail']['model']['stair_inner_m'][0][1]
        span=g.get('yuanyingguan_rail').central.w
        g.zp([(-a.w/2,cut),(-span/2,cut),(-span/2,a.y),(span/2,a.y),(span/2,cut),
              (a.w/2,cut),(a.w/2,a.y+a.d),(-a.w/2,a.y+a.d)],a.z,a.h)
        v=g.b.pavement
        with g.pigment('gravel'):g.box(0,v.y+v.d/2,0,v.w,v.d,v.h)
    if g.ruin:
        g.box(0,b.y+b.d/2,0,b.w,b.d,b.h*(1-r.layer))
        return
    g.box(0,b.y+b.d/2,0,b.w,b.d,b.h*(1-r.layer))
    g.box(0,b.y+b.d/2,b.h*(1-r.layer),b.w+w.d,b.d+w.d,r.layer*b.h)
    for s in sides():
        g.box(s*w.w/2,w.y+(a.d+a.y-w.y)/2,0,w.d,a.d+a.y-w.y,w.h*(1-r.parapet))
        g.box(s*w.w/2,w.y+(a.d+a.y-w.y)/2,w.h*(1-r.parapet),w.d*(1+r.parapet),a.d+a.y-w.y,w.h*r.parapet)

def roof(g,a,x,top,depth,slab,bottom=None,centred=False):
    z=a.z if bottom is None else bottom
    base=lerp(z,a.top,slab)
    with g.pigment('roof'):g.loft(x,a.y if centred else a.y+a.d/2,[(z,a.w,a.d),(base,a.w,a.d),(a.top,a.w*top,a.d*depth)])

def opening(g,a,x,front):
    r=g.r
    reveal=a.d*r.inset
    wall_arch(g,x,front-reveal,a.z,a.w,reveal*2,a.h,r.window_open,1-r.arch_rise,False)
    g.box(x,front-reveal,a.z,a.w,reveal*2*(1+r.sill),a.h*r.sill)
    g.box(x,front-reveal,a.z+a.h*(1-r.arch_rise),a.w*(1+r.inset),reveal*2*(1+r.sill),a.h*r.ledge)
    # The façade plane inside the frame remains blank.

def yuanyingguan_facade(g):
    if g.ruin:return
    b=g.b; r=g.r
    a=b.centre
    half=abs(b.wing.x)-b.wing.w/2
    g.box(0,a.y+a.d/2,a.z,max(half*2,a.w),a.d,a.h*(1-r.base))
    
    g.box(0,a.y+a.d/2,a.top-a.h*r.base,a.w*(1+r.inset),a.d*(1+r.base),a.h*r.cap)
    # Close the fascia between the separately read elevation and eave.
    top_face=a.top+a.h*(r.cap-r.base)
    if b.eave.z>top_face:
        g.box(0,a.y+a.d/2,top_face,a.w,a.d,b.eave.z-top_face)
    roof(g,b.eave,0,1-r.half_slope,r.half_slope,r.eave)
    g.box(0,a.y+b.ridge.d/2,b.eave.top,b.ridge.w,b.ridge.d,b.ridge.z-b.eave.top)
    roof(g,b.ridge,0,r.slim,r.hip,r.eave)
    t=b.finial
    with g.pigment('metal'):g.loft(0,t.y,[(t.z,t.w,t.d),(t.z+t.h*r.half_slope,t.w*r.upper,t.d*r.upper),(t.top,t.w*r.upper,t.d*r.upper)])
    for s in sides():
        a=b.wing
        x=s*abs(a.x)
        g.box(x,a.y+a.d/2,a.z,a.w,a.d,a.h*(1-r.cap))
        g.box(x,a.y+a.d/2,a.top-a.h*r.cap,a.w*(1+r.base),a.d*(1+r.base),a.h*(r.cap-r.ledge))
        g.box(x,a.y+a.d/2,a.top-a.h*r.ledge,a.w*(1+r.inset),a.d*(1+r.ledge),a.h*r.ledge)
        for j in sides():
            ww=a.w*r.thickness
            g.box(x+j*(a.w-ww)/2,a.y,a.z,ww,ww,a.h*(1-r.cap))
        opening(g,b.window,s*abs(b.window.x),a.y)
        opening(g,b.door,s*abs(b.door.x),b.centre.y)
        roof(g,b.wingCap,x,r.upper,r.upper,r.eave)
        a=b.lantern
        x=s*abs(a.x)
        g.box(x,a.y,a.z+a.h*r.cap,a.w,a.d,a.h*(1-r.cap))
        g.box(x,a.y,a.z,a.w*(1+r.inset),a.d*(1+r.inset),a.h*r.cap)
        g.orb(x,a.y-a.d/2,a.z+a.h*(1-r.blank)/2,a.h*r.blank,a.w*r.inset,a.h*r.blank)
        roof(g,b.spire,s*abs(b.spire.x),r.hip,r.hip,r.eave,bottom=a.top,centred=True)

def yuanyingguan_entry(g):
    if g.ruin:return
    b=g.b;r=g.r
    a=b.portal
    arch=b.arch
    wall_arch(g,0,arch.y-arch.d/2,arch.z,arch.w,arch.d,arch.h,r.opening,r.spring,False)
    g.box(0,arch.y-arch.d/2,arch.top-(1-r.spring)*arch.h,arch.w,arch.d*(1+r.mount),arch.h*(1-r.spring)*r.mount)
    # Rounded upper volume with sloping shoulders and the blank circle.
    disk=b.disc; mid=disk.z+disk.h/2
    bottom=a.z+r.profile*a.h
    g.xp([(-a.w/2,bottom),(-disk.w/2,mid), (disk.w/2,mid),(a.w/2,bottom)],a.y-a.d/2,a.d)
    g.box(0,a.y-a.d/2,bottom-a.d*r.shoulder,a.w,a.d,a.d*r.shoulder)
    g.arc(0,a.y-a.d/2,mid,disk.w/2,disk.h/2,r.profile,a.d)
    g.orb(0,a.y-a.d,mid-disk.h*r.top/2,disk.w*r.top,disk.d,disk.h*r.top)

def yuanyingguan_columns(g):
    b=g.b;r=g.r
    def column(x,y,z,h):
        a=b.column
        g.box(x,y,z,a.w*r.plinth,a.d*r.plinth,h*r.foot)
        g.cyl(x,y,z+h*r.foot,a.w*r.shaft,h*(1-r.foot-r.head))
        g.box(x,y,z+h*(1-r.head),a.w*r.collar,a.d*r.collar,h*r.head)
    a=b.column
    platform=g.get('yuanyingguan_base').podium
    if g.ruin:
        for dx,dy,k in g.model['remnant_sites']:
            column(dx*platform.w,platform.y+platform.d*dy,platform.h*(1-g.cards['yuanyingguan_base']['model']['ratios']['layer']),a.h*k)
        return
    for s in sides():
        x=s*abs(a.x); y=a.y-a.d*r.projection
        column(x,y,platform.top,a.top-platform.top)
        # Lower return at the bottom of the entry is a geometric plinth.
        p=b.base
        g.box(s*abs(p.x),p.y+p.d/2,platform.top,p.w,p.d,p.top-platform.top)

def yuanyingguan_rail(g):
    if g.ruin:return
    b=g.b;r=g.r
    def segment(x,y,z,w,d,h,n):
        g.box(x,y,z,w,d,h*r.rail)
        g.box(x,y,z+h*(1-r.rail),w,d,h*r.rail)
        if not g.rich:g.box(x,y,z+h*r.rail,w,d*r.solid,h*(1-2*r.rail))
        for t in fractions(n):
            xx=x+(t-0.5)*w
            g.box(xx,y,z,h*r.post,d*(1+r.cap),h)
            g.box(xx,y,z+h,h*r.pier,d,h*r.cap)
    a=b.central
    segment(0,a.y,a.z,a.w,a.d,a.h,g.c.bays)
    for s in sides():
        a=b.flanks
        segment(s*abs(a.x),a.y,a.z,a.w,a.d,a.h,g.c.bays)
        run=a.y-b.central.y
        g.box(s*b.central.w/2,b.central.y+run/2,0,b.central.d,run,b.central.h*r.ledge)
        curve=[(s*abs(x),y,z) for x,y,z in g.model['stair_curve_m']]
        x0,y0,z0=g.model['stair_inner_m'][0]
        platform=g.get('yuanyingguan_base').platform
        # Outer cut and inner return use the same tread index, with a shorter inner run.
        edge=[(s*abs(x0),y0,0)]+[(x,y,z-curve[0][2]) for x,y,z in curve[2:]]
        inner=[(s*(b.central.w/2+(abs(x)-abs(x0))*r.bay_depth),platform.y+(y-y0)*r.bay_depth,z) for x,y,z in edge]
        for j in range(len(edge)-1):
            xy=[p[:2] for p in (edge[j],edge[j+1],inner[j+1],inner[j])]
            g.zp(xy,platform.z,edge[j][2]-platform.z)
        def rail_sweep(path,thickness):
            for offset in (0,1-r.rail):
                rows=[]
                for x,y,z in path:
                    top=z-offset*thickness
                    rows.append([g.vertex(x,y+dy,top-dz) for dy,dz in
                       [(0,0),(a.d,0),(a.d,thickness*r.rail),(0,thickness*r.rail)]])
                g.stitch(rows)
            for x,y,z in path:
                g.box(x,y+a.d/2,z-thickness*(1-r.rail),a.d,a.d,thickness*(1-2*r.rail))
        rail_sweep(curve,curve[0][2])
        rail_sweep([(x,y,z+b.central.h*r.return_rail) for x,y,z in inner],b.central.h*r.return_rail)

def yuanyingguan_garden(g):
    if g.ruin:return
    a=g.b.tree;r=g.r
    for s in sides():
        for x,y,k in g.model['placements_m']:
            with g.frame(s*abs(x),y):
                with g.pigment('bark'):g.cyl(0,0,0,a.w*r.stem,a.h*k*r.trunk)
                if g.rich:
                    from garden import canopy
                    canopy(g,0,0,a.h*k*(1-r.top),a.w*k*.87,a.d*k*.88,a.h*k*r.top,30 if g.segments>25 else 11,x,1.09)
                else:
                    g.orb(0,0,a.h*k*(1-r.top),a.w*k,a.d*k,a.h*k*r.top)
                    with g.pigment('tips'):g.orb(0,0,a.h*k*(1-r.crown),a.w*k*r.second,a.d*k*r.second,a.h*k*r.crown)
