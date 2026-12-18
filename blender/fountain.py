"""Plate 15. Only the exterior masses. No services, interiors, jets or carving."""
from math import sin, cos, pi, tau, radians
from solids import sides, centred_profile, fractions, layered_tree, lerp

def arch_remnant(g):
    # The earlier image and the present stone band have different proportions.
    # Work in the same site coordinates, using photo ratios for the exposed outline.
    b,r,m=g.b,g.r,g.remnant()
    face=b.arch.y
    d=b.arch.d
    pier=(m.shaft-m.gap)/2
    step=(m.spring-m.sill)*r.ruin_lip
    for side in sides():
        x=side*(m.gap+pier)/2
        g.box(x,face+b.socle.d/2,0,pier,b.socle.d,m.sill)
        g.box(x,face+d/2,m.sill,pier*(1-r.trim),d,m.spring-step-m.sill)
        g.box(x,face+d/2,m.sill,pier,d*(1+r.trim),g.remnant('dashuifa_wings').join-m.sill)
        g.box(x,face+d/2,m.spring-step,pier,d*(1+r.trim),step)
    half=radians(r.head_gap_deg)/2
    for lo,hi in [(0,pi/2-half),(pi/2+half,pi)]:
        g.arc(0,face+d/2,m.spring,m.head/2,m.height-m.spring,m.gap/m.head,d,lo,hi)

def dashuifa_arch(g):
    if g.ruin:return arch_remnant(g)
    a,gnd,bk=g.b.arch,g.b.socle,g.b.backing
    r=g.r; z=a.z; spring=z+r.spring*a.h
    gap=r.opening*a.w
    width=(a.w-gap)/2
    for s in sides():
        x=s*(gap+width)/2
        g.box(x,a.y+a.d/2,z,width,a.d,spring-z)
        g.box(x,a.y+a.d/2,z,width*(1+r.trim),a.d*(1+r.trim),a.h*r.foot)
        g.box(x,a.y+a.d/2,spring-a.h*r.cap,width*(1+r.trim),a.d*(1+r.trim),a.h*r.cap)
    g.arc(0,a.y+a.d/2,spring,a.w*r.brow/2,a.top-spring,r.opening,a.d)
    g.box(0,gnd.y+gnd.d/2,0,gnd.w,gnd.d,gnd.h)
    g.box(0,bk.y+a.d*r.reveal+bk.d/2,bk.z,bk.w,bk.d,bk.h)

def wings_remnant(g):
    b,r,m=g.b,g.r,g.remnant()
    arch=g.remnant('dashuifa_arch')
    for side in sides():
        start=arch.shaft/2
        end=b.envelope.w/2
        y=b.pier.y
        a=b.pier
        cx=abs(a.x)
        top=m.left if side<0 else m.right
        # The lower bed, partial left shaft and right shaft share the same footing.
        g.box(side*(end+start)/2,y+b.foundation.d/2,0,end-start,b.foundation.d,arch.sill)
        g.box(side*cx,y+a.d/2,arch.sill,a.w*r.shaft,a.d,top*(1-r.cap if side>0 else 1)-arch.sill)
        g.box(side*cx,y+a.d/2,arch.sill,a.w,a.d*(1+r.front),m.right*r.ruin_foot)
        if side>0:
            g.box(side*cx,y+a.d/2,top*(1-r.cap),a.w*r.top,a.d*(1+r.front),top*r.cap)
        g.box(side*(cx+start)/2,y+b.connector.d/2,arch.sill,cx-start,b.connector.d,m.join-arch.sill)
        a=b.wing
        w=end-cx
        t=(m.curl-arch.sill)/(max(z for x,z in g.model['profile'])+r.thickness)
        lower=[(side*(end-u*w),arch.sill+z*t) for u,z in g.model['profile']]
        upper=[(x,z+t*r.thickness) for x,z in lower]
        g.xp(lower+upper[::-1],a.y+a.d/2,a.d)
        g.box(side*(end-w*r.landing/2),a.y+a.d/2,arch.sill,w*r.landing,a.d,t*r.end_radius)
        x,z=lower[-1]
        g.orb(x,a.y+a.d/2,z-t*r.end_radius,w*r.end_radius*2,a.d,t*r.end_radius*2)

