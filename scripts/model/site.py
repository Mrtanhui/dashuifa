"""Prepare only the approved three engravings, original renders and mobile meshes."""
import json, shutil, yaml
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2]
PUBLIC=ROOT/'.build/public'
DATA=ROOT/'data'
def read(name):return json.loads((DATA/name).read_text())
def dump(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n'

def prepare():
    scene=read('scene.json')
    sources={x['id']:x for x in map(json.loads,(DATA/'sources.jsonl').read_text().splitlines())}
    info=read('calibration/observations.json')
    stats=read('calibration/registration.json')
    files={}
    for camera in scene['cameras']:
        key=str(camera['plate'])
        r=sources[camera['source']]
        assert r['usable_in_product'] and r['license']=='public_domain'
        assert sha256((ROOT/r['local_path']).read_bytes()).hexdigest()==r['sha256']
        for kind in ['plate','thumb','restored','ruins']:
            rel=f'images/{key}-{kind}.webp'
            assert (PUBLIC/rel).is_file(),f'缺少 {rel}，请先运行 node web/compose.mjs'
            files[rel]=r['id'] if kind in ('plate','thumb') else 'render'
        camera['reference']=info[key]['reference']
        camera['accuracy']=stats[key]
        camera['focus_range']=info[key]['focus_test_px']
        camera['focus_reason']=info[key]['focus_note']
        camera['vp_note']=info[key]['description']
    (PUBLIC/'models').mkdir(parents=True,exist_ok=True)
    for mode,rel in scene['models']['mobile'].items():
        assert sha256((DATA/rel).read_bytes()).hexdigest()==scene['audit']['mobile/'+mode]['sha256']
        dest=f'models/{mode}.glb'
        shutil.copyfile(DATA/rel,PUBLIC/dest)
        files[dest]='model'
    assert set(files)=={p.relative_to(PUBLIC).as_posix() for p in PUBLIC.rglob('*') if p.is_file()}
    cards={}
    for c in scene['components']:
        row=yaml.safe_load((DATA/c['card']).read_text())
        model=row['model']
        assert row['id']==c['evidence_id']
        cards[row['id']]=dict(name=row['name_zh'],plate=model['plate'],level=row['reconstruction']['evidence_level'],
            shape=row['reconstruction']['geometry'],material=row['reconstruction']['material'],present=row['current_state'],main=row['primary_source'],
            confidence=row['confidence'],unknown=row['unresolved'],sources=row['sources'],assumption=model['assumption']+(' '+model['detail']['note']+' '+model['detail']['uncertainty'] if model.get('detail') else '')+(' '+model['water']['note'] if model.get('water') else ''),
            dims=row['reconstruction']['dimensions'],boxes=model['boxes'],extra=model.get('additional_dimensions',{}),
            ruin_note=model.get('ruin_note',''))
    refs={key:{a:str(r.get(a) or '') for a in ('title','url','locator','creator','evidence_level','license_label')}
        for key,r in sources.items() if any(key in c['sources'] for c in cards.values())}
    finish=yaml.safe_load((DATA/'calibration/surface.yaml').read_text())['finish']
    revisions={path:sha256((PUBLIC/path).read_bytes()).hexdigest()[:12] for path in files}
    web={'revisions':revisions,'water':scene.get('water'),'finish':finish,'cameras':scene['cameras'],'cards':cards,'sources':refs,'ties':read('calibration/ties.json')}
    (ROOT/'web/src/content.json').write_text(dump(web))
    (ROOT/'.build/public-list.json').write_text(dump(files))
    print(f'浏览器数据准备完毕，{len(cards)} 张构件卡，{len(files)} 项静态资源')
if __name__=='__main__':prepare()
