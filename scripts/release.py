"""Prepare two isolated Git workspaces. No network, credentials or push operations here.
Use Gitleaks 8 in .tools/leaks/ or PATH. re-run for each deployment.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import base64, gzip, json, re, subprocess, sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'.build'
PUBLISH=BUILD/'publish'
PAGES=BUILD/'pages'
SITE=ROOT/'web/dist'
SRC={a['id']:a for a in map(json.loads,(ROOT/'data/sources.jsonl').read_text().splitlines())}
SITES=json.loads((BUILD/'public-list.json').read_text())
REPO='https://github.com/Mrtanhui/dashuifa.git'
PRIVATE={row['local_path'] for row in SRC.values() if not row['usable_in_product'] and row.get('local_path')}
FORBIDDEN={row.get('sha256') for row in SRC.values() if not row['usable_in_product']}-{None,''}
APPROVED={k for k,v in SRC.items() if v['usable_in_product']}
VALIDATIONS=json.loads((ROOT/'data/calibration/validation.json').read_text())
TEXT={'.md','.csv','.json','.jsonl','.py','.rb','.ts','.txt','.cjs','.mjs','.html','.css','.yaml','.in','.js','.toml'}
SECRETS=re.compile(r'(?im)(?:----[-]BEGIN [A-Z ]*PRIVATE KEY|(?:gh[pousr]|github_pat)_[\w]{24,}|(?-i:\b(?:AKIA|ASIA)[A-Z0-9]{16}\b)|(?:access_token|client_secret|api_key|password|api_token)\s*[=:]\s*["\x27][A-Za-z0-9_.+=/-]{14,}|https?://[^/\s:@]+:[^/\s@]+@|Bearer\s+[A-Za-z0-9_-]{28,})')
PERSONAL=re.compile(r'(?i)(?:\b[a-z0-9.+_-]+@[a-z0-9.-]+\.[a-z]{2,16}\b|[/]Users/[^/ ]+/|[/]private/var/folders/|\b192\.168\.\d{1,3}\.\d{1,3}\b|(?:手机号码?|联系电话|mobile phone)\s*[：:=]\s*\+?[0-9\s-]{9,18})')
DENY=re.compile(r'(?i)(?:^|/)(?:\.env|\.local|private|research|reference|\.wrangler|\.ssh|\.npmrc|node_modules|__pycache__|\.aws|credentials|secrets|\.venv|\.DS_Store|qr-lan)|\.(?:blend\d*|p12|pfx|pem|key|log|gpg|token|zip|tar|gz|pdf)$')
def digest(data):return sha256(data).hexdigest()
def git(path,*args):
    return subprocess.check_output(['git','-C',str(path),*args],text=True).strip()
def assure(test,label):
    if not test:raise SystemExit('Release check failed: '+str(label))
def files(path):
    return {p.relative_to(path).as_posix():p for p in path.rglob('*') if p.is_file() and '.git' not in p.parts}
def check_path(name,p):
    assure(not p.is_symlink() and not DENY.search(name) and name not in PRIVATE,name)
    assure(p.stat().st_size<=50_000_000, '50 MB · '+name)
def audit(data,name):
    assure(len(data)<=50_000_000 and digest(data) not in FORBIDDEN,name)
    if name.endswith('gitignore') or Path(name).suffix in TEXT:
        t=data.decode('utf-8')
        if name.endswith('.html'):
            # Validate encoded objects as binaries before scanning the surrounding HTML.
            def embedded(m):
                asset=base64.b64decode(m[2],validate=True)
                if m[1]=='application/gzip':
                    assure(name=='docs/model.html' and digest(asset) not in FORBIDDEN,name)
                    asset=gzip.decompress(asset)
                    assure(asset[:4]==b'glTF' and len(asset)<8_000_000,name)
                if name=='docs/gallery.html':
                    assure(asset in [(ROOT/v).read_bytes() for v in [*Path(ROOT/'docs/thumbs').glob('*.jpg')]],'gallery asset')
                elif name=='docs/white-model.html':
                    assure(digest(data)==json.loads((ROOT/'docs/screens/white/capture.json').read_text())['html_sha256'],name)
                else:
                    assure(any(asset==(SITE/v).read_bytes() for v in SITES),'unapproved embedded asset')
                assure(digest(asset) not in FORBIDDEN,'blocked embedded file')
                return 'approved-media'
            t=re.sub(r'data:(image/(?:jpeg|webp)|model/gltf-binary|application/gzip);base64,([a-zA-Z0-9+/=]+)',embedded,t)
        if name.endswith('.py'):
            # Tokenize Python to distinguish the @ matrix operator from an address inside a string.
            import io, tokenize
            t='\n'.join(x.string for x in tokenize.generate_tokens(io.StringIO(t).readline) if x.type in (tokenize.STRING,tokenize.COMMENT))
        for typ,pattern in [('credential',SECRETS),('personal information',PERSONAL)]:
            match=pattern.search(t)
            assure(not match,(name,typ,t[:match.start()].count(chr(10))+1) if match else name)
        if name.startswith(('web/src/','assets/')) or name.endswith('model.html'):
            assure('scribd.com' not in t.lower(),name)
    return data
def code():
    # Successive glob filters restrict the complete set of publishable file classes.
    names=['.gitignore','README.md','data/raw/README.md','data/sources.jsonl','data/scene.json','data/conflicts.md',
        'docs/qr.png','docs/qr-github.png','docs/gallery.html','docs/white-model.html']
    for mask in ('docs/*.md','docs/github.json','docs/checkpoints/*.md','docs/compare/*','docs/preview/*.jpg',
        'docs/thumbs/*.jpg','docs/screens/*/*.jpg','docs/screens/*/*.json','data/calibration/*',
        'data/models/*/*.glb','data/models/white/*.json','data/evidence/*.yaml','scripts/*.*',
        'scripts/model/*.*','web/*.mjs','web/*.ts','web/*.json','web/index.html','web/probe/*.*',
        'web/src/*.*','scraper/*.*','blender/*.py','video/README.md','docs/model.html'):
        for p in ROOT.glob(mask):
            if p.is_file() and not p.name.startswith('.') and p.name!='qr-lan.png':
                names.append(p.relative_to(ROOT).as_posix())
    exported={}
    for name in sorted(set(names)):
        p=ROOT/name
        check_path(name,p)
        ext=p.suffix
        data=p.read_bytes()
        if name=='README.md':
            data=re.sub(rb'<!-- local-contact -->.*?<!-- /local-contact -->\s*',b'',data,flags=re.S)
        if name=='data/raw/README.md':pass
        elif name.startswith('data/raw/'):raise ValueError(name)
        elif name.startswith(('docs/thumbs/','docs/preview/')):
            sid=p.stem.split('-')[0]
            assure(sid in APPROVED,name)
            if name.startswith('docs/preview/'):assure(SRC[sid]['license']=='public_domain',name)
        elif ext=='.fspy':
            key=int(p.stem.split('-')[-1])
            plate={15:'src_0001',14:'src_0002',16:'src_0003'}[key]
            assure(plate in APPROVED and SRC[plate]['license']=='public_domain',name)
            orig=(ROOT/SRC[plate]['local_path']).read_bytes()
            assure(digest(orig)==SRC[plate]['sha256'] and data.endswith(orig),name)
        elif ext=='.glb':
            assure(name in ['data/models/'+k+'/'+v+'.glb' for k in ('high','mobile','white') for v in ('restored','ruins')],name)
            if name.startswith('data/models/white/'):
                assure(digest(data)==json.loads((ROOT/'docs/screens/white/independent.json').read_text())['sha256'],name)
            else:assure(digest(data)==VALIDATIONS['artifacts'][name]['sha256'],name)
        elif ext in ('.jpg','.png'):
            assure(re.fullmatch(r'docs/(?:screens/[\w-]+/(?:index|1[456]-(?:0|50|100))\.jpg|compare/1[456]-(?:ruins|edges|calibration|overlay|pair|render)\.(?:jpg|png)|qr(?:-github)?\.png)',name),name)
            if name.startswith('docs/screens/') and p.stem!='index':
                frames=json.loads((p.parent/'capture.json').read_text())['frames']
                assure(any(f['filename']==p.name and f['sha256']==digest(data) for f in frames),name)
            if name.startswith('docs/compare/'):assure(digest(data)==VALIDATIONS['artifacts'][name]['sha256'],name)
        else:assure(ext in TEXT or name=='.gitignore',name)
        if ext in ('.jpg','.png'):
            with Image.open(p) as im:
                exif=im.getexif()
                assure(not set(exif).intersection({34853,315,42033,42032,42037}),name+' EXIF')
        exported[name]=audit(data,name)
    return exported
def website():
    expected=set(SITES)|{'index.html','THIRD_PARTY_NOTICES.txt'}
    paths=files(SITE)
    static={n for n in paths if re.fullmatch(r'assets/index-[\w-]+\.(js|css)',n)}
    assure(len(static)==2 and set(paths)==expected|static,'dist allowlist')
    site={}
    for name,p in paths.items():
        check_path(name,p)
        data=p.read_bytes()
        if name in SITES:
            origin=SITES[name]
            assure(origin in ('render','model') or (origin in APPROVED and SRC[origin]['license']=='public_domain'),origin)
            assure(data==(BUILD/'public'/name).read_bytes(),name)
        site[name]=audit(data,name)
    site['.nojekyll']=b''
    return site
def write_tree(root,tree):
    assure((root/'.git').is_dir() and git(root,'remote','get-url','origin')==REPO,root)
    for name,p in files(root).items():
        if name in tree:continue
        # Only retire previously generated hashed assets. Never remove unrelated files.
        assure(root==PAGES and re.fullmatch(r'assets/index-[\w-]+\.(js|css)',name),name)
        backup=BUILD/'old-assets'/p.name
        backup.parent.mkdir(exist_ok=True)
        p.replace(backup)
    for name,data in tree.items():
        target=root/name
        target.parent.mkdir(exist_ok=True,parents=True)
        assure(not target.is_symlink() and root in target.resolve().parents,name)
        target.write_bytes(data)
    git(root,'add','--all','--','.')
    tracked=set(git(root,'-c','core.quotePath=false','ls-files').splitlines())
    assure(tracked==set(tree),tracked^set(tree))
    for name,p in files(root).items():assure(tree[name]==p.read_bytes(),name)
    return git(root,'write-tree')
def leak_scan(root):
    exe=BUILD.parent/'.tools/leaks/gitleaks'
    cmd=str(exe) if exe.is_file() else 'gitleaks'
    ret=subprocess.run([cmd,'dir','--no-banner','--redact=100','--ignore-gitleaks-allow','--config',str(ROOT/'scripts/gitleaks.toml'),'--no-color','--max-target-megabytes=50',str(root)],capture_output=True,text=True)
    print(root.name,'gitleaks exit',ret.returncode,ret.stderr.splitlines()[-1:] if not ret.returncode else '')
    assure(ret.returncode==0,root.name+' Gitleaks')
def release(label):
    assure(re.fullmatch('[a-z0-9-]+',label),'build id')
    pub=code()
    site=website()
    write_tree(PUBLISH,pub)
    site_id=write_tree(PAGES,site)
    for r in (PUBLISH,PAGES):leak_scan(r)
    f=ROOT/'docs/review-checks.md'
    old=f.read_text().split('<!-- release-scan -->')[0].rstrip()
    size=max(map(len,[*pub.values(),*site.values()]))
    mark=f"""
    