def dashuifa_wings(g):
    if g.ruin:return wings_remnant(g)
    b=g.b; r=g.r
    for s in sides():
        a=b.foundation
        g.box(s*abs(a.x),a.y+a.d*(0.5+r.front),0,a.w,a.d,a.h)
        a=b.pier; cx=s*abs(a.x); cy=a.y+a.d/2
        g.box(cx,cy,a.z,a.w*r.shaft,a.d,a.h-a.h*r.cap)
        g.box(cx,cy,a.z,a.w,a.d*(1+r.front),a.h*(r.foot-r.step))
        g.box(cx,cy,a.z+a.h*(r.foot-r.step),a.w*r.top,a.d*(1+r.front),a.h*r.step)
        g.box(cx,cy,a.top-a.h*r.cap,a.w*r.top,a.d*(1+r.front),a.h*r.cap)
        a=b.connector
        g.box(s*abs(a.x),a.y+a.d*(0.5+r.front),a.z,a.w,a.d,a.h)
        a=b.wing
        x0=abs(a.x)+a.w/2
        lower=[(s*(x0-x*a.w),a.z+z*a.h) for x,z in g.model['profile']]
        upper=[(x,z+a.h*r.thickness) for x,z in lower]
        g.xp(lower+upper[::-1],a.y+a.d/2,a.d)
        x,z=lower[-1]
        g.orb(x,a.y+a.d/2,z-a.h*r.end_radius,a.w*r.end_radius*2,a.d,a.w*r.end_radius*2)
        g.box(s*abs(a.x),a.y+a.d*(0.5+r.front),0,a.w,a.d,a.z)
        support=lower+[(lower[-1][0],a.z),(lower[0][0],a.z)]
        g.xp(support,a.y+a.d*(1-r.front)/2+a.d*r.front,a.d*(1-r.front))

def dashuifa_crown(g):
    if g.ruin:return
    a=g.b.crown;r=g.r
    centred_profile(g,0,a.y+a.d*(0.5+r.seat),a.z,a.w,a.d,a.h,g.model['profile'])
    a=g.b.pinnacles
    for s in sides():
        x=s*abs(a.x); y=a.y+a.d/2
        g.box(x,y,a.z,a.w,a.d,a.h*r.seat)
        g.loft(x,y,[(a.z+a.h*t,a.w*f,a.d*f) for t,f in [(r.seat,r.foot),(r.bulb,r.neck),(r.top,r.cap)]])
        g.orb(x,y,a.z+a.h*r.bead,a.w*r.foot,a.d*r.foot,a.h*(1-r.bead))

def dashuifa_lion(g):
    if g.ruin:return
    a=g.b.head; r=g.r
    g.orb(0,a.y-a.d*r.offset,a.z,a.w,a.d,a.h)

def dashuifa_basins(g):
    if g.ruin:return
    a=g.b.bowls;r=g.r
    n=g.c.trays; dz=a.h/n
    for i in range(n):
        q=lerp(1,r.start,i/(n-1))
        w=a.w*q; d=a.d*q
        g.cyl(0,a.y-d*r.projection,a.z+dz*i,w*(1-r.drop),dz*(1-r.step),d*(1-r.drop),1/(1-r.drop))
        g.cyl(0,a.y-d*r.projection,a.z+dz*(i+1-r.step),w,dz*r.step,d)

