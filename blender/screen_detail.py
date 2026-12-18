"""Ornaments on Plate 16. Keep the five actual panel solids and all step lines unmodified."""
from math import sin,cos,pi,tau
from solids import sides,lerp,fractions
from ornament import finish,ring,frame,spindle,oval,vase,roundel
from carving import stroke,curl,leaf,bead,rosette
from screen import panels

def ribbons(g):
    b=g.b;d=g.d;r=g.r
    pitch=b.wall.w/g.c.panels
    for i,x,y,angle,a in panels(g):
        with g.frame(x,y,yaw=angle):
            h=a.h;w=a.w;t=w*d.border
            z=b.central.z
            with g.pigment('trim'):
                frame(g,0,0,z+t*.4,w-1.55*t,h-t*1.1,t)
                frame(g,0,-.012*w,z+t*1.78,w-3.77*t,h-3.1*t,t*.5)
                # The upper triangular finial is attached to the panel and the backing wall.
                for s in sides():
                    g.beam((s*w*.392,-.014*w,z+h-.63*t),(0,.015*w,z+h+.232*w),w*.032,w*.026,n=7)
                    g.box(s*(w*.5-.29*t),-.006*w,z+h*.844,t*.83,t*1.22,h*.189)
                rosette(g,0,-t*.053,z+h+.107*w,w*d.roundel*1.38,7)
            if i>0:
                with g.pigment('pier'):
                    top=z+h*.852
                    for s in sides():
                        loop=[(s*w*d.knot*(.67-.74*cos(tau*f)),top+w*.073*sin(tau*f)+w*.096*f)
                              for f in fractions(17 if g.segments>25 else 11)]
                        stroke(g,loop,-w*.006,d.cord*w)
                        path=[(s*w*.14*sin(f*pi*3.46),top-h*.644*f) for f in fractions(19)]
                        stroke(g,path,-w*.011,d.cord*w*.88)
                        for j in range(d.tassels):
                            f=(j+.66)/d.tassels
                            xx=s*w*.14*sin(f*pi*3.46)
                            zz=top-h*.644*f
                            leaf(g,xx,-w*.007,zz,w*d.leaf,s*pi*.224,1.36)
                            ring(g,xx,-w*.011,zz,w*.207,w*.191,d.cord*w*.81,True,n=9)
                        g.beam((0,-w*.008,top-h*.625),(s*.124*w,-w*.007,top-h*.735),w*.021,w*.038,n=6)
                with g.pigment('trim'):
                    for j in range(d.tassels+1):bead(g,0,0,top-h*.637*j/d.tassels,w*.048,n=7)
            else:
                rosette(g,0,0,z+h*.896,w*.127,9)
            with g.pigment('trim'):
                g.box(0,b.base.d*.5,b.base.h*.811,pitch,b.base.d*1.108,b.base.h*.067)
                g.box(0,b.base.d*.5,b.base.h*.963,pitch,b.base.d*1.15,b.base.h*.082)
                if i>0:
                    for s in sides():
                        y0=-b.wall.d*r.joint
                        xx=s*pitch*.5
                        g.cyl(xx,y0,z,t*1.169,b.wall.top-z,n=8)
                        for j in range(4):
                            leaf(g,xx,y0-t*.36,b.wall.top-2.8*t-j*t*2.68,t*1.53/(1+.121*j),0,1.38)
    finish(g)

def parapet(g):
    b=g.b;d=g.d;r=g.r
    w=b.cornice
    pitch=w.w/g.cards['guanshuifa_screen']['model']['counts']['panels']
    for i,x,y,angle,a in panels(g):
        with g.frame(x,y,yaw=angle):
            dz=r.end*i*w.h
            front=-w.d*r.end
            z=w.top+dz
            with g.pigment('trim'):
                for f in [.19,.62,.962]:
                    g.box(0,w.d*(.5-r.end),w.z+(dz+w.h)*f-w.h*.074,pitch,w.d*(1.194+.113*f),w.h*.092)
                for j in range(d.studs):
                    dx=pitch*((j+.5)/d.studs-.5)
                    g.loft(dx,front,[(w.z+w.h*.217,w.h*.112,w.h*.113),
                          (w.z+w.h*.613,w.h*d.pendant*1.396,w.h*d.pendant*1.415)])
                # Garland touches the top slab at its lowest points.
                for s in sides():
                    path=[(s*pitch*f*.478,z+w.h*d.garland*(.516-.58*sin(pi*f))) for f in fractions(13)]
                    stroke(g,path,front+w.d*.087,w.h*d.bead,n=6)
                    for j in range(3):
                        f=(j+.55)/3
                        leaf(g,s*pitch*f*.478,front+w.d*.087,z+w.h*d.garland*(.516-.58*sin(pi*f)),w.h*.116,s*(f-.5)*1.97)
                rosette(g,0,front+w.d*.088,z+w.h*.26,w.h*.197,8)
        # Each garland follows the orientation of its corresponding panel.
    a=b.obelisk
    for s in sides():
        x=s*abs(a.x)
        with g.pigment('trim'):
            for sign in sides():
                g.beam((x+sign*a.w*r.found*.42,a.y-a.d*r.found/2,a.z+a.h*r.foot),
                       (x+sign*a.w*r.taper*.42,a.y-a.d*r.taper/2,a.top),a.w*.034,a.w*.016,n=6)
            g.box(x,a.y,a.z+a.h*(r.foot-.054),a.w*1.118,a.d*1.133,a.h*d.lip*.58)
            g.box(x,a.y,a.z,a.w*1.111,a.d*1.121,a.h*d.lip*.477)
            bead(g,x,a.y,a.top,a.w*d.bead*1.691,n=8)
        for t in (b.inner,b.intermediate,b.peak):
            xx=s*abs(t.x)
            h=t.top-w.top
            for f,c in [(.26,1.221),(.49,1.063),(.731,1.258)]:
                g.box(xx,t.y,w.top+h*f,t.w*c,t.d*c,h*d.lip*.811)
            with g.pigment('trim'):
                g.cyl(xx,t.y,w.top+h*.796,t.w*1.139,h*.043,n=10)
    finish(g)

