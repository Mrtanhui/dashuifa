"""Derive the visible water effect from the same exterior contact points as Blender."""
from math import cos,sin,tau,pi,sqrt,radians
from types import SimpleNamespace as NS
from solids import dimensions, sides, lerp

def antlers(g):
    d=NS(**g.model['water']['ratios'])
    a=g.b.body;p=g.b.plinth
    w=a.w
    for side in sides():
        def point(x,y,z):
            return (side*w*x,p.y-a.d*g.r.front+w*y,p.top+a.h*(d.height+z))
        joints=[point(d.root,0,0)]
        for i in range(d.each):
            f=(i+1)/d.each
            branch=point(lerp(d.root,d.width,f),f*f*d.rise,d.rise*(.23+f*.77))
            tip=point(lerp(d.root,d.width,f),f*f*d.rise-d.root,d.rise*(.63+f*(1.33-.27*f)))
            g.beam(joints[-1],branch,w*d.beam*(1-.27*f),w*d.beam*(1-.31*f))
            g.beam(branch,tip,w*d.beam*.76,w*d.tips)
            g.orb(branch[0],branch[1],branch[2]-w*d.beam,w*d.beam*2,w*d.beam*2,w*d.beam*2,n=8)
            joints.append(branch)
            yield side,i,tip

def outlets(g,side):
    a=g.b.tip;p=g.get('dashuifa_side_pools').pool
    x=side*abs(g.get('dashuifa_towers').tower.x)
    r=g.r; pool=g.cards['dashuifa_side_pools']['model']['ratios']
    assert g.i.inner+g.i.outer==g.c.per_tower
    for is_inner,number,radius,height in [(True,g.i.inner,r.inner_radius,a.h*r.high),(False,g.i.outer,r.outer_radius,a.h)]:
        for j in range(number):
            t=tau*j/number
            radial=radius*(1+side*pool['diagonal']*sin(2*t))
            yield (x+cos(t)*p.w*radial,p.y+sin(t)*p.d*radial,p.h*pool['water']),height,is_inner,t

def generate(cards,points):
    m={k[9:]:v['model'] for k,v in cards.items() if k.startswith('dashuifa_')}
    # Origins are registered together, GLB coordinates use X, Z, -Y.
    origin=m['pool']['origin_xyz_yaw_deg']
    assert all(v['origin_xyz_yaw_deg']==origin for v in m.values()) and origin[3]==0
    def xyz(p):return [round(v,6) for v in [p[0]+origin[0],p[2]+origin[2],-p[1]-origin[1]]]
    def box(id):return dimensions(m[id])
    def r(id):return NS(**m[id]['ratios'])
    def wet(id):return m[id]['water']['ratios']
    def surface(id):return box(id).pool.h*r(id).water
    def height(id):return surface(id)+box(id).pool.h*wet(id)['skin']
    streams=[]
    gravity=9.80665
    def stream(name,a,b,head,radius,hit=False):
        # Head is measured above the higher endpoint. The time follows a ballistic arc.
        h=max(a[2],b[2])+head
        duration=sum(sqrt(2*(h-v[2])/gravity) for v in (a,b))
        assert duration>0 and radius>0
        streams.append(dict(id='dashuifa_'+name,start=xyz(a),end=xyz(b),
                            seconds=round(duration,6),radius=round(radius,6),splash=hit))
    sp='side_pools'
    def side():
        d=wet('outlets');t=box('towers').tower;pool=box(sp).pool
        for sign,(c,sidepoints) in zip(sides(),points['outlets']):
            assert c==sign and len(sidepoints)==m['outlets']['counts']['per_tower']
            cx=sign*abs(t.x)
            for (x,y,z),h,inner,theta in sidepoints:
                lift=d['inner_lift' if inner else 'outer_lift']*(1+d['variation']*cos(theta*4))
                stream('outlets',(x,y,z+h),(lerp(x,cx,d['return']),lerp(y,pool.y,d['return']),height(sp)),
                     lift*t.h,box('outlets').tip.w*d['stream'],True)
            s=wet('towers')
            for j in range(s['branches']):
                theta=tau*j/s['branches']; f=s['inner'] if j%2 else 1
                radius=s['throw']*t.w*f
                stream('towers',(cx,t.y,t.top),(cx+radius*cos(theta),t.y+radius*sin(theta),height(sp)),
                         t.h*s['peak']*f,t.w*s['stream'],True)
    side()
    def centre():
        a=box('basins').bowls;v=r('basins')
        n=m['basins']['counts']['trays'];d=wet('basins')
        lion=box('lion').head;q=wet('lion')
        mouth=(0,lion.y-lion.d*(r('lion').offset+q['extension']),lion.z+lion.h*q['drop'])
        stream('lion',mouth,(0,a.y-a.d*v.start*q['landing'],a.top),q['lift']*lion.h,lion.w*q['stream'])
        for k in range(n):
            cutoff=lerp(1,v.start,k/(n-1))
            z=a.z+a.h*(k+1)/n
            w=a.w*cutoff;depth=a.d*cutoff
            for j in range(d['curtain']):
                theta=(j/(d['curtain']-1)-.5)*pi*d['mouth']
                x=w*.5*sin(theta)*d['rim']
                y=a.y-depth*(v.projection+.5*cos(theta)*d['rim'])
                end=(x*(1+d['spread']),y-depth*d['spread'],z-a.h/n if k else height('pool'))
                stream('basins',(x,y,z),end,a.h/n*d['tilt'],a.w*d['stream']*(1+.18*cos(theta)),not k)
        b=box('deer').body;p=box('deer').plinth;u=wet('deer')
        assert len(points['deer'])==2*u['each']
        for sign,j,tip in points['deer']:
            theta=radians(u['yaw_deg']*(2*j/(u['each']-1)-1))
            end=(sign*b.w*u['throw']*cos(theta),p.y+b.w*u['throw']*sin(theta),height('pool'))
            stream('deer',tip,end,b.h*u['height'],b.w*u['stream'],True)
        a=box('hounds').body;q=wet('hounds')
        for s in sides():
            for x,y,ang in m['hounds']['placements_m']:
                theta=radians(ang if s<0 else 180-ang)
                dx=a.w*(r('hounds').snout+q['muzzle'])
                mouth=(s*abs(x)+cos(theta)*dx,y+sin(theta)*dx,surface('pool')+a.h*q['jaw'])
                landing=(s*b.w*q['contact'],p.y,p.top+b.h*q['height'])
                stream('hounds',mouth,landing,q['lift']*b.h,q['stream']*a.w)
    centre()
    counts={k:sum(s['id']=='dashuifa_'+k for s in streams) for k in ('outlets','towers','lion','basins','deer','hounds')}
    assert counts['outlets']==88 and counts['deer']==8 and counts['hounds']==10
    return dict(evidence_level='D',plate=15,coordinates='glTF metres',gravity=gravity,streams=streams,counts=counts,
                surfaces=[dict(id='dashuifa_'+i,base=round(surface(i),6),y=round(height(i),6)) for i in ('pool',sp)])