def dashuifa_pool(g):
    a=g.b.pool;r=g.r
    # Open pool in plan, with concave front and a simple stepped rim.
    profile=g.model['profile']
    xy=[(s*u*a.w/2,v*a.d) for s in (1,-1) for u,v in (profile[:-1] if s==1 else profile[:0:-1])]
    xy=[(x,-y) for x,y in xy]
    if g.ruin:
        n=len(xy); gap=max(1,round(n*r.broken_phase))
        for start,end in [(0,gap),(gap+1,n//2),(n//2+gap,n-gap),(n-gap+1,n)]:
            if end-start>1:g.ring(0,a.y,xy[start:end],0,a.h*(1-r.lip),1-r.rim,False)
        return
    g.ring(0,a.y,xy,0,a.h*(1-r.lip),1-r.rim)
    g.ring(0,a.y,xy,a.h*(1-r.lip),a.h*r.lip,1-2*r.rim)
    with g.pigment('basin'):g.ring(0,a.y,[(x*(1-r.rim),y*(1-r.rim)) for x,y in xy],0,a.h*r.water)

def dashuifa_side_pools(g):
    a=g.b.pool;r=g.r
    anchor=g.get('dashuifa_towers').tower
    n=g.segments*2
    for s in sides():
        x=s*abs(anchor.x)
        xy=[]
        for i in range(n):
            t=tau*i/n
            oval=1+s*r.diagonal*sin(2*t)
            scale=oval+r.amplitude*cos(g.c.lobes*(t+s*radians(r.tilt_deg)))
            xy.append((a.w*r.radius_x*scale*cos(t),a.d*r.radius_y*scale*sin(t)))
        if g.ruin:
            gap=round(n*r.remnant)
            # Only an outline stands for a documented pool, no conjectural rubble.
            for start in (0,n//2):
                g.ring(x,a.y,xy[start:start+gap],0,a.h*r.water,1-r.rim,False)
            continue
        g.ring(x,a.y,xy,0,a.h*(1-r.lip),1-r.rim)
        g.ring(x,a.y,xy,a.h*(1-r.lip),a.h*r.lip,1-r.rim)
        with g.pigment('basin'):g.ring(x,a.y,[(u*(1-r.rim),v*(1-r.rim)) for u,v in xy],0,a.h*r.water)

def dashuifa_towers(g):
    if g.ruin:return
    a,b=g.b.tower,g.b.base;r=g.r
    n=g.c.tiers
    for s in sides():
        x=s*abs(a.x);y=a.y
        g.box(x,y,0,b.w,b.d,b.h*r.toe)
        g.box(x,y,b.h*r.toe,b.w*r.foot,b.d*r.foot,b.h*(1-r.toe-r.cap))
        g.box(x,y,b.h*(1-r.cap),b.w,b.d,b.h*r.cap)
        h=(a.h*(1-r.summit)-b.h)/n
        for j in range(n):
            z=b.h+j*h
            w=a.w*lerp(r.start,r.end,j/n)
            top=a.w*lerp(r.start,r.end,(j+1)/n)
            g.loft(x,y,[(z,w,w),(z+h*(1-r.slab),top,top)])
            g.box(x,y,z+h*(1-r.slab),top*r.lip,top*r.lip,h*r.slab)
        g.orb(x,y,a.h*(1-r.summit),a.w*r.end,a.d*r.end,a.h*r.summit)
        g.stamp('.west' if s<0 else '.east',tier_count=n)

def dashuifa_outlets(g):
    if g.ruin:return
    a=g.b.tip; p=g.get('dashuifa_side_pools').pool
    axis=g.get('dashuifa_towers').tower
    r=g.r
    pool=g.cards['dashuifa_side_pools']['model']['ratios']
    assert g.i.inner+g.i.outer==g.c.per_tower
    for s in sides():
        x=s*abs(axis.x)
        for number,radius,height in [(g.i.inner,r.inner_radius,a.h*r.high),(g.i.outer,r.outer_radius,a.h)]:
            for j in range(number):
                t=tau*j/number
                # Closed marker solids, no bore or nozzle works.
                radial=radius*(1+s*pool['diagonal']*sin(2*t))
                g.cyl(x+cos(t)*p.w*radial,p.y+sin(t)*p.d*radial,p.h*pool['water'],
                      a.w,height,n=max(8,g.segments//2))
        g.stamp('.west' if s<0 else '.east',level='D',per_tower=g.c.per_tower,
                inner=g.i.inner,outer=g.i.outer,conflict='jets',count_level='C')

def dashuifa_deer(g):
    if g.ruin:return
    a,p=g.b.body,g.b.plinth;r=g.r
    with g.pigment('pier'):g.cyl(0,p.y,0,p.w,p.h,p.d)
    z=p.top; h=a.h
    g.orb(0,p.y,z+h*r.chest,a.w*r.barrel,a.d,h*r.height)
    g.cyl(0,p.y-a.d*r.front,z+h*r.rise,a.w*r.neck,h*r.height)
    g.orb(0,p.y-a.d*r.front,z+h*r.brow,a.w*r.head,a.w*r.head,h*(1-r.brow))
    for side in sides():
        for end in sides():g.cyl(side*a.w*r.leg_gap,p.y+end*a.d*r.heel,z,a.w*r.legs,h*r.rise)

def dashuifa_hounds(g):
    if g.ruin:return
    a=g.b.body; r=g.r
    p=g.get('dashuifa_pool').pool
    floor=p.h*g.cards['dashuifa_pool']['model']['ratios']['water']
    assert len(g.model['placements_m'])==g.c.per_side
    for s in sides():
        for x,y,angle in g.model['placements_m']:
            with g.frame(s*abs(x),y,floor,angle if s<0 else 180-angle):
                g.orb(0,0,a.h*r.leg,a.w*r.span,a.d,a.h*r.body)
                g.orb(a.w*r.snout,0,a.h*(1-r.neck),a.w*r.head,a.d,a.h*r.neck)
                for t in sides():g.box(t*a.w*r.heel,0,0,a.w*r.foot,a.d*r.span,a.h*(r.leg+r.rise))

def dashuifa_garden(g):
    if g.ruin:return
    b=g.b; r=g.r
    layered_tree(g,b.tree)
    for segment in [b.crosswalk,b.walk]:
        with g.pigment('gravel'):g.box(0,segment.y+segment.d/2,0,segment.w,segment.d,segment.h)
    a=b.bank; v=b.urn; w=b.wall
    for s in sides():
        x=s*abs(a.x)
        for dx,dz,k in g.model['profile']:
            with g.pigment('leaves' if dx<0 else 'hedge'):g.orb(x+dx*a.w,a.y, max(0,(dz-k)*a.h),a.w*k,a.d*k,k*a.h)
        with g.pigment('bed'):g.orb(x,a.y,0,a.w,a.d,a.h*r.urn,dome=True)
        for tx,ty,scale in g.model['placements_m']:
            with g.frame(s*abs(tx),ty):
                g.box(0,0,0,v.w*scale*r.pot,v.d*scale*r.pot,v.h*scale*r.urn)
                with g.pigment('tips'):g.orb(0,0,v.h*scale*r.urn,v.w*scale*r.pot,v.d*scale*r.pot,v.h*scale*(1-r.urn))
        width=w.w*(1-r.wall_gap)/2
        wx=s*(w.w-width)/2
        g.box(wx,w.y,0,width,w.d,w.h*(1-r.wall_lip))
        g.box(wx,w.y,w.h*(1-r.wall_lip),width,w.d*(1+r.wall_lip),w.h*r.wall_lip)
        run=w.w*r.side_run
        g.box(s*w.w/2,w.y-run/2,0,w.d,run,w.h)
        # Low parterre envelopes supply the two horizontal axes without pavement detail.
        with g.pigment('bed'):g.zp([(s*abs(u),v) for u,v in g.model['bed_m']],0,w.h*r.edge)
