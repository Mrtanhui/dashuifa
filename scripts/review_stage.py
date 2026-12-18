"""Summarize only public verification data. No auth, logs, machine name or private addresses."""
import json,sys,subprocess,re
from pathlib import Path
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def sha(p):return sha256(p.read_bytes()).hexdigest()
def snapshot(stage,link):
    assert re.fullmatch(r'0[1-4]-[a-z]+',stage)
    assert re.fullmatch(r'https://[0-9a-f]+\.dashuifa\.pages\.dev/?',link)
    folder=ROOT/'docs/screens'/stage
    cache=ROOT/'.build'
    reports=[read(cache/'live-checks'/f'{stage}-{s}.json') for s in ['gh','cf','lan']]
    model=read(cache/'round4'/f'{stage}.json')
    result=read(folder/'independent.json')
    capture=read(folder/'capture.json')
    details=read(folder/'metrics.json')
    assert result['sha256']==details['model_sha256']
    assert result['stone_m']==[1.14,2.2,.63]
    assert len(result['plates'])==3 and all(len(p['parts'])==4 and all(i['passed'] for i in p['parts']) for p in result['plates'].values())
    assert len(capture['frames'])==9 and all(sha(folder/p['filename'])==p['sha256'] for p in capture['frames'])
    assert all(row['deployment']==stage and row['site_tree']==reports[0]['site_tree'] for row in reports)
    assert all(row['assets']==reports[0]['assets'] for row in reports)
    assert all(i['status']==200 for i in reports[0]['assets'])
    commit=subprocess.check_output(['git','-C',str(cache/'pages'),'rev-parse','HEAD'],text=True).strip()
    assert subprocess.check_output(['git','-C',str(cache/'pages'),'rev-parse','HEAD^{tree}'],text=True).strip()==reports[0]['site_tree']
    transfer=[(i['width'],i['network_requests_bytes']) for i in model['views'] if i['kind']=='dist']
    assert all(0<t<8_000_000 for _,t in transfer)
    flow=model.get('flow',{})
    total=model['mobileTriangles']+flow.get('triangles',0)+2
    conservative=total+2*flow.get("points",0)
    assert conservative<300_000 and model['standalone']<8_000_000
    proof=dict(stage=stage,branch='gh-pages',commit=commit,preview=link,assets_read_back=reports[0]['assets'],
        checked_endpoints=[reports[0]['url'],reports[1]['url'],'LAN'],browser=capture['browser'],
        screen_sha256=sha(folder/'index.jpg'),frames=len(capture['frames']),mobile_mesh_triangles=model['mobileTriangles'],
        live_geometry=flow,ground_triangles=2,max_triangles=total,including_point_quads=conservative,first_load_by_width=dict(transfer),standalone=model['standalone'],
        all_static_assets=model['bytes'],registration_sha256=sha(folder/'independent.json'),webkit=model['webkit'])
    (folder/'build.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print('PASS',stage,commit[:7],total,transfer,len(proof['assets_read_back']))
if __name__=='__main__':snapshot(*sys.argv[1:])
