"""Relief on the exterior. Kept separate from all evidence-supported envelopes."""
from math import pi, tau, sin, cos, hypot, atan2
from types import SimpleNamespace as NS
from solids import fractions, lerp, sides

def stroke(g,path,y,r,scale=None,n=None):
    # Swept elliptical moulding, with a smooth ridge and an embedded back.
    rows=[]
    n=n or (8 if g.segments>25 else 5)
    for i,(x,z) in enumerate(path):
        u,v=path[max(0,i-1)]
        a,b=path[min(len(path)-1,i+1)]
        dz=b-v;dx=a-u;length=hypot(dx,dz)
        rr=r*(scale(i/(len(path)-1)) if scale else 1)
        angle=atan2(dz,dx)
        rows.append([g.vertex(x-rr*sin(angle)*cos(tau*j/n),y+rr*sin(tau*j/n),
                     z+rr*cos(angle)*cos(tau*j/n)) for j in range(n)])
    g.stitch(rows,smooth=True)

def bead(g,x,y,z,r,depth=1,n=None):
    g.orb(x,y,z-r,2*r,2*r*depth,2*r,n=n or (12 if g.segments>25 else 7))

def curl(g,x,y,z,r,sign=1,turn=0):
    # Volutes narrow towards the eye of the scroll.
    path=[]
    for t in fractions(32 if g.segments>25 else 16):
        ang=t*tau*1.31+turn
        k=r*(1-.883*t)
        path.append((x+sign*k*cos(ang),z+k*sin(ang)))
    stroke(g,path,y,r*.132,lambda t:1.06-.50*t)
    bead(g,x,y,z,r*.128)

def leaf(g,x,y,z,r,angle=0,elongate=1):
    # A lancet with a central arris, genuinely faceted in depth.
    def xyz(u,v,d):
        return g.vertex(x+r*(u*cos(angle)-v*sin(angle)*elongate),y-r*d,z+r*(u*sin(angle)+v*cos(angle)*elongate))
    outline=[(-.05,-.98),(-.40,-.51),(-.45,.1),(-.29,.58),(0,1),(.29,.58),(.45,.1),(.40,-.51),(.05,-.98)]
    loop=[xyz(a,b,-.14) for a,b in outline]
    mid=xyz(0,-.1,.46)
    g.face(loop[::-1])
    for j,k in enumerate(loop):g.face([loop[j-1],k,mid],True)

def rosette(g,x,y,z,r,n=7):
    for j in range(n):
        t=j*tau/n
        leaf(g,x-r*.52*sin(t),y,z+r*.52*cos(t),r*.48,t)
    bead(g,x,y,z,r*.264)

def arch(g,d):
    a=g.b.arch;r=g.r
    z=a.z+r.spring*a.h
    rx=a.w*r.brow/2;rz=a.top-z
    rad=a.w*d.bead
    y=a.y
    for j,k in enumerate(d.ribs):
        path=[(rx*k*cos(t*pi),z+rz*k*sin(t*pi)) for t in fractions(g.segments)]
        stroke(g,path,y-rad*.05,rad*(1.18 if j in (0,2) else .62))
    for i in range(d.bead_count):
        t=pi*(i+.5)/d.bead_count
        bead(g,rx*.91*cos(t),y,z+rz*.91*sin(t),rad*.72)
    for s in sides():
        cx=s*rx*.723
        curl(g,cx,y-rad*.31,z+rz*.173,d.volute*a.w*.93,s,.63)
        # Upright rebates and impost ledges following the engraved edges.
        h=z-a.z
        for offset in (.51,.91):
            x=s*rx*offset
            g.cyl(x,y,a.z+h*r.foot*1.2,rad*1.35,h*(1-r.foot*1.2)-a.h*r.cap,n=10)
        for j,k in enumerate((.16,.22,.25)):
            w=rx*(1-r.opening)
            g.box(cx,y,a.z+h*k,w*(1.17-j*.08),rad*(3-j*.42),rad*.74)
        leaf(g,cx,y,z-h*.21,a.w*d.fascia*1.48,pi,1.89)
        for j in range(4):
            bead(g,cx,y,z-h*(.30+.052*j),rad*(1.36-j*.20))
    # Keystone and dropped acanthus element between the crown and the head.
    rosette(g,0,y,a.top-rz*.23,a.w*d.fascia*2.05,8)
    leaf(g,0,y,a.top-rz*.45,rad*2.71,pi)
    for s in sides():curl(g,s*rx*.153,y,a.top-rz*.354,rad*2.8,-s,-.44)

