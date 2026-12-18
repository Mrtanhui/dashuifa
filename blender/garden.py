"""Planting is a D-level comparison of grouped silhouettes, never a botanical identification."""
from math import sin,cos,tau,pi
from mathutils import Vector
from solids import sides,fractions,lerp
from ornament import finish, vase, ring, oval, frame

def canopy(g,x,y,z,w,d,h,n,seed,variance=1,tone='leaves',dome=False):
    # Horizontal lobes keep each recorded top and bottom fixed. Colour changes use only
    # the registered palette and are reproducible at either tessellation.
    with g.pigment(tone):
        start=len(g.v)
        g.orb(x,y,z,w,d,h,dome=dome,n=n)
        if not g.rich:return
        amp=g.d.bank*variance
        cx,cy,low=g.pose@Vector((x,y,z))
        for i in range(start,len(g.v)):
            u,v,s=g.v[i]
            t=sin(6.4*u+3.69*s+seed)*cos(9.1*v-2.88*u+seed)
            j=sin(13.2*v-3.9*u+6.68*s)
            a=amp*(.77*t+.32*j)
            # The generator uses translated/rotated local frames.
            f=max(0,min(1,(s-low)/h))
            g.v[i]=(cx+(u-cx)*(1+a),cy+(v-cy)*(1+a),s+h*f*(1-f)*amp*(.5*j+.24*t))
            if t>.45:g.palette[i]='tips'
            elif t<-.42:g.palette[i]='hedge'

def crown(g,x,y,z,w,h,seed,clumps,shade):
    canopy(g,x,y,z-h*.52,w*.93,w*.86,h*.91,22 if g.segments>25 else 8,seed,1.35,shade)
    for i in range(clumps):
        theta=tau*i/clumps+seed
        k=.322+.077*sin(i*3.3+seed)
        s=.428+.074*cos(3.6*i+seed)
        canopy(g,x+k*w*cos(theta),y+k*w*sin(theta),z+h*(.193*sin(i*2.45+seed)-s*.53),
               s*w,s*w*.91,h*s,16 if g.segments>25 else 6,i+seed,1.48,'hedge' if i%4==1 else shade)
    canopy(g,x,y,z+h*.064,w*.63,w*.64,h*.493,18 if g.segments>25 else 7,seed+4,1.4,shade)

def grove(g,x,y,h,w,seed):
    # A tapering trunk, bifurcating branches and overlapping, irregular canopy masses.
    z=h*.64
    dx=.091*w*sin(seed)
    with g.pigment('bark'):
        # The palace terrace is elevated. Trees outside its walls start at site grade.
        grade=-g.model['origin_xyz_yaw_deg'][2]
        g.cyl(x,y,grade,w*.073,h*.299-grade,end=.724,n=8)
        g.beam((x,y,h*.29),(x+dx,y,z),w*.028,w*.013,n=6)
        for j in range(3):
            t=j*tau/3+seed
            g.beam((x+dx*.3,y,h*.391),(x+w*.341*cos(t),y+w*.341*sin(t),z+h*.072),w*.018,w*.009,n=6)
    crown(g,x+dx,y,z,w,.66*h,seed,g.d.cluster,'leaves')

def backgrounds(g):
    w=g.b.wall if g.plate!=14 else g.get('yuanyingguan_base').outer
    d=g.d
    for sign in sides():
        for j in range(d.far_count):
            f=(j+.39)/d.far_count
            seed=j*3.897+sign*.896
            if g.plate==15:
                x=w.w*(.166+.316*f)
                y=w.y-w.d*5.87+sin(seed)*w.d
                h=w.h+d.far_height*w.h*(.684+.34*sin(seed*.72))
                width=w.w*.055*(.98+.24*cos(seed*1.7))
            elif g.plate==14:
                x=w.w*(.61+.11*sin(seed))
                y=w.y+g.b.tree.h*(.63+f*4.3)
                h=g.b.tree.h*d.far_height*(.926+.158*cos(seed*.6))
                width=g.b.tree.w*(1.49+.28*sin(seed))
            else:
                x=w.w*(.06+.42*f)
                y=w.y+w.d*(5.2+1.55*sin(seed))
                h=w.top+d.far_height*w.h*(.397+.227*cos(seed*.61))
                width=w.w*.084
            grove(g,sign*x,y,h,width,seed)
    finish(g,'.backdrop')

def layering(g,a):
    for s in sides():
        x=s*abs(a.x)
        bands=g.model['layers_h_h_width']
        for i,(top,bottom,width) in enumerate(bands):
            y=a.y;w=a.w*width;h=a.h*(top-bottom);z=a.h*bottom
            for j in range(g.d.blades):
                t=tau*j/g.d.blades+.7*i
                k=.366+.049*cos(i+j)
                canopy(g,x+w*k*cos(t),y+w*k*sin(t),z+h*(.044+.093*sin(t*4.)),w*.296,w*.314,h*.483,
                    12 if g.segments>25 else 5,j,1.32,'leaves',True)
            with g.pigment('bark'):
                for j in range(3):
                    t=tau*j/3+i
                    g.beam((x,y,z-h*.165),(x+w*.311*cos(t),y+w*.311*sin(t),z+h*.167),
                             a.w*g.r.stem*.299,a.w*g.r.stem*.112,n=6)

