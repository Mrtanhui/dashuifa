"""Recompute provenance, selected envelopes, fSpy file integrity and pixel-level checks."""
import hashlib,json,math,struct
from collections import Counter
from pathlib import Path
from PIL import Image
import numpy as np
import yaml
from survey import ROOT,CAL,get
DATA=ROOT/'data'
DOC=ROOT/'docs'
BUILD=ROOT/'.build'
def read(p):return json.loads(p.read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rect(a):return [round(v,4) for v in a]
def check():
    rows={r['id']:r for r in map(json.loads,(DATA/'sources.jsonl').read_text().splitlines())}
    src=read(DATA/'scene.json')
    web=read(ROOT/'web/src/content.json')
    assert src['status']=='white_mass_review' and src['units']=='metres'
    controls=get('observations')
    evidence={p.stem:yaml.safe_load(p.read_text()) for p in (DATA/'evidence').glob('*.yaml')}
    active={k:c for k,c in evidence.items() if c.get('status')=='massing_review'}
    assert set(src['omitted'])==set(evidence)-set(active)=={'dashuifa_curled_animals'}
    assert set(active)==set(web['cards'])==set(src['audit']['high/restored']['ids'])
    scenes={a['evidence_id']:a for a in src['components']}
    assert set(scenes)==set(active)
    boxes=0
    levels=Counter()
    for k,c in active.items():
        m=c['model']
        assert c['id']==k and m['plate']==scenes[k]['plate']
        assert set(m['evidence'])<=set(c['sources'])<=set(rows)
        assert m['assumption_level']=='D' and m['assumption']
        assert c['reconstruction']['dimensions']['levels']==scenes[k]['per_axis']
        assert web['cards'][k]['boxes']==m['boxes']
        assert web['cards'][k]['sources']==c['sources']
        assert web['cards'][k]['extra']==m.get('additional_dimensions',{})
        for key,b in m['boxes'].items():
            boxes+=1
            for axis,level in b['levels'].items():
                low,high=b['scenario_m'][axis]
                assert 0<low<=b[axis]<=high<math.inf,(k,key,axis)
                assert level in ('A','B','D')
                levels[level]+=1
                if level=='A':assert k=='guanshuifa_screen' and key=='central'
                if level=='D':assert axis=='depth_m' or axis in b.get('adjustments',{}) or axis in b.get('rules',{}) or k=='dashuifa_outlets'
                for rules in ('adjustments','rules'):
                    if axis in b.get(rules,{}):
                        assert set(b[rules][axis]['sources'])<=set(c['sources'])
        for label,x in m.get('additional_dimensions',{}).items():
            a,b=x['scenario_m']
            assert 0<a<=x['metres']<=b and x['level']=='D' and set(x['sources'])<=set(c['sources'])
    central=active['guanshuifa_screen']['model']['boxes']['central']
    for axis,(mid,rounding,margin) in get('survey')['stone']['measurements'].items():
        assert central[axis]==mid
        assert np.allclose(central['scenario_m'][axis],[mid-margin,mid+margin])
    assert [x['plate'] for x in src['cameras']]==[15,14,16]
    checks=read(BUILD/'model-tests.json')
    for item in checks['states'].values():
        for data in ('file','geometry'):
            assert item['format'][data]['errors']==item['format'][data]['warnings']==0
        assert not item['format']['geometry']['info']
        assert item['format']['geometry']['triangles']==item['faces']
    audit=read(BUILD/'solid-audit.json')
    for state in ['restored','ruins']:
        assert not audit[state]['detached_groups']
        assert len(audit[state]['meshes'])==checks['states']['high/'+state]['meshes']
        for name,d in audit[state]['meshes'].items():
            assert d['degenerate_triangles']==d['nonmanifold_edges']==0 and d['signed_volume']>0
            if name.startswith('dashuifa_outlets'):assert d['solids']==44 and d['level']=='D'
            if name in ('dashuifa_pool','dashuifa_side_pools') and state=='ruins':assert d['level']=='D'
    # The CC-photo parameters must control the exported extents, not merely appear in the text.
    def extra(group,key):
        m=active[group]['model']
        d=m['additional_dimensions'][m['ruin_keys'][key]]
        assert d['state']=='ruins'
        assert get('photo-checks')['arch' if m['plate']==15 else 'ruins'][key]==d
        return d['metres']
    def bounds(group):return audit['ruins']['meshes'][group]['bounds_blender_m']
    a,b=bounds('dashuifa_wings')[0]
    assert abs(b-a-active['dashuifa_wings']['model']['boxes']['envelope']['width_m'])<.001
    assert abs(bounds('dashuifa_arch')[2][1]-extra('dashuifa_arch','height'))<.02
    assert abs(bounds('dashuifa_wings')[2][1]-extra('dashuifa_wings','right'))<.001
    g='guanshuifa_screen'
    edge=extra(g,'end')+extra(g,'endWidth')/2
    assert np.allclose(bounds(g)[0],[-edge,edge],atol=.001)
    assert abs(bounds(g)[2][1]-extra(g,'endRise')-active['guanshuifa_steps']['model']['boxes']['steps']['height_m'])<.001
    mx=sum(bounds('guanshuifa_top.markers')[0])/2
    assert abs(mx-extra(g,'end')-extra('guanshuifa_top','marker'))<.001
    assert audit['ruins']['markers_on_plane']==0 and audit['restored']['markers_on_plane']==88
    checks['markers_on_plane']=audit['restored']['markers_on_plane']
    checks['solids']={k:a['solids'] for k,a in audit.items()}
    checks['detached_groups']=sum(len(a['detached_groups']) for a in audit.values())
    assert checks['standalone']==(DOC/'white-model.html').stat().st_size
    checks.update(records=len(rows),cards=len(evidence),modelled=len(active),boxes=boxes,levels=dict(levels))
    checks['images']={}
    for c in src['cameras']:
        plate=str(c['plate'])
        obs=controls[plate]
        row=rows[obs['source']]
        w,h=c['image_size']
        assert row['usable_in_product'] and row['license']=='public_domain'
        assert [w,h]==[row['width'],row['height']]==obs['pixels']
        assert obs['source']==c['source']
        work=DATA/c['fspy']
        buf=work.read_bytes()
        magic,v,length,pixels=struct.unpack('<4sIII',buf[:16])
        assert magic==b'fspy' and v==1 and len(buf)==16+length+pixels
        assert hashlib.sha256(buf[-pixels:]).hexdigest()==row['sha256']==digest(ROOT/row['local_path'])
        saved=json.loads(buf[16:16+length])
        assert saved['globalSettings']['calibrationMode']=='OneVanishingPoint'
        base=saved['calibrationSettingsBase']
        assert base['referenceDistanceUnit']=='Meters'
        assert base['referenceDistanceAxis']=='xPositive'
        assert base['firstVanishingPointAxis']=='yPositive'
        assert abs(base['referenceDistance']-obs['reference']['metres'])<1e-6
        points=saved['controlPointsStateBase']
        for field in ('origin','principalPoint'):
            p=points[field]
            assert np.allclose([p['x']*w,p['y']*h],obs['origin' if field=='origin' else 'principal'])
        assert np.allclose([obs['origin'][0]+offset*w for offset in points['referenceDistanceHandleOffsets']],obs['reference']['x'])
        assert np.isclose(saved['calibrationSettings1VP']['absoluteFocalLength'],obs['focus_px']*36/w)
        meta=get('plate-'+plate)
        assert meta['cameraParameters']==saved['cameraParameters'] and meta['mode']=='Solver.solve1VP'
        assert not meta['warnings']
        assert math.isclose(meta['reference_m'],obs['reference']['metres'],abs_tol=1e-6)
        assert c['principal_check_px']<.01
        assert abs(c['lens_mm']-36*c['focal_px']/w)<1e-4
        matrix=np.asarray(c['world_blender'])
        to_gl=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]])
        assert np.allclose(to_gl@matrix,c['world_three'],atol=1e-5)
        assert np.allclose(matrix[:3,:3]@matrix[:3,:3].T,np.eye(3),atol=1e-5)
        marks=get('registration')[plate]
        assert len(marks['landmarks'])==8
        assert next(item for item in web['cameras'] if item['plate']==int(plate))['accuracy']==marks
        if plate=='15':
            edges=marks['edges']
            sample=get('edge-picks-15')
            assert sample['source']==edges['source']==obs['source']
            assert sample['pixels']==[w,h]
            assert edges['samples']==28 and edges['front']['samples']==12
            assert edges['max_x_px']<0.01*w and edges['front']['max_y_px']<0.015*h
            def verify_edges(data,axis):
                groups=data.get('groups',[data])
                diffs=[]
                for g in groups:
                    for row_edge in g['rows']:
                        delta=np.subtract(row_edge['projected_'+axis],row_edge['original_'+axis])
                        assert np.allclose(delta,row_edge['delta_px'])
                        diffs.extend(delta)
                assert abs(np.sqrt(np.mean(np.square(diffs)))-data[f'rms_{axis}_px'])<=.0051
                assert abs(np.max(np.abs(diffs))-data[f'max_{axis}_px'])<=.0051
            verify_edges(edges,'x')
            for input_data,g in zip(sample['groups'],edges['groups']):
                assert input_data['y_xleft_xright']==[[p['y'],*p['original_x']] for p in g['rows']]
                verify_edges(g,'x')
            verify_edges(edges['front'],'y')
            for i,side in enumerate(('left','right')):
                assert sample['front']['x_y_'+side]==[[p['x'][i],p['original_y'][i]] for p in edges['front']['rows']]
            side=active['dashuifa_side_pools']['model']
            fit=side['profile_fit']
            assert all(side['ratios'][k]==v for k,v in fit['chosen'].items())
            assert fit['level']=='D' and side['boxes']['pool']['levels']['width_m']=='D'
            ps=next(g['rows'] for g in edges['groups'] if g['id']=='pools')+edges['front']['rows']
            assert np.allclose([p['delta_px'][0] for p in ps],fit['residual_px'],atol=.03)
            with Image.open(DOC/'compare/15-edges.jpg') as sheet:
                assert sheet.size==(w,h+722)
            assert checks['edge_high']['rms_x_px']==edges['rms_x_px']
            assert checks['edge_high']['rms_y_px']==edges['front']['rms_y_px']
            checks['edge_high'].update(max_x_px=edges['max_x_px'],max_y_px=edges['front']['max_y_px'])
            assert checks['edge_mobile']['max_shift_px']<3
        errors=[math.dist(t['target'],t['rendered']) for t in marks['landmarks']]
        assert abs(math.sqrt(sum(e*e for e in errors)/len(errors))-marks['rms_px'])<.015
        assert max(errors)<0.009*w
        def load_img(path):
            with Image.open(path) as im:
                assert im.size==(w,h),str(path)
                return np.asarray(im.convert('RGB'),np.int16)
        cmp=DOC/'compare'
        raw=load_img(ROOT/row['local_path'])
        white=load_img(cmp/(plate+'-render.png'))
        ruins=load_img(cmp/(plate+'-ruins.png'))
        overlay=load_img(cmp/(plate+'-overlay.png'))
        diff=np.abs(2*overlay-raw-white)
        avg=float(diff.mean())/2
        assert avg<1 and diff.max()<=5
        assert white.std()>15 and ruins.std()>12 and np.abs(white-ruins).mean()>1
        for kind,a in [('plate',raw),('restored',white),('ruins',ruins)]:
            compressed=load_img(ROOT/'web/dist/images'/f'{plate}-{kind}.webp')
            assert np.abs(a-compressed).mean()<5,(plate,kind)
        back=Image.open(cmp/(plate+'-calibration.jpg'))
        assert back.size==(w,h+360)
        with Image.open(cmp/(plate+'-pair.jpg')) as pair:
            assert pair.width>2*1320 and pair.height>900
        checks['images'][plate]=dict(overlay_mean_error=round(avg,4),overlay_peak_error=float(diff.max())/2,
            frame_size=[w,h],rms_px=marks['rms_px'],max_px=marks['max_px'],field_points=len(errors))
    print('PASS ·',boxes,'envelopes',dict(levels),'3 project files, 6 frames, 3 paired and blended comparisons')
    return checks
if __name__=='__main__':check()
