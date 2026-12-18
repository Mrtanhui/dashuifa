"""Summarise the four archived rounds. No network or private workspace needed."""
from pathlib import Path
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT/'docs'
stages = [('01-carving','券与双塔雕刻'), ('02-stone','石材与配色'),
          ('03-water','可见水景'), ('04-complete','其余构件')]
def read(path):return json.loads(path.read_text())
def sha(path):return sha256(path.read_bytes()).hexdigest()

def record(stage):
    folder=DOC/'screens'/stage
    p=read(folder/'build.json')
    m=read(folder/'independent.json')
    data=read(folder/'metrics.json')
    c=read(folder/'capture.json')
    assert p['stage']==stage==m['build']==data['stage']==c['build']
    assert p['screen_sha256']==sha(folder/'index.jpg')
    assert p['registration_sha256']==sha(folder/'independent.json')
    assert p['frames']==len(c['frames'])==9
    assert {(r['plate'],r['n']) for r in c['frames']}=={(k,t) for k in (15,14,16) for t in (0,50,100)}
    assert all(r['sha256']==sha(folder/r['filename']) for r in c['frames'])
    assert m['numeric_pass'] and m['stone_m']==[1.14,2.2,.63]
    assert m['sha256']==data['model_sha256']
    assert data['targets_sha256']==sha(ROOT/'data/calibration/composition-targets.json')
    assert sum(s['points'] for s in m['plates'].values())==63
    assert sum(s['samples'] for s in m['plates'].values())==253
    assert all(len(s['parts'])==4 and all(t['max_pct']<=1.5 and t['mean_pct']<=1 and t['max_edge_mean_pct']<=1 for t in s['parts']) for s in m['plates'].values())
    assert len(p['checked_endpoints'])==3 and all(r['status']==200 for r in p['assets_read_back'])
    flow=p['live_geometry']
    conservative=p['max_triangles']+2*flow.get('points',0)
    assert p['max_triangles']==p['mobile_mesh_triangles']+flow.get('triangles',0)+2
    assert conservative<=300000 and max(p['first_load_by_width'].values())<=8000000
    return p,m['plates'],conservative