def rail(g):
    a=g.b.balustrade;d=g.d;r=g.r
    y=a.y
    for s in sides():
        x=s*abs(a.x)
        for j in sides():
            xx=x+j*(1-r.post)*a.w*.5
            with g.pigment('trim'):
                g.box(xx,y+a.d*.5,a.top-a.h*.113,a.w*r.post*1.258,a.d*1.283,a.h*.158)
                vase(g,xx,y+a.d*.5,a.top,a.w*r.post*.96,a.h*.38,n=7)
                bead(g,xx,y+a.d*.5,a.top+a.h*.39,d.ball*a.h*.68,n=7)
                rosette(g,xx,y,a.z+.51*a.h,d.ball*a.h*.932,6)
        with g.pigment('trim'):
            for j in range(d.bays):
                xx=x+(1-2*r.post)*a.w*((j+.5)/d.bays-.5)
                ry=a.h*.23
                ring(g,xx,y+a.d*.221,a.z+a.h*.5,a.w*(1-2*r.post)/d.bays*.736,2*ry,d.width*a.h*.375,True,n=10)
                leaf(g,xx,y+a.d*.22,a.z+a.h*.5,a.h*.133,(-1)**j*.436,1.24)
    finish(g)

def chair_mass(g):
    a=g.b.seat;r=g.r
    p=g.get('guanshuifa_steps').steps.h
    w=a.w;h=a.h
    # Carried seat, curved back plane and tapered hood, in the same envelope as the white model.
    g.cyl(0,a.y,p,w*.91,h*r.bottom*.42,a.d*.94,n=20)
    g.cyl(0,a.y,p+h*r.bottom*.42,w*.762,h*r.bottom*.58,a.d*.82,.816,n=18)
    g.cyl(0,a.y,p+h*r.bottom,w*r.width,h*(r.seat-r.bottom),a.d*.92,1.11,n=22)
    y=a.y+a.d*.429
    for s in sides():
        x=s*w*(r.width-r.side)*.5
        g.cyl(x,y,p,a.w*r.side*.589,h*.961,n=10)
        g.cyl(x,a.y-a.d*.32,p+h*r.seat,w*r.side*.55,h*(r.arm-r.seat),end=.818,n=8)
        g.beam((x,y,p+h*r.arm),(x,a.y-a.d*.32,p+h*r.arm),w*r.side*.268,n=8)
    g.xp([(s*w*r.width*i*.5,p+h*j) for s in sides()
          for i,j in ([(.872,r.seat),(.81,.53),(.991,.694),(.852,.912),(.62,1)] if s<0 else
                      [(.62,1),(.852,.912),(.991,.694),(.81,.53),(.872,r.seat)])],y,a.d*r.side)
    b=g.b.hood
    with g.pigment('warm'):
        g.loft(0,a.y+a.d*(1+r.side)/2-b.d/2,[(p+a.h,b.w,b.d),(p+a.h+(b.top-p-a.h)*.24,b.w*.717,b.d*.775),
                                              (b.top,b.w*r.crest,b.d*r.crest)],n=18,smooth=True)

