"""Recheck only raw projected geometry, original control marks and actual browser frames.
Does not consume earlier pass/fail, summaries, logs or fitting history.
"""
from pathlib import Path
import hashlib, json, math, sys, subprocess
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT / path).read_text())
def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
def lengths(points):
    return np.linalg.norm(np.asarray(points,dtype=float),axis=-1)
def distances(samples, polyline):
    line=np.asarray(polyline, dtype=float)
    assert len(line)>1 and np.isfinite(line).all()
    direction=np.diff(line,axis=0)
    rel=np.array(samples)[:,None,:]-line[None,:-1,:]
    at=np.clip((rel*direction).sum(-1)/np.maximum((direction*direction).sum(-1),1e-16),0,1)
    return lengths(rel-direction*at[:,:,None]).min(1)
def checks(stage):
    assert stage and all(c.isalnum() or c=='-' for c in stage)
    # Use only versioned evidence. A fresh checkout requires no private research cache.
    if stage=='white':
        evidence=read('data/models/white/cards.json')
    else:
        import yaml
        cards=[yaml.safe_load(p.read_text()) for p in sorted((ROOT/'data/evidence').glob('*.yaml'))]
        evidence=[c for c in cards if c.get('model')]
    subprocess.run(['node','web/composition.mjs',stage,'geometry','cards'],input=json.dumps(evidence).encode(),check=True,cwd=ROOT)
    raw=read('.build/review-input.json')
    marks=read('data/calibration/composition-targets.json')
    sections=read('data/calibration/edge-picks-15.json')
    section_marks={g['id']:[[x,y] for y,*xs in g['y_xleft_xright'] for x in xs] for g in sections['groups']}
    section_marks['front']=[p for ps in zip(sections['front']['x_y_left'],sections['front']['x_y_right']) for p in ps]
    frames=ROOT/'docs/screens'/stage
    capture=read(frames/'capture.json')
    assert len(capture['frames'])==9
    if (frames/'build.json').exists():
        # A report for a previous release must never be overwritten with a different GLB.
        model=next(r for r in read(frames/'build.json')['assets_read_back'] if r['path']=='models/restored.glb')
        assert stage!='white' and digest('data/models/mobile/restored.glb')==model['sha256'], 'Use the matching revision of this stage'
    stone=next(c for c in evidence if c['id']=='guanshuifa_screen')['model']['boxes']['central']
    whd=[stone[k+'_m'] for k in ['width','height','depth']]
    assert whd==[1.14,2.2,.63] and set(stone['levels'].values())=={'A'}
    if stage=='white': assert capture['html_sha256']==digest('docs/white-model.html')
    report={'build':stage,'sha256':raw['model'],'stone_m':whd,'plates':{}}
    for plate in ('15','14','16'):
        g=raw['geometryOnly'][plate]
        w,h=g['size']
        assert (w,h)=={'15':(2360,1335),'14':(2360,1346),'16':(2328,1320)}[plate]
        pts,edges,results=[],[],[]
        assert len(marks[plate])==4
        for item in marks[plate]:
            delta=100/w*lengths([np.subtract(g['points'][k],xy) for k,xy in item['points'].items()])
            series={k:100/w*distances(v,g['lines'][k]) for k,v in item['edges'].items()}
            for k in item.get('extra',[]):
                actual=np.array(g['sections'][k])
                fixed=np.asarray(section_marks[k])
                assert actual.shape==fixed.shape
                series[k]=lengths(actual-fixed)*100/w
            contour=np.concatenate(list(series.values()))
            pts.extend(delta)
            edges.extend(contour)
            worst=max(t.mean() for t in series.values())
            assert np.all(np.isfinite(delta)) and all(np.isfinite(t).all() for t in series.values())
            ok=bool(delta.max()<=1.5 and contour.mean()<=1 and worst<=1)
            results.append(dict(part=item['name'],points=len(delta),max_pct=round(float(delta.max()),6),
              samples=len(contour),mean_pct=round(float(contour.mean()),6),max_edge_mean_pct=round(float(worst),6),passed=ok))
        # Recompute the midpoint image from the endpoints, excluding the browser buttons in the top band.
        rasters=[]
        for n in (0,50,100):
            f,=[f for f in capture['frames'] if f['plate']==int(plate) and f['n']==n]
            assert f['source']==[w,h] and f['opacity']==n/100 and f['coincident'] and f['controls']
            assert digest(frames/f['filename'])==f['sha256']
            img=np.asarray(Image.open(frames/f['filename']).convert('RGB'),np.float32)
            x,y,d,b=[round(f[k]) for k in ('x','y','width','height')]
            rasters.append(img[y+70:y+b-5,x+5:x+d-5])
        lo,mid,hi=rasters
        contrast=np.abs(lo-hi).mean()
        diff=np.abs(mid-(hi+lo)*.5).mean()
        assert contrast>12 and diff<6,(plate,diff,contrast)
        report['plates'][plate]=dict(width=w,points=len(pts),max_pct=round(float(max(pts)),6),samples=len(edges),
            mean_pct=round(float(np.mean(edges)),6),blend_channel_MAE=round(float(diff),3),parts=results)
    report['numeric_pass']=all(x['passed'] for p in report['plates'].values() for x in p['parts'])
    assert report['numeric_pass'],report['plates']
    (frames/'independent.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for plate,item in report['plates'].items():
        print(plate,item['points'],item['max_pct'],item['samples'],item['mean_pct'],item['blend_channel_MAE'])
    return report
if __name__=='__main__': checks(sys.argv[1] if len(sys.argv)>1 else 'white')
