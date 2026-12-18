"""Compare the actual public endpoints with the release assembled on this computer.
No access tokens, no third-party content, no transient links embedded in the product.
"""
from pathlib import Path
import argparse, hashlib, re, subprocess, json, time, sys, ipaddress, urllib.parse
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
folder=root/'.build/pages'
build=root/'.build'
ap=argparse.ArgumentParser()
ap.add_argument('network',choices=['cf','gh','lan'])
ap.add_argument('--lan')
ap.add_argument('--full',action='store_true')
args=ap.parse_args()
if args.network=='lan':
    u=urllib.parse.urlparse(args.lan)
    assert ipaddress.ip_address(u.hostname).is_private and u.scheme=='http' and not u.username and not u.password
urls={'cf':'https://dashuifa.pages.dev/','gh':'https://mrtanhui.github.io/dashuifa/','lan':args.lan}
base=urls[args.network]
report=json.loads((build/'publish-ready.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert report['first_hash']==digest((folder/'index.html').read_bytes())
def fetch(name):
    url=base+('' if name=='index.html' else name)+'?verify='+report['first_hash'][:10]
    cmd=['curl','--silent','--show-error','--compressed','--max-time','65','--connect-timeout','14','--write-out','%{http_code}']
    if args.network=='lan':cmd+=['--noproxy',u.hostname]
    r=subprocess.run(cmd+[url],capture_output=True)
    code=r.stdout[-3:].decode('ascii',errors='replace')
    if code!='200' or r.returncode:
        raise RuntimeError((args.network,name,code,r.returncode))
    remote=r.stdout[:-3]
    expected=(folder/name).read_bytes()
    if digest(expected)!=digest(remote):
        raise RuntimeError((args.network,'different version',name,digest(expected)[:12],digest(remote)[:12]))
    return {'path':name,'bytes':len(remote),'sha256':digest(remote),'status':200}
index=fetch('index.html')
files=[f.relative_to(folder).as_posix() for sub in ['assets','models','images'] for f in sorted((folder/sub).glob('*')) if f.is_file()]
if args.full:files.append('THIRD_PARTY_NOTICES.txt')
else:files=[f for f in files if f.startswith('assets/') or f in ('models/restored.glb','images/15-restored.webp')]
with ThreadPoolExecutor(max_workers=4) as pool:
    rows=[index]+list(pool.map(fetch,files))
result=dict(deployment=report['label'],network=args.network,assets=rows,site_tree=report['pages'])
if args.network!='lan':result['url']=base
dest=build/'live-checks'
dest.mkdir(exist_ok=True)
(dest/(report['label']+'-'+args.network+'.json')).write_text(json.dumps(result,indent=2)+'\n')
print('PASS',args.network,report['label'],len(rows),'objects',sum(r['bytes'] for r in rows),'bytes, exact',report['pages'][:10])

