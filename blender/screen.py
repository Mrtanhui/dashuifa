"""Plate 16, looking south. All numbers in artwork space are pulled from evidence cards."""
from math import sin, cos, pi, radians
from solids import sides, fractions, lerp, wall_arch, layered_tree

def panels(g):
    m=g.cards['guanshuifa_screen']['model']
    b=g.get('guanshuifa_screen')
    centre=b.central
    for i,(px,depth,angle) in enumerate(m['profile']):
        for s in ([1] if i==0 else sides()):
            a=b.central if not i else b.small
            span=m['boxes']['central']['pick_px']
            x=s*px*centre.w/(span[1]-span[0])
            yield i,x,-depth*centre.d,-s*angle,a

def existing_screen(g):
    b,r,m=g.b,g.r,g.remnant()
    level=g.get('guanshuifa_steps').apron.h
    z=level+m.plinth
    base=level+m.plinth*r.plinth_fraction
    profile=g.model['profile']
    full=m.end+m.endWidth/2
    # A single continuous bottom course under the separate present-day stones.
    line=[(0,0),(m.near,-profile[1][1]*b.central.d),
          (m.far,-profile[2][1]*b.central.d),(full,-profile[2][1]*b.central.d)]
    front=[(-x,y) for x,y in line[:0:-1]]+line
    g.zp(front+[(x,y+b.base.d) for x,y in front[::-1]],0,base)
    for i,(x,y) in enumerate(line[:-1]):
        for sign in (sides() if i else [1]):
            w,h,d=(b.central.w,b.central.h,b.central.d) if not i else (m.sideW,m.sideH,b.small.d)
            with g.frame(sign*x,y,yaw=-sign*profile[i][2]):
                g.box(0,b.base.d/2,base,w*r.pad_to_panel,b.base.d,z-base)
                g.box(0,d/2,z,w,d,h)
    for side in sides():
        g.box(side*m.end,line[-1][1]+b.end.d/2,base,m.endWidth,b.end.d,level+m.endRise-base)

def guanshuifa_screen(g):
    if g.ruin:return existing_screen(g)
    b=g.b;r=g.r
    centre=b.central
    pitch=b.wall.w/g.c.panels
    for i,x,y,angle,a in panels(g):
        with g.frame(x,y,yaw=angle):
            d=b.base.d
            g.box(0,d/2,0,pitch,d,b.base.h)
            g.box(0,d/2,b.base.h,pitch*(1-r.joint),d,centre.z-b.base.h)
            g.box(0,a.d/2,centre.z,a.w,a.d,a.h)
            if not g.ruin:
                g.box(0,b.wall.d/2+a.d*r.relief,b.wall.z,pitch*(1+r.joint),b.wall.d,b.wall.h)
                if x!=0:
                    for s in sides():
                        g.box(s*pitch/2,b.wall.d/2-b.wall.d*r.joint,centre.z,pitch*r.post/2,b.wall.d,b.wall.top-centre.z)
    assert g.c.panels==2*len(g.model['profile'])-1
    end=b.end
    for s in sides():
        x=s*(b.base.w-end.w)/2
        y=-g.model['profile'][-1][1]*centre.d
        dz=end.h
        g.box(x,y,0,end.w,end.d,end.z)
        g.box(x,y,end.z,end.w,end.d,dz)

def guanshuifa_top(g):
    b=g.b;r=g.r; sc=g.get('guanshuifa_screen')
    ob=b.obelisk
    for s in sides():
        if g.ruin and s>0: continue
        x=s*(g.remnant("guanshuifa_screen").end+g.remnant().marker if g.ruin else abs(ob.x))
        g.box(x,ob.y,0,ob.w,ob.d,ob.z)
        g.box(x,ob.y,ob.z,ob.w,ob.d,ob.h*r.foot)
        g.loft(x,ob.y,[(ob.z+ob.h*r.foot,ob.w*r.found,ob.d*r.found),
                 (ob.top,ob.w*r.taper,ob.d*r.taper)])
    g.stamp('.markers',level='A' if g.ruin else 'B',
            primary_source_override='src_0014' if g.ruin else 'src_0003')
    if g.ruin:return
    c=b.cornice
    pitch=c.w/g.cards['guanshuifa_screen']['model']['counts']['panels']
    for i,x,y,angle,a in panels(g):
        with g.frame(x,y,yaw=angle):
            step=r.end*i*c.h
            g.box(0,c.d*(0.5-r.end),c.z,pitch,c.d,c.h*(1-r.cap)+step)
            g.box(0,c.d*(0.5-r.end),c.top+step-c.h*r.cap,pitch,c.d*(1+r.end),c.h*r.cap)
    for s in sides():
        for i,t in enumerate((b.inner,b.intermediate,b.peak)):
            x=s*abs(t.x)
            h=t.top-c.top
            g.box(x,t.y,c.top,t.w,t.d,h*r.rise)
            g.orb(x,t.y,c.top+h*r.rise,t.w,t.d,h*(1-r.rise))

