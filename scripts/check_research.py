"""Offline validation of the current corpus, assets, checkpoints and rights flags."""
from copy import deepcopy
import json, re, subprocess, sys
from sources_report import ROOT,DOCS,read,validate,report,require
from gallery import render

sys.path.insert(0,str(ROOT/'scraper'))
from archive import signature
from common import AGENT

rows=read()
files,near=validate(rows)
allowed={f['local_path'] for _,f in files}
raw={str(p.relative_to(ROOT)) for p in (ROOT/'data/raw').glob('*.jpg')}
thumbs={str(p.relative_to(ROOT)) for p in (DOCS/'thumbs').glob('*.jpg')}
require(allowed==raw,raw.symmetric_difference(allowed))
require(thumbs=={f['thumbnail'] for _,f in files},'thumbnail mismatch')
approved=json.loads((ROOT/'scraper/approved.json').read_text())
require({f'data/raw/{a[0]}.jpg' for a in approved}==allowed,'approved list mismatch')
for id,f in files:
    actual=signature(ROOT/f['local_path'])
    require(all(actual[k]==f[k] for k in actual),id)
for i in range(10,len(rows)+1,10):
    snapshot=(DOCS/f'checkpoints/sources_{i:03d}.md').read_text()
    ids=re.findall(r'^\| (src_\d+) \| [ABCD] \|',snapshot,re.M)
    require(ids==[r['id'] for r in rows[:i]],i)
require('+https://github.com/' in AGENT and '<' not in AGENT, 'user-agent')
require(any(r['evidence_level']=='B' for r in rows),'B')
for case in ('alt','hold','license','duplicate'):
    bad=deepcopy(rows)
    if case=='alt':
        next(r for r in bad if r.get('alternate_assets'))['alternate_assets'][0]['license']='unknown'
    if case=='hold':
        next(r for r in bad if not r['usable_in_product'])['alternate_assets']=[bad[0]]
    if case=='license':bad[0]['license']='copyrighted'
    if case=='duplicate':bad.append(bad[0])
    try: validate(bad)
    except ValueError: pass
    else: raise AssertionError(case)
subprocess.run(['ruby',str(ROOT/'scripts/coverage.rb')],cwd=ROOT,check=True)
report(rows,True)
render()
for p in [ROOT/'README.md',ROOT/'data/conflicts.md',ROOT/'scraper/README.md',*DOCS.rglob('*.md')]:
    for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
        if target.startswith(('https://','mailto:','#')): continue
        require((p.parent/target.split('#')[0]).exists(),f'{p}: {target}')
print('PASS · catalog + rights + checksums + reports + local links')
