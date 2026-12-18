"""Conservative D-level fit to the visible left basin in plate 15, mirrored to the right.
The engraving pixels are Never altered. Compare a short list of closed, tower-centred
outlines and retain the parameters, search bounds and reprojection residuals on the card.
"""
import itertools
import numpy as np

def propose(cam, pool, tower, params, audit, petals):
    targets=next(g for g in audit['groups'] if g['id']=='pools')
    ys,xref,_=np.asarray(targets['y_xleft_xright']).T
    xs,yref=np.asarray(audit['front']['x_y_left']).T
    assert len(ys)==3 and len(xs)==6
    # Project the top and bottom of the external side wall in fSpy coordinates.
    # Parameter grid uses the same angular resolution as the high GLB.
    t=np.linspace(0,np.pi*2,params['segments']+1)
    def contour(radius_x,radius_y,amplitude,tilt_deg,diagonal):
        scale=1-diagonal*np.sin(2*t)+amplitude*np.cos(petals*(t-np.deg2rad(tilt_deg)))
        x=pool['width_m']*radius_x*scale*np.cos(t)+tower['x_m']
        y=pool['depth_m']*radius_y*scale*np.sin(t)+pool['y_m']
        lines=[]
        for z in (0,pool['height_m']):
            q=cam.R.T@(np.array([x,y,x*0+z])-cam.eye[:,None])
            assert (q[2]<0).all()
            lines.append(np.column_stack([cam.p[0]-cam.f*q[0]/q[2],cam.p[1]+cam.f*q[1]/q[2]]))
        a,b=lines
        return np.vstack([a[:-1],b[:-1],a[:-1]]),np.vstack([a[1:],b[1:],b[:-1]])
    def cut(a,b,rows):
        d=b-a
        with np.errstate(divide='ignore',invalid='ignore'):
            u=(rows[:,None]-a[None,:,1])/d[None,:,1]
            hit=a[None,:,0]+d[None,:,0]*u
        return np.where((u>=0)&(u<=1),hit,-np.inf).max(1)
    def evaluate(values):
        a,b=contour(*values)
        dx=cut(a,b,ys)-xref
        dy=cut(a[:,::-1],b[:,::-1],xs)-yref
        residual=np.r_[dx,dy]
        rms=float(np.sqrt(np.mean(residual**2)))
        return rms,list(values),[float(round(u,3)) for u in residual]
    fields=['radius_x','radius_y','amplitude','tilt_deg','diagonal']
    trials=[evaluate(config) for config in itertools.product(*[params[key] for key in fields])]
    rms,values,errors=min(trials)
    assert np.isfinite(rms)
    near=[p for r,p,_ in trials if r<=rms+max(targets['read_pm_px'],audit['front']['read_pm_px'])]
    # This is an envelope of visually similar alternatives, not a confidence interval.
    return dict(level='D',source=audit['source'],grid=params,n=len(trials),within_reading=len(near),
        chosen=dict(zip(fields,values)),similar={k:[min(v),max(v)] for k,v in zip(fields,zip(*near))},
        rule='按左池内侧三个横坐标和前缘六个纵坐标，取九个方向偏差的均方根最小方案。右池关于中轴镜像。近似方案范围取均方根增加不超过 5 px 的候选。',
        picked_y_x=targets['y_xleft_xright'],picked_x_y=audit['front']['x_y_left'],residual_px=errors,rms_px=round(rms,3))