def crown(g,d):
    a=g.b.crown; r=g.r
    y=a.y+a.d*r.seat
    w=a.w;h=a.h
    rad=w*d.bead
    z=a.z+.675*h
    for i in range(d.blades):
        t=(i/(d.blades-1)-.5)*1.72
        length=h*(.293-.05*abs(t))
        leaf(g,-.505*length*sin(t),y,z+.505*length*cos(t),w*d.leaf*.73,t,length/(2*w*d.leaf*.73))
        bead(g,-length*.906*sin(t),y,z+.906*length*cos(t),rad*.9)
    rosette(g,0,y-rad*.19,z,rad*3.65)
    for s in sides():
        curl(g,s*w*.181,y,a.z+h*.46,w*d.scroll,s,1.68)
        stroke(g,[(s*w*j,a.z+h*k) for j,k in [(.073,.751),(.195,.652),(.286,.592),(.343,.468),(.312,.356),(.166,.232)]],y,rad*.87)
    leaf(g,0,y,a.z+h*.35,w*d.leaf*1.47,pi,1.26)
    p=g.b.pinnacles
    for s in sides():
        x=s*abs(p.x)
        yy=p.y+p.d*(1-r.foot)/2
        for sign in sides():
            stroke(g,[(x+sign*p.w*q,p.z+p.h*t) for q,t in [(.13,.177),(.267,.242),(.29,.334),(.18,.525),(.14,.63),(.244,.81)]],
                   yy+p.d*.079,p.w*.052)
        bead(g,x,yy+p.d*.128,p.z+p.h*.39,p.w*.104)

