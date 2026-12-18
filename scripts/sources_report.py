"""Validate one work per record, report every ten items, and check local images."""
import hashlib
from itertools import combinations
from pathlib import Path
import json, sys
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/sources.jsonl'
DOCS=ROOT/'docs'
TYPES=dict(engraving='铜版画',photo='照片',archive_drawing='档案图',paper='论文',report='报告／专著',web_article='网页与讲座',measurement='测绘')
FIELDS='id title type creator date_created holding_institution url retrieved_at license usable_in_product local_path evidence_level notes locator'.split()
PUBLIC=('public_domain','CC-BY','CC-BY-SA')
def require(ok,detail):
    if not ok: raise ValueError(detail)

def read():
    return [json.loads(s) for s in DATA.read_text().splitlines() if s.strip()]

def validate(rows):
    seen=set()
    files=[]
    for row in rows:
        id=row['id']
        require(set(FIELDS)<=row.keys(),(id,'fields'))
        require(id not in seen and row['url'].startswith('https://') and row['locator'],id)
        seen.add(id)
        require(row['type'] in TYPES and row['license'] in (*PUBLIC,'unknown','copyrighted'),id)
        require(row['evidence_level'] in list('ABCD') and type(row['usable_in_product']) is bool,id)
        if not row['usable_in_product']:
            require(not row['local_path'] and not row.get('thumbnail') and not row.get('alternate_assets'),id)
            continue
        require(row['license'] in PUBLIC and row.get('rights_url') and row['local_path'],id)
        for obj in [row]+row.get('alternate_assets',[]):
            labels={'public_domain':['Public domain','CC0'],'CC-BY':['CC BY 3.0','CC BY 4.0'],'CC-BY-SA':['CC BY-SA 3.0','CC BY-SA 4.0']}
            require(obj.get('usable_in_product') is True and obj.get('license_label') in labels.get(obj.get('license'),[]),id)
            require(obj.get('rights_url','').startswith('https://') and obj.get('license_url','').startswith('https://'),id)
            if obj['license']!='public_domain': require(bool(obj.get('attribution')),id)
            p=(ROOT/obj['local_path']).resolve()
            require(p.is_relative_to(ROOT/'data/raw') and p.is_file(),id)
            require((ROOT/obj['thumbnail']).resolve().is_relative_to(DOCS/'thumbs'),id)
            require(hashlib.sha256(p.read_bytes()).hexdigest()==obj['sha256'],id)
            require((ROOT/obj['thumbnail']).is_file() and obj['license_label'],id)
            files.append((id,obj))
    near=[]
    for (a,x),(b,y) in combinations(files,2):
        distance=bin(int(x['phash'],16)^int(y['phash'],16)).count('1')
        require(a==b or x['sha256']!=y['sha256'],(a,b,'duplicate'))
        if distance<=12:
            near.append((Path(x['local_path']).name,Path(y['local_path']).name,distance,a==b))
    return files,near

