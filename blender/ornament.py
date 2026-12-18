"""Small surface elements share the contact plane and proportions of their host."""
from math import sin,cos,pi,tau
from solids import sides, fractions, lerp
from carving import stroke, curl, rosette, leaf, bead

def finish(g,tag='.ornament'):
    spec=g.model['detail']
    g.stamp(tag,level='D',inferred_relief=True,primary_source_override=spec['source'])

def ring(g,x,y,z,w,d,r,vertical=False,turn=0,span=tau,n=None):
    n=n or (32 if g.segments>25 else 17)
    m=8 if g.segments>25 else 5
    closed=abs(span-tau)<1e-6
    rows=[]
    for i in range(n if closed else n+1):
        t=turn+span*i/n
        row=[]
        for j in range(m):
            a=tau*j/m
            u=(w*.5+r*cos(a))*cos(t)
            v=(d*.5+r*cos(a))*sin(t)
            h=r*sin(a)
            row.append(g.vertex(x+u,y+(h if vertical else v),z+(v if vertical else h)))
        rows.append(row)
    g.stitch(rows,loops=closed,smooth=True)

def frame(g,x,y,z,w,h,t):
    for s in sides():
        g.box(x+s*(w-t)*.5,y,z,t,t*1.22,h)
        g.box(x,y,z+(s+1)*.5*(h-t),w-t*1.72,t*1.33,t)

def vase(g,x,y,z,w,h,n=9):
    sections=[(0,.81),(.13,.81),(.18,.46),(.28,.45),(.58,1),(.74,.91),(.88,.56),(.92,.82),(1,.84)]
    g.loft(x,y,[(z+h*v,w*u,w*u) for v,u in sections],n*2 if g.segments>25 else n,True)

def spindle(g,x,y,z,w,h,n=6):
    sections=[(0,.94),(.12,.94),(.14,.63),(.32,.96),(.41,1),(.76,.46),(.81,.77),(.89,.62),(.9,.94),(1,.94)]
    g.loft(x,y,[(z+h*v,w*u,w*u) for v,u in sections],n*2 if g.segments>25 else n,True)

def oval(g,x,y,z,w,d,h,n=8):
    g.orb(x,y,z-h/2,w,d,h,n=n*2 if g.segments>25 else n)

def roundel(g,x,y,z,diam,bands=8):
    a=diam
    with g.pigment('window'):
        oval(g,x,y,z,a,a*.149,a,14)
    with g.pigment('trim'):
        ring(g,x,y-a*.031,z,a*.988,a*.988,a*.058,True)
        ring(g,x,y-a*.061,z,a*.734,a*.734,a*.021,True)
    with g.pigment('warm'):
        rosette(g,x,y-a*.078,z,a*.291,bands)
        for j in range(bands):
            u,v=cos(tau*j/bands),sin(tau*j/bands)
            g.beam((x+.19*a*u,y-a*.069,z+.19*a*v),(x+.49*a*u,y-a*.036,z+.49*a*v),a*.014,n=5)

def basins(g):
    a=g.b.bowls;d=g.d
    h=a.h/g.c.trays
    for i in range(g.c.trays):
        k=lerp(1,g.r.start,i/(g.c.trays-1))
        y=a.y-a.d*k*g.r.projection;z=a.z+h*i
        with g.pigment('trim'):ring(g,0,y,z+h*.905,a.w*k,a.d*k,d.rim*h)
        for j in range(d.petals):
            angle=pi*(j+.5)/d.petals
            x=.5*a.w*k*cos(angle);v=-.5*a.d*k*sin(angle)
            g.beam((x*.73,y+v*.73,z+h*.095),(x,y+v,z+h*.83),h*d.bead*.6,h*d.bead*1.46,n=6)

def pool(g,sidepool=False):
    a=g.b.pool;r=g.r;d=g.d
    if sidepool:
        anchor=g.get('dashuifa_towers').tower
        profiles=[]
        for s in sides():
            xy=[]
            for i in range(2*g.segments):
                t=tau*i/(2*g.segments)
                scale=1+s*r.diagonal*sin(2*t)+r.amplitude*cos(g.c.lobes*(t+s*r.tilt_deg*pi/180))
                xy.append((a.w*r.radius_x*scale*cos(t),a.d*r.radius_y*scale*sin(t)))
            profiles.append((s*abs(anchor.x),xy))
    else:
        p=g.model['profile']
        xy=[(s*u*a.w*.5,-v*a.d) for s in (1,-1) for u,v in (p[:-1] if s==1 else p[:0:-1])]
        profiles=[(0,xy)]
    for x,xy in profiles:
        with g.pigment('trim'):
            g.ring(x,a.y,[(u*.998,v*.998) for u,v in xy],a.h*(1-d.ledge*.6),a.h*d.ledge,1-r.rim*.244)
        # A narrow edge on the outside face, clear of the inner ring and of all outlets.
        with g.pigment('pier'):
            g.ring(x,a.y,[(u*1.0015,v*1.0015) for u,v in xy],a.h*d.band,a.h*d.ledge,1-r.rim*.205)
        with g.pigment('stone'):
            for i in range(d.panels):
                t=i*len(xy)/d.panels;j=int(t);v=t-j
                u,y=[lerp(k,l,v) for k,l in zip(xy[j],xy[(j+1)%len(xy)])]
                g.cyl(x+u,a.y+y,a.h*(d.band+d.ledge),a.h*d.seam*1.7,
                      a.h*(1-d.band-2*d.ledge),n=6)

def fountain_detail(g):
    if g.name=='dashuifa_basins':basins(g)
    elif g.name=='dashuifa_side_pools':pool(g,True)
    elif g.name=='dashuifa_pool':pool(g)
    else:return
    finish(g)