def run():
    lines=['# 细化后构图与上线复核','',
        '[打开预览](https://dashuifa.pages.dev/) · [备用入口](https://mrtanhui.github.io/dashuifa/) · [白模复审](review-composition.md) · [构图调整](composition-iterations.md) · [技术与发布检查](review-checks.md)','',
        '**结论　通过。** 每次完成一项后重新部署。从网页截取三机位的 0%、50%、100% 三档图，逐张查看，并用相同的原图读数核算网格投影。共四组 36 张，白模验收图另存。用系统减少动态效果设置固定水滴时相，以便检查遮挡。常规动效另用连续帧检验。','',
        '![首行大水法、中行远瀛观、末行观水法。左列模型、中列半透明叠图、右列铜版画](screens/04-complete/index.jpg)','',
        '## 按完成顺序归档','',
        '| 细化项 | 两个平台的发布记录 | 核验 | 三角面合计 | 含水雾折算 | 首屏资源字节 |',
        '|---|---|---|---:|---:|---:|']
    measures=[]
    for stage,name in stages:
        p,m,conservative=record(stage)
        folder='screens/'+stage+'/'
        commit=p['commit']
        first=max(p['first_load_by_width'].values())
        lines.append(f'| {name} | [GitHub {commit[:7]}](https://github.com/Mrtanhui/dashuifa/commit/{commit}) · [Cloudflare]({p["preview"]}) | [九图]({folder}index.jpg) · [复算]({folder}independent.json) · [回读]({folder}build.json) | {p["max_triangles"]:,} | {conservative:,} | {first:,} |')
        measures.append(m)
    assert p['frames']==9 and len(p['assets_read_back'])==18
    mobile=p['mobile_emulation']
    assert len(mobile)==6 and {(i['service'],i['engine']) for i in mobile}=={(a,b) for a in ('gh','cf','lan') for b in ('chromium','webkit')}
    assert all(len(i['tests'])==10 and i['assets']==17 and i['first_bytes']==first for i in mobile)
    assert sha(ROOT/'data/models/high/restored.glb')==read(DOC/'screens/04-complete/independent.json')['sha256']
    assert all(sha(ROOT/'data'/row['path'].replace('models/','models/mobile/'))==row['sha256'] for row in p['assets_read_back'] if row['path'].endswith('.glb'))
    lines+=['','每次发布均抽查两处线上入口和同一 Wi-Fi 入口。前三次每处核对首页、样式、脚本、复原模型和首图，末次逐一核对 18 个静态文件。点击表中回读可查文件校验值和 HTTP 状态。首项记录 1280 像素视口，后续各取 390、1280 像素视口较大值。按响应内容未压缩的字节数计量。三角面合计为两态移动模型、地面和水景几何之和，水雾折算另加每个点精灵两面。','',
            '## 构图变化','',
            '点差取整幅最差关键点，轮廓取各采样到对应轮廓的距离。三者都除以源图宽度。检验逐一施加在 12 个部位及每条线上，未用平均值抵消局部超标。','',
            '| 幅号 | 最大点差 | 全幅轮廓平均 | 最差单线平均 | 末次截图 |',
            '|---|---:|---:|---:|---|']
    for plate in ('15','14','16'):
        rows=[r[plate] for r in measures]
        a=rows[-1]
        assert all((r['max_pct'],r['mean_pct'])==(a['max_pct'],a['mean_pct']) for r in rows)
        worst=max(t['max_edge_mean_pct'] for r in rows for t in r['parts'])
        links=' · '.join(f'[{n}%](screens/04-complete/{plate}-{n}.jpg)' for n in (0,50,100))
        lines.append(f'| {plate} | {a["max_pct"]:.3f}% | {a["mean_pct"]:.3f}% | {worst:.3f}% | {links} |')
    lines+=['',
      '四项完成后的关键点最大偏差和轮廓均值保持一致。第 15 幅的全幅轮廓平均由白模 0.142% 变为 0.146%，变化来自塔身表层。原先池前缘的局部差 14.44 px 按 2360 px 宽折算为 0.612%。主轮廓没有借助移动相机或改动 A 级尺寸贴图。第 15 幅看十字甬路，第 14 幅看院坪及中门券，第 16 幅看弧形甬路和两侧券门。各图未出现的部位不计为已经核验。','',
      '## 目视与模型检查','',
      '1. 券与塔。检查双塔顶点、层板边缘、卷饰与券脚。外凸雕面单列 D 级，可按形制过滤。画中细线无法唯一确定雕面深度。',
      '2. 材质。检查中轴高光、墨线叠压和暗部。石纹及色泽只用于区分表面。关闭推演层后检查浅色轮廓，保留原有比例。',
      '3. 水景。检查塔池、七级落水和鹿犬出水位置。每侧 44 个实心标记各绑定一股水。狮口和水盘等分支另计。另验水流关闭、静止、旋转和切换残迹。修正小屏工具栏空间，保留触控范围。',
      '4. 其他外表面。核对十犬与鹿、院坪、门窗、弧梯、栏杆以及屏风和宝座。处理远景植被的接地、墙面重合和门柱收脚。把低于地面的甬路嵌条改为浅截面，重查高精度和移动版所有顶点。末次三档图未见主要结构错位、可见穿出或明显比例失调。','',
      '## 手机视口与入口','',
      '使用 [Playwright 触屏脚本](../web/remote-mobile.mjs) 直接打开 Cloudflare Pages、GitHub Pages 和本机局域网网址。Chromium 149 和 WebKit 26.5 各使用 390 × 844 视口，像素比为 2。6 次访问均通过首屏、水流开关、三机位叠图及残迹切换、44/88 说明、原书引文、A/B 筛选、全轴线和复位检查。三机位切换结束后核对 17 个浏览器资源的 SHA-256。第 18 个文件是第三方许可声明，单独回读。详见[验证记录](screens/04-complete/build.json)中的 mobile_emulation。','',
      '另在本地验证单指选中塔身、双指缩放、横屏、滑块和放大平移。切换水流会先更新按钮，下一帧才重绘，验证同时检查两者。关闭 WebGL 时保留固定对照与资料面板。','',
      '## 验证边界','',
      '这是对图版构图、网页功能和模型预算的验收。第 16 幅的中央屏心保持 1.14 × 2.20 × 0.63 米。第 15、14 幅米制转接仍为 D 级，见[标尺冲突](../data/conflicts.md#scale)。画面核验无法确认历史配色、流量、所有隐蔽侧面或未记录的原址尺寸。手机微信内置浏览器尚需真机试用。','',
      '可在仓库根目录执行 \x60python3 scripts/review_refinements.py\x60 检查四次存档并重建本表。[逐点数据](screens/04-complete/metrics.json) · [截图校验值](screens/04-complete/capture.json) · [方法](methodology.md)']
    (DOC/'review-refinements.md').write_text('\n'.join(lines)+'\n')
    print('PASS · 4 deployments · 36 frames · 12 groups per stage')
if __name__=='__main__':run()