def guanshuifa_steps(g):
    a=g.b.steps; b=g.b.apron; r=g.r
    n=g.i.risers
    # Keep tops continuous between stairs and dais.
    depth=a.d
    g.box(0,b.y+b.d/2,0,b.w,b.d,b.h)
    # Broad front cone with side returns and a convex central lobe.
    for j in range(n):
        q=j/n
        w=lerp(a.w,a.w*r.top,q)
        front=a.y+q*depth*r.run
        back=a.y+depth
        outline=[(w*(t-0.5),front+r.wave*depth*(1-cos((t-0.5)*pi))) for t in fractions(g.segments)]
        g.zp(outline+[(w/2,back),(-w/2,back)],a.h*q,a.h/n)
    if not g.ruin:
        bar=g.b.balustrade
        for s in sides():
            x=s*abs(bar.x)
            g.box(x,bar.y+bar.d/2,bar.top-bar.h*r.ledge,bar.w,bar.d,bar.h*r.ledge)
            g.box(x,bar.y+bar.d/2,bar.z,bar.w,bar.d,bar.h*r.ledge)
            for j in sides():
                g.box(x+j*bar.w*(1-r.post)/2,bar.y+bar.d/2,bar.z+bar.h*r.ledge,bar.w*r.post,bar.d,bar.h*(1-2*r.ledge))
            g.box(x,bar.y+bar.d/2,bar.z+bar.h*r.ledge,bar.w*(1-2*r.post),bar.d*r.infill,bar.h*(1-2*r.ledge))

def guanshuifa_throne(g):
    if g.ruin:return
    if g.rich:
        from screen_detail import chair_mass
        return chair_mass(g)
    a=g.b.seat;r=g.r
    z=g.get('guanshuifa_steps').steps.h
    g.box(0,a.y,z,a.w,a.d,a.h*r.bottom)
    g.box(0,a.y,z+a.h*r.bottom,a.w*r.width,a.d,a.h*(r.seat-r.bottom))
    g.box(0,a.y+a.d/2,z,a.w*r.width,a.d*r.side,a.h)
    for s in sides():
        g.box(s*a.w*(r.width-r.side)/2,a.y,z+a.h*r.seat,a.w*r.side,a.d,a.h*(r.arm-r.seat))
    h=g.b.hood
    with g.pigment('metal'):g.loft(0,a.y+a.d*(1+r.side)/2-h.d/2,[(z+a.h,h.w,h.d),(h.top,h.w*r.crest,h.d*r.crest)])

def guanshuifa_gates(g):
    if g.ruin:return
    a=g.b.gate; r=g.r
    for s in sides():
        # Share the lower tread line with the path. The upper nosing meets the gate.
        row=g.b.stair
        seam=g.cards['guanshuifa_garden']['model']['walk_curve_m'][0]
        start=[(s*abs(x),y) for x,y in seam]
        yaw=radians(-s*r.yaw_deg)
        end=[(s*(abs(a.x)+j*row.w*cos(yaw)/2)+sin(yaw)*a.d/2,
              a.y+s*j*row.w*sin(yaw)/2-cos(yaw)*a.d/2) for j in sides()]
        def at(t):
            return [(lerp(x,u,t),lerp(y,v,t)) for (x,y),(u,v) in zip(start,end)]
        count=g.i.risers
        for j in range(count):
            g.zp(at(j/count)+at((j+1)/count)[::-1],0,row.h*(j+1)/count)
        with g.frame(s*abs(a.x),a.y,yaw=-s*r.yaw_deg):
            g.box(0,0,0,a.w,a.d,a.z)
            wall_arch(g,0,0,a.z,a.w,a.d,a.h*r.shoulder,r.opening,r.spring/r.shoulder,inner_rise=r.arch_rise)
            h=a.z+a.h*r.shoulder
            g.box(0,0,h-a.h*r.cap,a.w*(1+r.inset),a.d*(1+r.inset),a.h*r.cap)
            with g.pigment('roof'):g.loft(0,0,[(h,a.w,a.d),(a.top,a.w*r.crest,a.d*r.start)])
            for j in sides():
                g.box(j*(1-r.thickness)*a.w/2,-a.d/2,a.z,r.thickness*a.w,a.d*r.crest,r.spring*a.h)

def guanshuifa_garden(g):
    if g.ruin:return
    b=g.b;r=g.r
    layered_tree(g,b.tree)
    a=b.hedge; w=b.wall
    with g.pigment('gravel'):g.box(0,b.walk.y+b.walk.d/2,0,b.walk.w,b.walk.d,b.walk.h)
    for s in sides():
        curve=g.model['walk_curve_m']
        outline=[(s*abs(i[0][0]),i[0][1]) for i in curve]+[(s*abs(i[1][0]),i[1][1]) for i in curve[::-1]]
        with g.pigment('gravel'):g.zp(outline,0,b.walk.h)
        with g.pigment('hedge'):g.box(s*abs(a.x),a.y+a.d/2,0,a.w,a.d,a.top)
        
    g.box(0,w.y,w.z,w.w,w.d,w.h*(1-r.wall_lip))
    g.box(0,w.y,0,w.w,w.d,w.z)
    g.box(0,w.y,w.top-w.h*r.wall_lip,w.w,w.d*(1+r.wall_lip),w.h*r.wall_lip)