def report(rows,final=False):
    files,near=validate(rows)
    usable=[r for r in rows if r['usable_in_product']]
    b=[r for r in usable if r['evidence_level']=='B' and r['type'] in ('photo','engraving','archive_drawing')]
    n=len(rows)
    time=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
    lines=['# 《大水法重生》资料采集报告','',('阶段 3 · 比例尺增补' if n>42 else ('阶段 1 结项' if final else '阶段 1 采集中'))+' · '+time,'',
           f'已核 **{n}** 条独立作品或文献，目标 30。可商用 B 级图像 **{len(b)}** 件，目标 5。可入包图像共 {len(usable)} 件，其余 {n-len(usable)} 条仅供研究。','',
           '资料数量以作品为单位。拍摄日期与出版日期分开，网页的许可不延伸到其他馆藏版本。完整元数据、权利链接及原图摘要见 [来源目录](../data/sources.jsonl)。数字文件的许可结论限定于所列版本，不保证其他司法辖区的所有再利用方式。','',
           '## 统计','', '| 分类 | 条数 | 可入包 | 仅研究 |','| --- | ---: | ---: | ---: |']
    for field,labels in [('type',TYPES),('license',{s:s for s in (*PUBLIC,'unknown','copyrighted')}),('evidence_level',dict(A='A 实物影像与测绘', B='B 早期图像与档案', C='C 研究与机构说明',D='D 推演'))]:
        for k,name in labels.items():
            num=sum(r[field]==k for r in rows)
            approved=sum(r[field]==k for r in usable)
            lines.append(f'| {name} | {num} | {approved} | {num-approved} |')
    lines+=['','## 可商用 B 级图像','', '仅按标明的数字版本使用。以下缩略图按比例缩小，点击来源页可核对题注和权利标记。公有领域标记描述权利状态，不是一份授权合同。','',
        '| 缩略图 | 作品与日期 | 署名及来源 | 权利和原图像素 |','| --- | --- | --- | --- |']
    for r in b:
        lines.append(f"""| ![{r['title']}]({r['thumbnail'][5:]}) | {r['id']} · {r['title']}<br>{r['date_created']} | {r['creator']}<br>[来源页]({r['url']}) | [{r['license_label']}]({r['rights_url']})<br>{r['width']} × {r['height']} |""")
    if final:
        lines+=['','## 现状对照与署名','',
        '以下图像只用于可见遗存参照。链接为保留版本的来源和许可，署名文本同时写入元数据。','',
        '| 现场照片 | 署名及改动 | 许可 |','| --- | --- | --- |']
        for r in usable:
            if r['evidence_level']=='A':
                lines.append(f"| [{r['id']}]({r['url']}) | {r['attribution']} | [{r['license_label']}]({r['license_url']}) |")
    lines+=['','## 去重与边界','',f'对 {len(files)} 个最终入选图像文件计算 SHA-256 和 64 位 pHash。汉明距离 ≤12 时逐对看图，结合题字、取景与枝影判断。共有 {len(near)} 对进入复核。受限图像只查题注和版本关系。']
    for a,c,d,same in near:
        lines.append(f'- {a} 与 {c}，距离 {d}。'+('同作异版，合并计数。' if same else '独立保留，见版本记录。'))
    if final:
        lines+=['','## 复核更正与过程记录','',
          '第 7 件斜视照片的 Commons 文件页标记公有领域，又提示补足美国的公版标签。此处保留研究记录，交付清单排除该件。前四次报告是调整前的统计。另有一幅 White 图版仅见地区性公版说明，未纳入计数。','',
          ' · '.join(f'[{v} 条](checkpoints/sources_{v:03d}.md)' for v in range(10,n+1,10)),'',
          '三幅版画对应 [故宫馆藏次序](https://www.dpm.org.cn/ancient/yuanmingqing/160017.html) 的 14、15、16 幅。只使用 Commons 文件，故宫图像不纳入。各版本、替代文件授权与可用范围单列在 JSONL。','',
          '六张开放现状照片适合做可见遗存对照。原文件须按各自 CC BY-SA 3.0 或 4.0 条款署名、附许可和改动说明。禁止将游客照片用于实景重建。研究文献中的第三方插图未获单独许可，不进产品或 AI 输入。']
    lines+=['','## 缺口','',
        '- 奥尔末大水法全景、观水法石屏早期照片只留研究链接。公开站的可用清单没有这两幅原片。',
        '- 仍需大水法本体有尺度的实测图和样式雷单件原档号。版画必须结合相机与标尺使用，不能把纸幅或裸像素直接换成建筑米数。内部水工构造在本阶段范围外。',
        '- 早期照片与铜版画表现不同时间，石雕残损、屏风复位及作者题注须分别复核。']
    if final:
        lines+=['','[冲突与取舍](../data/conflicts.md) · [构件缺口及分级](coverage.md) · [访问限制](open_questions.md) · [可浏览图录](gallery.html)']
    lines+=['','## 全部资料','', '| ID | 等级 | 题名及来源 | 定位 | 可证明的范围 |','| --- | --- | --- | --- | --- |']
    for r in rows:
        lines.append(f"""| {r['id']} | {r['evidence_level']} | [{r['title']}]({r['url']}) | {r['locator']} | {r['notes']} |""")
    value='\n'.join(lines)+'\n'
    path=DOCS/'sources_report.md'
    path.with_suffix('.tmp').write_text(value)
    path.with_suffix('.tmp').replace(path)
    if n%10==0 and n:
        cp=DOCS/f'checkpoints/sources_{n:03d}.md'
        if not cp.exists():
            cp.write_text(value.replace('](thumbs/','](../thumbs/').replace('](../data/','](../../data/'))
    print(time, n, 'sources',len(b),'commercial B',len(files),'images','near',near,flush=True)

def register(new):
    rows=read()
    for r in new:
        if not r.get('id'): r['id']=f'src_{len(rows)+1:04d}'
        validate(rows+[r])
        with DATA.open('a') as f: f.write(json.dumps(r,ensure_ascii=False)+'\n')
        rows.append(r)
        if len(rows)%10==0: report(rows)

if __name__=='__main__':
    report(read(),'--progress' not in sys.argv)