<!-- release-scan -->
## 公开前检查 · {label}

**扫描通过。** 两个独立暂存目录，仅推送显式清单。主分支 {len(pub)} 项，预览分支 {len(site)} 项（含 .nojekyll）。预览树 `{site_id}`。最大单文件约 {size/1e6:.2f} MB，超过 50 MB 的文件 0 项。

- 本地 Gitleaks 8.30.1 扫描两个目录。首次扫描误将 1922 年喜仁照片的 work_key 当成 API 密钥，已核对并仅在来源目录放行完整书目值 siren-yuanyingguan-1922。复扫无未解释命中。另查常见密钥格式、个人邮箱、本机路径、私有预览地址及图片 EXIF 的 GPS、作者和设备序列号，命中 0 项。首次发现 3 张缩略图带位置和 1 张带作者字段。已在 19 张衍生 JPEG 中移除附加元数据，逐张比对解码像素相同，目录保留署名，图录重新生成。提交身份采用仓库所有者的 GitHub 隐私邮箱。项目联系页可公开，个人邮箱留在本机。
- 核查 {len(SRC)} 条资料。{len(SRC)-len(APPROVED)} 条不允许进产品的来源仅保留目录信息、自写摘要和引用，不入库原件或其缩略图。图库缩略图按授权标志筛选。逐一比对 fSpy 内嵌图、导出模型和构建清单。网页只使用 3 幅公版原图的衍生资源、自建模型和渲染。未发现权利受限的原文件。
- 排除本地原始目录、.env、授权文件、缓存、构建临时目录、Blender 工程及备份。局域网地址与局域网码仅本机保留。脚本 [release.py](../scripts/release.py) 在写入本节后再次检查暂存树。自动扫描不能替代版权或隐私审计。
"""
    f.write_text(old+'\n\n'+mark.strip()+'\n')
    pub['docs/review-checks.md']=audit(f.read_bytes(),'docs/review-checks.md')
    code_id=write_tree(PUBLISH,pub)
    leak_scan(PUBLISH)
    for r in (PUBLISH,PAGES):assure(not git(r,'diff','--name-only'),r)
    receipt=dict(label=label,main=code_id,pages=site_id,files=[len(pub),len(site)],site_bytes=sum(map(len,site.values())),first_hash=digest(site['index.html']))
    (BUILD/'publish-ready.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))
if __name__=='__main__':
    release(sys.argv[1])