def chair(g):
    a=g.b.seat;r=g.r;d=g.d
    p=g.get('guanshuifa_steps').steps.h
    w=a.w;h=a.h
    y=a.y+a.d*(.429-r.side*.5)
    b=g.b.hood;cy=a.y+a.d*(1+r.side)*.5-b.d*.5
    t=d.mould*w
    with g.pigment('warm'):
        for f,k in [(r.bottom*.37,.926),(r.bottom,.79),(r.seat,.842)]:
            ring(g,0,a.y,p+h*f,w*k,a.d*(1 if f==r.seat else k),t*.59)
        oval(g,0,a.y,p+h*r.seat,w*.84,a.d,h*.079,14)
        for s in sides():
            x=s*w*(r.width-r.side)*.5
            curl(g,x*.947,a.y-a.d*.318,p+h*r.arm,w*d.scroll*.664,s,.173)
            curl(g,x*.623,y,p+h*.601,w*d.scroll,s,.55)
            # Open S-shaped side returns at the two edges of the back.
            path=[(x+s*w*d.scroll*sin(tau*f),p+h*(.397+.596*f)) for f in fractions(22)]
            stroke(g,path,y+a.d*.05,t*.47,n=6)
            leaf(g,x,y,p+h*.811,d.scroll*w*.487,s*.427,1.789)
            for j in range(3):
                bead(g,x,y+a.d*.034,p+h*(.46+.226*j),t*1.37,n=8)
        roundel(g,0,y-t*.265,p+h*.614,w*.331,d.rays)
        rosette(g,0,y,p+h*.839,w*d.crest*.463,9)
        for j in range(d.fringes):
            angle=pi*(j+.5)/d.fringes
            x=b.w*.499*cos(angle);yy=cy-.493*b.d*sin(angle)
            g.cyl(x,yy,p+h-b.d*.131,w*.013,b.d*.146,end=1.212,n=5)
            bead(g,x,yy,p+h-b.d*.131,w*.016,n=6)
            tube=[(x,yy,p+h),(x*.707,cy-(cy-yy)*.771,lerp(p+h,b.top,.24)),
                  (x*r.crest,cy-(cy-yy)*r.crest,b.top)]
            for start,end in zip(tube,tube[1:]):g.beam(start,end,w*.009,n=5)
        ring(g,0,cy,p+h,b.w,b.d,t*.46)
        g.cyl(0,cy,b.top-t*.3,b.w*.29,t*.95,n=12)
        bead(g,0,cy,b.top+t*.76,t*1.7,n=12)
    finish(g)

def gates(g):
    a=g.b.gate;r=g.r;d=g.d
    w=a.w;t=w*d.mould;y=-a.d*.5;level=a.z+a.h*r.spring
    rx=w*.5*r.opening;rz=a.h*(r.shoulder-r.spring)*r.arch_rise
    for s in sides():
        with g.frame(s*abs(a.x),a.y,yaw=-s*r.yaw_deg):
            with g.pigment('trim'):
                for j in sides():
                    x=j*(1-r.thickness)*w*.5
                    # The stair stops at the threshold. Carry the jamb plinth
                    # down to grade beside it so its top moulding has a return.
                    g.box(x,y*.922,0,w*r.thickness*1.115,a.d*.716,a.z*1.035)
                    g.box(x,y,a.z,w*r.thickness*1.26,a.d*.772,a.h*.067)
                    for k in range(d.rosettes):
                        h=a.z+a.h*(.103+k*.098)
                        rosette(g,x,y-a.d*r.crest*.5-t*.24,h,t*1.289,6)
                        for side in sides():
                            leaf(g,x+side*t*1.78,y-a.d*r.crest*.5,h,t*.895,pi-side*.6)
                    g.box(x,y,a.z*.755,w*r.thickness*1.167,a.d*.743,t*.77)
                    g.box(x,y,level-a.h*.061,w*r.thickness*1.311,a.d*.807,a.h*.073)
                    for k in range(d.flutes):
                        dx=w*r.thickness*((k+.5)/d.flutes-.5)
                        g.cyl(x+dx,y-a.d*r.crest*.5,a.z,t*.795,a.h*r.spring,n=7)
                    g.cyl(j*(rx+t*.893),y,a.z,t*1.867,a.h*r.spring,n=8)
                    curl(g,j*w*.29,y,level+a.h*.084,w*d.rose*.831,j,-pi*.5)
                for j in range(2):
                    path=[((rx+t*(.46+j*1.31))*cos(pi*f),level+(rz+t*(.46+j*1.31))*sin(pi*f)) for f in fractions(g.segments)]
                    stroke(g,path,y,t*.592,n=6)
                rosette(g,0,y-t*.19,level+rz+t*2.82,w*.075,7)
                # A separate pediment, with a framed eye on the pitched surface.
                h=a.z+a.h*r.shoulder
                front=-a.d*.5*(r.start+(1-r.start)*.56)
                g.box(0,0,h-t*.33,w*1.164,a.d*1.281,t*.813)
                roundel(g,0,front,h+(a.top-h)*.423,w*.193,7)
                for side in sides():
                    curl(g,side*w*.212,front+t*.026,h+(a.top-h)*.313,w*.083,-side,.25)
                for k in range(1,8):
                    xx=w*(k/8-.5)
                    leaf(g,xx,-a.d*.5,h-t*2.37,t*1.27,pi,1.367)
                for j in sides():
                    g.beam((j*w*.517,y,h+t*.35),(j*w*.115,-a.d*r.start*.5,a.top-t*.35),t*.76,n=6)
                for j in range(d.shells*2):
                    xx=w*((j+.5)/(2*d.shells)-.5)
                    g.box(xx,-a.d*.547,h-d.cornice*a.h,t*1.64,w*.065,d.cornice*a.h*.54)
    finish(g)

def add(g):
    handlers={'guanshuifa_screen':ribbons,'guanshuifa_top':parapet,
              'guanshuifa_steps':rail,'guanshuifa_throne':chair,'guanshuifa_gates':gates}
    if g.name in handlers:handlers[g.name](g)