def wings(g,d):
    a=g.b.pier;r=g.r
    z=a.z+a.h*r.foot
    top=a.top-a.h*r.cap
    b=a.w*d.bead
    w=a.w*r.shaft
    for s in sides():
        x=s*abs(a.x)
        y=a.y
        for k in sides():
            for j in (1,.79):
                g.cyl(x+k*w*d.frame*j/2,y,z,b*(1.76 if j==1 else 1.10),top-z,n=8)
        for i in range(d.folds):
            t=(i-(d.folds-1)/2)/d.folds
            leaf(g,x+t*w,y-a.d*r.front/2,top+a.h*.026,b*1.4,pi,1.6)
        for j,t in enumerate([.02,.48,.76,.95]):
            g.box(x,y-a.d*r.front*.52,top+t*a.h*r.cap,a.w*r.top*(.92+.04*(j%2)),b*(2.8+j*.35),b*.78)
        rosette(g,x,y,top-(top-z)*.174,w*d.stud*1.23,6)
        for j in range(4):
            zz=top-(top-z)*(.34+j*.133)
            leaf(g,x,y,zz,w*d.stud*(1.05-j*.081),pi)
            for u in sides():
                leaf(g,x+u*b*1.43,y,zz+b*1.23,b*1.92,u*(pi-.8))
        # Canonical plinth shell, seen both sides of the centreline.
        rosette(g,x,y-a.d*r.front/2,a.z+a.h*.211,a.w*.227,8)
        for u in sides():curl(g,x+a.w*.326*u,y-a.d*r.front/2,a.z+a.h*.18,a.w*.141,u,pi/2)

        if g.rich:
            # Plate 15. Swags and urns sit on the transverse wall, separate
            # from both the measured edge of the arch and the original pier.
            wall=g.b.connector
            xx=s*abs(wall.x); y0=wall.y+wall.d*r.front
            width=wall.w;h=wall.h
            with g.pigment('trim'):
                for m in (.19,.81):
                    g.box(xx,y0,wall.z+h*m,width*1.05,b*2.04,b*.91)
                for j in range(2):
                    path=[(xx+width*.49*cos(pi*t),wall.top-h*(.067+.087*j+.486*sin(pi*t))) for t in fractions(g.segments//2)]
                    stroke(g,path,y0,b*(1.04-.246*j))
                for j in range(d.fringe):
                    t=(j+.5)*pi/d.fringe
                    x1=xx+width*.493*cos(t)
                    z1=wall.top-h*(.248+.47*sin(t))
                    leaf(g,x1,y0,z1,b*1.64,t+pi/2,1.74)
                rosette(g,xx,y0,wall.top-h*.287,width*.165,7)
                # The engraved small finials either side of the central arch.
                from ornament import vase
                size=width*.552
                vase(g,xx,wall.y+wall.d*.52,wall.top,size,size*1.244)
                g.cyl(xx,wall.y+wall.d*.52,wall.top+size*1.216,size*.926,b*.9,end=.474,n=10)
                bead(g,xx,wall.y+wall.d*.52,wall.top+size*1.313,size*.124)
            side=g.b.wing
            end=abs(side.x)+side.w*.5
            def xy(u,v):return (s*(end-side.w*u),side.z+side.h*v)
            for t in (.042,r.thickness-.046):
                stroke(g,[xy(u,v+t) for u,v in g.model['profile']],side.y,b*.931)
            for (u,v),(uu,vv) in zip(g.model['profile'],g.model['profile'][1:]):
                for t in (.24,.76):
                    q0=lerp(u,uu,t);z0=lerp(v,vv,t)+r.thickness*.5
                    x0,z1=xy(q0,z0)
                    leaf(g,x0,side.y,z1,b*2.31,s*atan2(vv-v,uu-u),1.27)
            x0,z1=xy(.72,.893)
            curl(g,x0,side.y,z1,side.h*d.sweep,-s,pi*.816)
            # A fine line of shadow under the main foot and a split fan.
            y0=y-a.d*r.front*.5
            for k in (.032,.299,.361):g.box(x,y0,a.z+a.h*k,a.w*1.052,b*2.67,b*1.072)
            for j in range(9):
                t=(j-4)*.344
                x0=x+a.w*.415*sin(t)
                z1=a.z+a.h*(.22-.162*cos(t))
                leaf(g,x0,y0,z1,b*2.34,t,1.55)
                bead(g,x0,y0,z1-b*.85,b*.78,n=6)

def towers(g,d):
    a,b=g.b.tower,g.b.base
    r=g.r
    h=(a.h*(1-r.summit)-b.h)/g.c.tiers
    border=b.w*d.bead
    for s in sides():
        x=s*abs(a.x)
        for yaw in (0,90,180,270):
            with g.frame(x,a.y,yaw=yaw):
                y=-b.w*r.foot/2
                w=b.w*d.frame
                base=b.h*r.toe
                tall=b.h*(1-r.cap-r.toe)
                # Side panels are closed convex reliefs. No ducts are modelled.
                for u in sides():
                    g.box(u*w/2,y,base+tall*.1,border*1.39,border*2.74,tall*.8)
                for t in (.1,.87):
                    g.box(0,y,base+tall*t,w,border*2.74,border*1.38)
                rosette(g,0,y,base+tall*.502,w*.245,8)
                for t in sides():
                    curl(g,t*w*.326,y,base+tall*.49,w*.125,t,.84)
                for j in range(g.c.tiers):
                    z=b.h+j*h
                    lower=a.w*lerp(r.start,r.end,j/g.c.tiers)
                    upper=a.w*lerp(r.start,r.end,(j+1)/g.c.tiers)
                    relief=min(upper*d.relief,h*.067)
                    # Inward batter is matched by tapered bands, not a floating plaque.
                    for u in sides():
                        path=[(u*lower*.435,z+h*.04),(u*upper*.435,z+h*(1-r.slab))]
                        g.xp([(x+dx,y0) for dx,k in [(-relief,0),(relief,0),(relief,1),(-relief,1)]
                              for x,y0 in [path[k]]],-upper/2,(lower-upper)+relief)
                    g.box(0,-upper*r.lip/2,z+h*(1-r.slab),upper*r.lip*.965,relief,h*r.slab*.43)
                    mid=z+h*(1-r.slab)*.535
                    depth=-(upper+lower)*.25
                    leaf(g,0,depth,mid,min(h*.285,upper*d.shell),0,1.12)
                    # Bead-and-reel pattern under the projecting slabs.
                    for ix in range(5 if g.segments>=40 else 3):
                        count=5 if g.segments>=40 else 3
                        pos=(ix/(count-1)-.5)*upper*.681
                        bead(g,pos,-upper*r.lip/2,z+h*(1-r.slab*.53),min(h*.055,upper*.048),n=8 if count==5 else 6)
        # Short meridians on the finial remain within the tip height.
        z=a.h*(1-r.summit*.5)
        for i in range(d.apex_spokes):
            t=tau*i/d.apex_spokes
            radius=a.w*r.end*.448
            bead(g,x+radius*cos(t),a.y+radius*sin(t),z,a.w*r.end*.098)

def add(g):
    spec=g.model['detail']
    method={'dashuifa_arch':arch,'dashuifa_crown':crown,'dashuifa_wings':wings,'dashuifa_towers':towers}.get(g.name)
    if method is None:return
    method(g,NS(**spec['ratios']))
    g.stamp('.relief',level='D',primary_source_override=spec['source'],inferred_relief=True)