def front(g):
    r=g.r;d=g.d;b=g.b
    layering(g,b.tree)
    a=b.bank;u=b.urn
    for s in sides():
        x=s*abs(a.x)
        for j,(dx,dz,k) in enumerate(g.model['profile']):
            crown(g,x+dx*a.w,a.y-a.d*k*.22,max(0,(dz-k)*a.h)+a.h*k*.53,
                  a.w*k*.934,k*a.h*.906,j+s,5,'leaves')
        for tx,ty,k in g.model['placements_m']:
            with g.frame(s*abs(tx),ty):
                w=u.w*k*r.pot;h=u.h*k*r.urn
                g.box(0,0,h*.898,w*1.16,w*1.16,h*.16)
                g.box(0,0,0,w*1.11,w*1.11,h*.211)
                with g.pigment('trim'):
                    for t in [-1,1]:g.box(w*.376*t,-w*.507,h*.19,w*.091,w*.117,h*.677)
                    vase(g,0,0,h,w*1.15,h*.79)
                for j in range(3):
                    canopy(g,0,0,h+h*(.46+.51*j),w*(1.292-j*.222),w*(1.248-j*.194),h*.638,11 if g.segments>25 else 7,j,1.06,'hedge')
    # Paths and wall trim use the registered smoothed axes.
    for walk,nx,ny in [(b.walk,1,d.panels),(b.crosswalk,2*d.panels,2)]:
        for i in range(nx):
            for j in range(ny):
                with g.pigment('steps' if (i+j)%2 else 'court'):
                    g.box(walk.w*((i+.5)/nx-.5),walk.y+walk.d*(j+.5)/ny,walk.h*.87,
                          walk.w/nx*.953,walk.d/ny*.932,walk.h*.48)
    w=b.wall
    for s in sides():
        run=w.w*r.side_run;x=s*w.w*.5
        for h in (.15,.79,.977):
            g.box(x,w.y-run*.5,h*w.h,w.d*1.128,run,w.h*.043)
        for j in range(d.flutes):
            g.box(x,w.y-run*(j+.33)/d.flutes,0,w.d*1.243,w.d*.461,w.h*1.045)
            with g.pigment('pier'):
                g.box(x,w.y-run*(j+.33)/d.flutes,w.h*.936,w.d*1.306,w.d*.504,w.h*.089)
    finish(g)
    backgrounds(g)

def court(g):
    a=g.b.tree
    for s in sides():
        for j,(x,y,k) in enumerate(g.model['placements_m']):
            w=a.w*k;h=a.h*k
            crown(g,s*abs(x),y,h*.631,w,h*.674,j*4+s,g.d.cluster,'leaves')
            with g.pigment('bark'):
                for i in range(4):
                    angle=i*pi*.5+j
                    g.beam((s*abs(x),y,h*.264),(s*abs(x)+w*.341*cos(angle),y+w*.341*sin(angle),h*.61),
                         w*g.d.branch,w*g.d.branch*.32,n=7)
    finish(g)
    backgrounds(g)

def terrace(g):
    d=g.d;r=g.r;b=g.b
    layering(g,b.tree)
    step=g.get('guanshuifa_steps')
    for s in sides():
        x=s*abs(b.hedge.x);a=b.hedge
        canopy(g,x,a.y+a.d*.5,a.top-a.w*.24,a.w*1.023,a.d*1.012,a.w*.37,18 if g.segments>25 else 10,s,.441,'hedge')
        with g.pigment('bark'):
            for j in range(d.lines+1):g.cyl(x+a.w*(j/d.lines-.5),a.y,0,a.w*.024,a.top*.22,n=6)
        # The two planters are referenced to the outer corners of the viewing platform.
        u=step.balustrade
        size=u.w*d.pot
        x=s*(abs(u.x)+u.w*.54);y=u.y-size*.37
        h=size*.768
        g.box(x,y,0,size,size,h*.46)
        g.box(x,y,h*.46,size*.823,size*.823,h*.384)
        g.box(x,y,h*.844,size*.988,size*.988,h*.156)
        vase(g,x,y,h,size*.761,h*.89)
        crown(g,x,y,h*2.22,size*.808,h*1.11,s,5,'leaves')
        # Rounded, shallow inlays. Keep horizontal width independent of the
        # height of the paving so the lower face stays above the site plane.
        def strip(x1,y1,x2,y2,half_width):
            length=((x2-x1)**2+(y2-y1)**2)**.5
            nx=(y1-y2)/length;ny=(x2-x1)/length
            rows=[]
            for x0,y0 in ((x1,y1),(x2,y2)):
                rows.append([g.vertex(x0+nx*half_width*cos(tau*k/8),
                                      y0+ny*half_width*cos(tau*k/8),
                                      b.walk.h*(d.inlay_centre+d.inlay_depth*sin(tau*k/8))) for k in range(8)])
            g.stitch(rows,smooth=True)
        # A continuous thin edging follows the two sides of the hand-marked walk.
        for j in [0,1]:
            path=[(s*abs(pair[j][0]),pair[j][1]) for pair in g.model['walk_curve_m']]
            for (x1,y1),(x2,y2) in zip(path,path[1:]):
                strip(x1,y1,x2,y2,b.walk.h*d.inlay_width)
        path=g.model['walk_curve_m']
        for j in range(d.divisions):
            q=j*(len(path)-1)/d.divisions;idx=int(q)
            (x1,y1),(x2,y2)=[(s*abs(lerp(a[0],k[0],q-idx)),lerp(a[1],k[1],q-idx)) for a,k in zip(path[idx],path[idx+1])]
            strip(x1,y1,x2,y2,b.walk.h*d.cross_width)
    w=b.walk
    with g.pigment('steps'):
        for j in range(d.lines):
            g.box(0,w.y+w.d*(j+.5)/d.lines,w.h*.91,w.w*(1-d.edge*2),w.d*.946/d.lines,w.h*.525)
    finish(g)
    backgrounds(g)

def add(g):
    if g.name.endswith('_garden'):
        {15:front,14:court,16:terrace}[g.plate](g)
