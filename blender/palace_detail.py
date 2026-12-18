"""Plate 14. Work from the original faces and levels. All additions are D-level meshes."""
from math import pi,tau,sin,cos,sqrt
from ornament import finish,vase,ring,frame,spindle,oval,roundel
from carving import leaf,rosette,curl,stroke,bead
from solids import sides,lerp,fractions

def stonework(g):
    b=g.b; d=g.d; a=b.pavement
    w=a.w/d.cols;length=a.d/d.rows
    for i in range(d.cols):
        for j in range(d.rows):
            with g.pigment('steps' if (i+j)%2==0 else 'tiles'):
                g.box(w*(i+.5)-a.w/2,a.y+length*(j+.5),a.h*(1-d.rise*.24),w*(1-d.joint),
                      length*(1-d.joint),a.h*d.rise)
    p=b.podium
    run=p.h*d.run
    for k in range(d.steps):
        with g.pigment('steps'):
            g.box(0,p.y-(d.steps-.5-k)*run,0,p.w*d.width*(1-.024*k),run*1.012,p.h*(k+1)/d.steps)
    for s in sides():
        with g.pigment('trim'):
            g.box(s*p.w*.363,p.y,p.h*d.course,p.w*.268,p.h*.301,p.h*d.course)
    for sign in sides():
        a=b.outer; end=b.platform.y+b.platform.d
        for j in range(8):
            y=lerp(a.y,end,(j+.22)/8)
            x=sign*(a.w/2-a.d*.08)
            g.box(x,y,0,a.d*1.14,a.d*.64,a.h*.948)
            g.box(x,y,a.h*.948,a.d*1.38,a.d,a.h*.074)
    finish(g)

