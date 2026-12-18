"""Exterior silhouettes of the bronze group. Keep head and antler contacts shared with the water."""
from math import sin, cos, pi
from solids import sides
from carving import curl

def ball(g,x,y,z,w,d,h,n=7):
    g.orb(x,y,z-h/2,w,d,h,n=n*2 if g.segments>25 else n)

def tube(g,path,r0,r1):
    for i,(a,b) in enumerate(zip(path,path[1:])):
        step=(r1-r0)/(len(path)-1)
        g.beam(a,b,r0+i*step,r0+(i+1)*step,n=9 if g.segments>25 else 6)

def detail(g):
    g.stamp('.figure',level='D',inferred_relief=True,primary_source_override=g.model['detail']['source'])

def deer(g):
    a,p=g.b.body,g.b.plinth
    d,r=g.d,g.r
    h,w,l=a.h,a.w,a.d
    z=p.top
    with g.pigment('pier'):g.cyl(0,p.y,0,p.w,p.h,p.d)
    # The shoulders and hindquarters overlap the barrel. A slightly flexed, alert stance.
    with g.frame(y=p.y,z=z):
        ball(g,0,0,h*(r.chest+r.height/2),w*r.barrel,l*.98,h*r.height,14)
        for t in sides():
            ball(g,0,t*l*r.heel,h*.588,w*(r.barrel+t*.044),l*.5,h*.402,11)
        front=-l*r.front
        tube(g,[(0,-l*.16,h*.55),(0,front+l*.05,h*.78),(0,front,h*.874)],w*d.chest*.82,w*r.neck*.48)
        ball(g,0,front,h*.876,w*r.head,l*.35,h*(1-r.brow),13)
        for s in sides():
            for t in sides():
                x=s*w*r.leg_gap
                y=t*l*r.heel
                step=(s*t)*l*.047
                tube(g,[(x*.82,y,h*.588),(x,y-t*l*.073,h*.398),(x,y+t*l*.098+step,h*.257),
                        (x,y+step,h*d.hoof*.95),(x,y+step*.9,h*.027)],w*r.legs*.56,w*d.joint*.42)
                ball(g,x,y+t*l*.098+step,h*.257,w*d.joint*1.72,w*d.joint*1.83,w*d.joint*1.64)
                ball(g,x,y+step*.9-l*.018,h*d.hoof*.5,w*d.hoof*1.53,l*d.hoof*1.66,h*d.hoof)
    g.stamp()
    with g.frame(y=p.y,z=z):
        g.beam((0,front-l*.079,h*.87),(0,front-l*.206,h*.813),w*d.jaw*.55,w*d.jaw*.33)
        with g.pigment('dark'):
            ball(g,0,front-l*.203,h*.824,w*.206,l*.083,h*.08,9)
        for s in sides():
            g.beam((s*w*.108,front+.08*w,h*.904),(s*w*.336,front+.16*w,h*1.006),w*d.ear*.47,w*d.ear*.07)
            with g.pigment('dark'):
                ball(g,s*w*.144,front-l*.103,h*.906,w*d.eye*1.6,w*d.eye*1.7,w*d.eye*1.42,8)
        g.beam((0,l*.375,h*.643),(0,l*.535,h*.638),d.tail*w*.41,d.tail*w*.08)
        with g.pigment('metal'):
            g.cyl(0,front+l*.059,h*.74,w*.326,h*d.collar,n=14)
    detail(g)

def hounds(g):
    a=g.b.body;d=g.d;r=g.r
    w,b,h=a.w,a.d,a.h
    p=g.get('dashuifa_pool').pool
    water=g.model['water']['ratios']
    floor=p.h*g.cards['dashuifa_pool']['model']['ratios']['water']
    def each():
        for s in sides():
            for index,(x,y,angle) in enumerate(g.model['placements_m']):
                with g.frame(s*abs(x),y,floor,angle if s<0 else 180-angle):
                    yield (index-2)/2
    for stride in each():
        ball(g,-w*.037,0,h*.591,w*r.span,b*.75,h*r.body,9)
        ball(g,w*d.shoulder,0,h*.601,w*.289,b*.912,h*.496,8)
        ball(g,-w*d.rump,0,h*.591,w*.229,b*.852,h*.401,8)
        g.beam((w*d.shoulder,0,h*.63),(w*r.snout,0,h*.788),b*.381,b*.308)
        ball(g,w*r.snout,0,h*.826,w*.219,b*.675,h*r.neck,9)
        for s in sides():
            for end in sides():
                x=w*(d.shoulder if end>0 else -d.rump)
                y=s*b*.219
                step=stride*s*end*w*d.stride
                elbow=x-w*.068*end
                knee=x+w*.046*end+step
                foot=x+step-w*.03
                tube(g,[(x,y,h*.58),(elbow,y,h*.393),(knee,y,h*.206),(foot,y,h*.048)],h*.077,h*.027)
                ball(g,foot+h*.048,y,h*d.paw,w*d.paw*1.8,b*.205,h*d.paw*2,6)
    g.stamp()
    for stride in each():
        nose=w*(r.snout+water['muzzle']); level=h*water['jaw']
        g.beam((w*r.snout,0,h*.814),(nose,0,level),b*.236,b*.142)
        with g.pigment('dark'):
            ball(g,nose,0,level+.018*h,b*.153,b*.29,h*.11,7)
            for s in sides():
                ball(g,w*(r.snout+.068),s*b*.238,h*.865,h*d.eye*1.68,h*d.eye*1.8,h*d.eye*1.68,6)
        for s in sides():
            g.beam((w*.253,s*b*.201,h*.918),(w*.19,s*b*.339,h*.723),h*d.ear*.732,h*d.ear*.422)
        with g.pigment('metal'):
            g.beam((w*.213,0,h*.695),(w*.213+w*d.collar,0,h*(.695+d.collar)),b*.369,b*.362,n=10)
        tube(g,[(-w*.263,0,h*.651),(-w*.366,-b*.03,h*.744),
                (-w*(.26+d.tail*.74),-.14*b,h*(.882+stride*.117)),
                (-w*(.26+d.tail),-.13*b,h*(.823+stride*.137))],b*.107,b*.024)
    detail(g)

def lion(g):
    a=g.b.head; d=g.d
    y=a.y-a.d*g.r.offset
    w,h,b=a.w,a.h,a.d
    with g.pigment('metal'),g.frame(y=y,z=a.z):
        for j in range(d.mane):
            t=2*pi*j/d.mane
            ball(g,w*.444*cos(t),-b*.066,h*(.486+.467*sin(t)),w*d.lobe*1.59,b*.53,h*d.lobe*1.72,9)
        for s in sides():
            ball(g,s*w*.369,-b*.1,h*.87,w*d.ear,b*.34,h*d.ear)
            ball(g,s*w*.171,-b*.427,h*.4,w*d.muzzle,b*.268,h*.29,10)
            g.beam((s*w*.054,-b*.432,h*.646),(s*w*.285,-b*.376,h*.721),w*.082,w*.056)
            with g.pigment('dark'):ball(g,s*w*.161,-b*.461,h*.581,w*d.eye*1.4,b*d.eye*1.5,h*d.eye*1.2)
        with g.pigment('dark'):
            ball(g,0,-b*.509,h*.492,w*.226,b*.172,h*.125,10)
            ball(g,0,-b*.51,h*.322,w*.225,b*.147,h*.145,9)
        ball(g,0,-b*.477,h*.226,w*d.chin,b*.246,h*.131,8)
    detail(g)
