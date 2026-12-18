"""Only fetch Commons items reviewed against the licence and description page."""
import hashlib, json, subprocess, sys
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np
from PIL import Image, ImageOps
from common import ROOT, CACHE, fetch
from commons import description

def signature(path):
    # pHash: 32-square luminance, 8x8 DCT-II, median threshold.
    with Image.open(path) as photo:
        photo.verify()
    with Image.open(path) as photo:
        w,h=photo.size
        small=np.array(ImageOps.exif_transpose(photo).convert('L').resize((32,32),Image.Resampling.LANCZOS))
    basis=np.cos(np.pi/32*np.outer(np.arange(8),np.arange(32)+0.5))
    freq=basis@small@basis.T
    return dict(width=w,height=h,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                phash=np.packbits(freq>np.median(freq)).tobytes().hex())

def download(identifier, title, license_label):
    d=description(title)
    if license_label not in ('Public domain','CC BY-SA 4.0','CC BY-SA 3.0','CC BY 4.0','CC BY 3.0','CC0') or license_label not in d['license']:
        raise ValueError([title,license_label,d['license']])
    url=d['original'][0].split('?')[0]
    if not url.lower().endswith(('.jpg','.jpeg')) or urlsplit(url).hostname!='upload.wikimedia.org':
        raise ValueError(url)
    catalog=[json.loads(line) for line in (ROOT/'data/sources.jsonl').read_text().splitlines() if line]
    allowed={x['local_path']:x for r in catalog for x in [r]+r.get('alternate_assets',[]) if x.get('usable_in_product')}
    record=allowed.get(f'data/raw/{identifier}.jpg')
    if not record or record['url']!=d['url'] or record['file_url']!=url or record['license_label']!=license_label:
        raise ValueError('File or licence does not match the reviewed catalog')
    if record['commons_revision']!=d['rev'][0].split('oldid=')[-1]:
        raise ValueError('Changed rights page, review needed: '+identifier)
    source=fetch(url)
    sig=signature(source)
    if sig['sha256']!=record['sha256']:
        raise ValueError('New version requires review: '+identifier)
    raw=ROOT/f'data/raw/{identifier}.jpg'
    if raw.exists() and hashlib.sha256(raw.read_bytes()).hexdigest()!=sig['sha256']:
        raise ValueError('asset changed, investigate '+identifier)
    if not raw.exists():
        raw.write_bytes(source.read_bytes())
    thumb=ROOT/f'docs/thumbs/{identifier}.jpg'
    thumb.parent.mkdir(exist_ok=True)
    if not thumb.exists():
        subprocess.run(['sips','--resampleHeightWidthMax','560',str(raw),'--out',str(thumb)],check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['node',str(Path(__file__).with_name('strip-metadata.cjs')),str(thumb)],check=True)
    obj=dict(**sig,local_path=str(raw.relative_to(ROOT)),thumbnail=str(thumb.relative_to(ROOT)),
             file_url=url,rights_url=d['rights_url'],commons_revision=d['rev'][0].split('oldid=')[-1],license_label=license_label)
    (CACHE/f'{identifier}.json').write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    print(identifier, title, sig, flush=True)
    return obj

if __name__=='__main__':
    for item in json.loads((ROOT/'scraper/approved.json').read_text()):
        if len(sys.argv)>1 and item[0] not in sys.argv[1:]:
            continue
        try:
            download(*item)
        except PermissionError as e:
            print(e,file=sys.stderr)
            sys.exit(2)
        except OSError as e:
            print(e,file=sys.stderr)
            sys.exit(1)
