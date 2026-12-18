"""Build the calibration reference handles from the audited physical and map observations."""
from pathlib import Path
from math import hypot, sin, cos, radians, sqrt, dist
import json

ROOT=Path(__file__).resolve().parents[2]
CAL=ROOT/'data/calibration'
def get(name):
    return json.loads((CAL/(name+'.json')).read_text())
def put(name,data):
    (CAL/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')

def delta_m(a,b):
    # WGS84 radii of curvature at midpoint, local tangent plane over ~62 m.
    lat=radians((a[0]+b[0])/2)
    e2=0.0066943799901413165
    w=sqrt(1-e2*sin(lat)**2)
    return (radians(b[1]-a[1])*6378137*cos(lat)/w,
            radians(b[0]-a[0])*6378137*(1-e2)/w**3)
def length(a,b):
    return hypot(*delta_m(a,b))
def assess():
    src=get('survey')
    obs=get('picks')
    site=src['site_points']
    n,m,s=[site['ll'][i] for i in ('yuanyingguan','dashuifa','guanshuifa')]
    g=site['rounding_deg']
    margin=2*(length(m,[m[0]+g,m[1]+g])+site['placement_test_m'])
    plan=src['site_drawing']
    span=dist(*plan['reference_centres'])
    axis=length(n,s)
    px=2*plan['read_px']
    map_scale=axis/span
    ruler_scale=100/dist(*plan['bar100'])
    report={'north_to_centre_m':length(n,m),'centre_to_south_m':length(m,s),
        'north_to_south_m':axis,'point_pair_scenario_pm_m':margin,
        'drawing_length_px':span,'tied_metres_per_px':map_scale,'printed_metres_per_px':ruler_scale,
        'ruler_to_map_ratio':ruler_scale/map_scale,'ruler_axis_m':ruler_scale*span,
        'pool_chain_m':dist(plan['reference_centres'][0],plan['central_pool'])*map_scale,
        'residual_at_middle_m':dist(plan['reference_centres'][0],plan['central_pool'])*map_scale-length(n,m)}
    for key,p in obs.items():
        handle=p['reference']
        if handle['key']=='central_stone':
            val,rounding,margin_stone=src['stone']['measurements']['width_m']
            r=[val-margin_stone,val+margin_stone]
        else:
            q=dist(*plan[handle['key']])
            val=q*map_scale
            r=[(q-px)*(axis-margin)/(span+px),max((q+px)*(axis+margin)/(span-px),(q+px)*100/(dist(*plan['bar100'])-px))]
            handle['printed_bar_alternative_m']=round(q*ruler_scale,4)
            handle['drawing_px']=round(q,4)
        handle.update(metres=round(val,5),scenario_m=[round(x,5) for x in r])
    put('observations',obs)
    put('ties',report)

if __name__=='__main__': assess()