def roof(g,a,x,top,depth,slab,n,bottom=None,centred=False):
    d=g.d
    z=a.z if bottom is None else bottom
    level=lerp(z,a.top,slab)
    y=a.y if centred else a.y+a.d/2
    fw=a.w*top;fd=a.d*depth
    rad=d.rib*min(a.w*.287,a.h)*.76
    with g.pigment('patina'):
        for sign in sides():
            for t in fractions(n):
                g.beam((x+(t-.5)*a.w,y+sign*a.d/2,level),
                    (x+(t-.5)*fw,y+sign*fd/2,a.top),rad,rad*.758,n=5)
            for t in fractions(n//2+2)[1:-1]:
                g.beam((x+sign*a.w/2,y+(t-.5)*a.d,level),
                    (x+sign*fw/2,y+(t-.5)*fd,a.top),rad,rad*.758,n=5)
    with g.pigment('trim'):
        g.box(x,y,z+(level-z)*.07,a.w+2.65*rad,a.d+2.65*rad,(level-z)*.29)
    with g.pigment('roof'):
        g.box(x,y,level-rad*1.51,a.w+rad*2.34,a.d+rad*2.34,rad*1.54)
    if a==g.b.eave:
        with g.pigment('roof'):
            # Rows of small fish-scale laps on the near pitch.
            for j in range(d.courses):
                t=(j+.159)/d.courses
                y0=y-lerp(a.d,fd,t)/2
                z0=lerp(level,a.top,t)
                w=lerp(a.w,fw,t)
                for k in range(n):
                    xx=x+w*((k+.5)/n-.5)
                    g.beam((xx-w*.5/n,y0,z0),(xx,y0-rad*.8,z0-rad),rad*.535,n=5)
                    g.beam((xx,y0-rad*.8,z0-rad),(xx+w*.5/n,y0,z0),rad*.535,n=5)

def light(g,x,y,a,front,main=False):
    # A surface behind a reveal preserves the solid wall and avoids a fictitious interior.
    b=g.b;d=g.d
    aperture=g.r.opening if main else g.r.window_open
    spring=g.r.spring if main else 1-g.r.arch_rise
    width=a.w*aperture;rx=width/2
    depth=a.d if main else 2*a.d*g.r.inset
    t=d.mould*a.w if main else d.reveal*a.w
    base=a.z if main else a.z+a.h*g.r.sill
    level=a.z+spring*a.h
    rz=a.h*(1-spring)*aperture
    path=[(x+rx*cos(pi*f),level+rz*sin(pi*f)) for f in fractions(g.segments)]
    with g.pigment('seat' if main else 'window'):
        g.xp([(x-rx,base),(x+rx,base)]+path,y-.34*t,t)
    if main:
        with g.pigment('bronze'):
            for side in sides():
                left=x+side*width*.245
                for j in range(d.rows):
                    h=(level-base)/d.rows
                    frame(g,left,y-t,base+h*(j+.044),width*.434,h*.92,t*.48)
                    for k in range(d.columns):
                        with g.pigment('metal'):
                            bead(g,left+width*.433*((k+.5)/d.columns-.5),y-.85*t,base+h*(j+.52),t*.314,.87,n=6)
            g.box(x,y-t,base,t*.7,t,level+rz-base)
    else:
        with g.pigment('warm'):
            for i in range(1,d.lattice):
                f=i/d.lattice*2-1
                z=level+rz*sqrt(1-f*f)
                g.box(x+f*rx,y-t,base,t*(.87 if f==0 else .43),t,z-base)
            for j in range(1,d.rails+1):
                g.box(x,y-t*.89,lerp(base,level,j/d.rails),width,t*.78,t*.365)
            for s in sides():
                g.beam((x,y-t,level),(x+s*rx*.684,y-t,level+.743*rz),t*.245,n=5)
    with g.pigment('trim'):
        for s in sides():
            x0=x+s*(rx+t*.75)
            g.cyl(x0,front,base,t*1.92,level-base,n=10)
            g.box(x0,front,level-2*t,t*2.97,t*2.65,t*2.08)
            g.box(x0,front,base,t*3,t*2.58,t*2.18)
        stroke(g,path,front,t*.727)
        upper=[(x+(rx+t*2.52)*cos(pi*f),level+(rz+t*2.44)*sin(pi*f)) for f in fractions(26)]
        stroke(g,upper,front+t*.22,t*.918)
        for s in sides():
            curl(g,x+s*rx*.86,front,level+rz*.68,a.w*.064,s,pi*.53)
        rosette(g,x,front-t*.45,level+rz*1.21,a.w*.105,8)
    if main:
        for s in sides():
            with g.pigment('metal'):
                x0=x+s*width*.091
                oval(g,x0,y-t,base+(level-base)*.49+t*1.03,t*1.41,t*1.44,t*1.43)
                ring(g,x0,y-t*1.4,base+(level-base)*.49,t*1.62,t*2.39,t*.265,True,n=12)

def band(g,x,y,w,depth,z,h,n):
    with g.pigment('trim'):
        for top,k,b in [(.78,.18,.18),(.17,.088,.115)]:
            g.box(x,y+depth*.5,z+h*top,w+h*b,depth+h*b,h*k)
        for i in range(n):
            width=w/n
            g.box(x+w*((i+.5)/n-.5),y-.04*h,z+h*.23,width*.45,h*.238,h*.279)

def facade(g):
    b=g.b;r=g.r;d=g.d
    roof(g,b.ridge,0,r.slim,r.hip,r.eave,d.ribs)
    roof(g,b.eave,0,1-r.half_slope,r.half_slope,r.eave,d.ribs)
    band(g,0,b.centre.y,b.centre.w,b.centre.d,b.centre.top-b.centre.h*r.base,b.centre.h*r.cap,d.dentils)
    a=b.finial
    with g.pigment('warm'):
        for i in range(3):
            t=i*.104
            w=a.w*(1.095-t)
            g.box(0,a.y,a.z+t*a.h,w,a.d*(1.09-t),a.h*.062)
        for s in sides():
            curl(g,s*a.w*.255,a.y-a.d*.286,a.z+a.h*.737,d.finial*a.w*.704,s,pi*.53)
        rosette(g,0,a.y-a.d*.289,a.z+a.h*.699,a.w*.26,d.rosette)
    for s in sides():
        wing=b.wing
        x=s*abs(wing.x)
        roof(g,b.wingCap,s*abs(b.wingCap.x),r.upper,r.upper,r.eave,d.ribs//2)
        band(g,x,wing.y,wing.w,wing.d,wing.top-wing.h*r.cap,wing.h*r.cap,d.dentils//2)
        for m in sides():
            w=wing.w*r.thickness;xx=x+m*(wing.w-w)/2; y=wing.y-w*.5
            top=wing.top-wing.h*r.cap
            with g.pigment('trim'):
                for f in (.048,.11,.94,.98):
                    g.box(xx,wing.y,lerp(wing.z,top,f),w*1.24,w*1.178,w*.21)
                for f in [-.29,0,.29]:g.cyl(xx+f*w,y,wing.z,w*.128,top-wing.z,n=7)
                rosette(g,xx,y-w*.029,top-w*.928,w*.357)
                for j in range(3):
                    leaf(g,xx,y-w*.025,top-w*(1.616+j*.41),w*(.243-.035*j))
        light(g,s*abs(b.window.x),wing.y,b.window,wing.y-2*b.window.d*r.inset)
        light(g,s*abs(b.door.x),b.centre.y,b.door,b.centre.y-2*b.door.d*r.inset)
        a=b.lantern;xx=s*abs(a.x)
        roof(g,b.spire,s*abs(b.spire.x),r.hip,r.hip,r.eave,d.studs,bottom=a.top,centred=True)
        roundel(g,xx,a.y-a.d*.5-a.w*r.inset*.39,a.z+a.h*.51,a.h*d.rose*1.861,d.rosette)
        with g.pigment('trim'):
            for direction in sides():
                g.box(xx+direction*a.w*.441,a.y-a.d*.5,a.z,a.w*.082,a.d*.052,a.h)
            for f in [.09,.913]:
                g.box(xx,a.y,a.z+a.h*f,a.w*1.109,a.d*1.109,a.h*.085)
            for j in range(d.studs):
                x0=xx+a.w*((j+.5)/d.studs-.5)
                g.cyl(x0,a.y-a.d*.526,a.z-a.h*.063,a.w*.043,a.h*.193,n=6)
    finish(g)

def entry(g):
    b=g.b;d=g.d;r=g.r
    a=b.arch
    light(g,0,a.y,a,a.y-a.d,True)
    # Layer the circular mullion over the registered convex disc.
    disc=b.disc
    y=b.portal.y-b.portal.d
    z=disc.z+disc.h*.5
    roundel(g,0,y-disc.d*.412,z,disc.w*.822,d.rays)
    with g.pigment('trim'):
        ring(g,0,y,z,disc.w*1.022,disc.h*1.021,disc.w*.048,True,0,pi)
        h=disc.z-a.top
        for s in sides():
            x=disc.w*.5*s
            g.cyl(x,y,disc.z*.951,d.ring*a.w,z-disc.z*.951,n=9)
            curl(g,x*.747,y,disc.z-h*.092,disc.w*.114,s,pi*.23)
        frame(g,0,y-.012*a.w,disc.z-h*.255,disc.w*.612,h*.438,d.mould*a.w)
    finish(g)

def columns(g):
    a=g.b.column;d=g.d;r=g.r
    z=g.get('yuanyingguan_base').podium.top
    h=a.top-z
    y=a.y-a.d*r.projection
    for s in sides():
        xx=s*abs(a.x)
        width=a.w*r.shaft
        with g.pigment('trim'):
            for j in range(d.flutes):
                t=tau*j/d.flutes
                g.cyl(xx+width*.48*cos(t),y+width*.48*sin(t),z+h*r.foot,a.w*d.mould*1.56,h*(1-r.foot-r.head),n=6)
            for k in range(d.rings):
                f=k/(d.rings-1)
                for hh in [r.foot+.086*f,1-r.head-.076*f]:
                    g.cyl(xx,y,z+h*hh-a.w*d.mould*.74,width*(1.23-.22*f),a.w*d.mould*1.48,n=14)
                    ring(g,xx,y,z+h*hh,width*(1.23-.22*f),width*(1.23-.22*f),a.w*d.mould,n=16)
            for sign in sides():
                curl(g,xx+sign*width*.499,y-a.d*r.collar*.5,a.top-h*r.head*.54,a.w*d.leaf,sign,pi*.5)
            for t in [-1,0,1]:leaf(g,xx+width*.262*t,y-a.d*r.collar*.5,a.top-h*r.head*.73,a.w*d.leaf,0,1.64)
            q=g.b.base
            g.box(s*abs(q.x),q.y+q.d/2,q.top-q.h*d.collar,q.w*1.067,q.d*1.071,q.h*d.collar*1.082)
            rosette(g,s*abs(q.x),q.y,(z+q.top)*.5,q.h*.241)
    finish(g)

def railing(g):
    b=g.b;d=g.d;r=g.r
    for s in (0,-1,1):
        a=b.central if not s else b.flanks
        x=s*abs(a.x)
        for i in range(g.c.bays):
            for j in range(d.bays):
                f=(i+(j+.5)/d.bays)/g.c.bays
                spindle(g,x+(f-.5)*a.w,a.y,a.z+a.h*r.rail*.96,
                    a.h*d.picket,a.h*(1-1.92*r.rail))
        for f in fractions(g.c.bays):
            xx=x+a.w*(f-.5)
            h=a.top+a.h*r.cap
            with g.pigment('trim'):
                vase(g,xx,a.y,h,a.h*d.boss,a.h*d.height,n=7)
                bead(g,xx,a.y,h+a.h*d.height,a.h*d.bead*.71,n=7)
            g.box(xx,a.y,a.z,a.h*d.boss,a.d*1.226,a.h*d.foot)
    for s in sides():
        curve=g.model['stair_curve_m']
        h=curve[0][2]
        for left,right in zip(curve,curve[1:]):
            if abs(left[0]-right[0])+abs(left[1]-right[1])<b.flanks.d:continue
            x,y,z=[(i+j)*.5 for i,j in zip(left,right)]
            spindle(g,s*abs(x),y+b.flanks.d*.5,z-h*(1-r.rail*.8),h*d.picket,h*(1-r.rail*1.6))
    finish(g)

def add(g):
    handlers={'yuanyingguan_base':stonework,'yuanyingguan_facade':facade,
      'yuanyingguan_entry':entry,'yuanyingguan_columns':columns,'yuanyingguan_rail':railing}
    if g.name in handlers:handlers[g.name](g)
