"""Produce readable review ledgers from the exact cards used for the current GLBs."""
import csv, json, math
from pathlib import Path
from collections import Counter
from verify import DOC, DATA, BUILD, ROOT, CAL, check, read, get, digest, yaml

AXES=dict(width_m='宽',height_m='高',depth_m='深')
NAMES=dict(pavement='中轴铺地',balustrade='座台两翼石栏',arch='券框',socle='台座',backing='龛后衬',envelope='合宽',pier='壁柱',connector='连接段',wing='侧翼',
    foundation='露明墙脚',crown='主冠',pinnacles='冠侧饰',head='狮首',bowls='承水盘组',pool='池缘',
    tower='塔身与方基',base='基座',tip='外圈管端',body='动物站位',plinth='鹿座',tree='层树',
    bank='树丛',crosswalk='横向甬路',walk='中轴甬路',wall='背景墙',urn='盆栽',platform='全台基',
    podium='殿台',patio='庭前取景参考',outer='庭院外墙',front='合宽与总高',centre='中部殿身',eave='檐部',
    ridge='正脊',finial='中央顶饰',lantern='侧亭',spire='亭顶',window='窗面',door='门面',wingCap='翼顶',
    portal='门楼',disc='圆饰',column='立柱',central='中央段',flanks='侧栏',small='侧屏',end='端部',
    cornice='压檐',peak='外端顶饰',intermediate='中段顶饰',inner='内侧顶饰',obelisk='方尖塔',
    steps='台阶',apron='台面',seat='宝座',hood='上盖',gate='侧门',stair='侧阶',hedge='绿篱')
def span(v,n=2):return '–'.join(f'{x:.{n}f}' for x in v)
def table(lines):return '\n'.join(lines)+'\n'
def ratio(key,plan):
    return abs(plan[key][0]-plan[key][1])
def dimensions(scene,records,report):
    levels=report['levels']
    site=get('survey')
    stone=site['stone']
    drawings=get('observations')
    lines=['# 构件尺寸与误差登记','',
      '[模型审阅](model.html) · [标定方法](methodology.md) · [可筛选 CSV](../data/calibration/dimensions.csv) · [原始读数](../data/calibration/massing.yaml) · [冲突处理](../data/conflicts.md)','',
      f"""本版用 {report['modelled']} 组构件卡、{report['boxes']} 个控制框共 {sum(levels.values())} 个宽高深参数。A 实物读数 {levels['A']} 个，B 级图像推导 {levels['B']} 个，D 级推演复原 {levels['D']} 个。另列 19 个现状照片比例换算量，及铜管内圈高度和四个半径。形制、构件数量和尺寸分别判级。""",'',
      '**读法**　各项依次列出等级、建模取值和括号中的试算范围，单位为米。小数位保留计算结果，不代表实测精度。B 是可读的图像关系，第 15、14 幅另经 D 级比例转接。A 也有取边误差。范围是情景试算，真实偏差可能超出。','',
      '控制框表示零件的设计范围或读图参考。镜像组以一侧为例，个别合宽另注。左右间距、多件合并后的实际外包、退进和简化轮廓不等于单个控制框。[逐网格坐标范围](../data/calibration/mesh-bounds.json)单列 Blender 世界坐标的最小和最大值，仅供工程核对。','',
      '## 直接标尺与位置','',
      '| 量 | 采用值 | 原文末位半格 | 工作范围 | 依据 |','| --- | ---: | ---: | ---: | --- |']
    def ref(key):return '['+key+']('+records[key]['url']+')'
    for axis,(m,q,e) in stone['measurements'].items():
        lines.append(f'| 观水法中央屏心{AXES[axis]} | {m:.2f} | ±{q:g} | {span([m-e,m+e])} | {ref(stone["source"])}，{ref("src_0015")} 核宽高比 |')
    ties=get('ties')
    for key,title in [('north_to_centre_m','远瀛观至大水法'),('centre_to_south_m','大水法至观水法'),('north_to_south_m','远瀛观至观水法')]:
        v=ties[key]; pm=ties['point_pair_scenario_pm_m']
        lines.append(f'| {title}景点间距 | {v:.2f} | 坐标 ±0.000005° | {span([v-pm,v+pm])} | {ref("src_0047")}，仅作位置参照 |')
    lines+=['','## 画幅标尺','',
      '| 幅 | 取点对象 | 两端横坐标 · px | 换算长度 | 情景范围 | 等级与来源 |','| --- | --- | ---: | ---: | ---: | --- |']
    for cam in scene['cameras']:
        num=cam['plate'];r=drawings[str(num)]['reference']
        sites=['src_0043'] if num==16 else ['src_0047','src_0048']
        lines.append(f'| {num} | {r["label"]} | {r["x"][0]}、{r["x"][1]} | {r["metres"]:.3f} | {span(r["scenario_m"])} | {r["level"]} · {"、".join(map(ref,sites))} |')
    actual=report['states']['high/restored']['anchors']
    lines+=['','### 从交付网格回读标尺','',
       '把每个 GLB 的重合顶点合并后，分别量取中央屏心和复原状态的两组轴线。高精度与移动版读数一致。这里显示五位小数用于复算，尺度的不确定性见上表的试算范围。','',
       '| 对应位置 | fSpy 参照 / 米 | GLB 回读 / 米 | 差值 / 米 |','| --- | ---: | ---: | ---: |']
    for key,name,datum in [('15','双塔中心距','tower_axis_m'),('14','两侧院墙中心距','court_axis_m'),('16','中央屏心外宽','stone_whd_m')]:
        want=drawings[key]['reference']['metres']
        got=actual[datum][0] if key=='16' else actual[datum]
        lines.append(f'| {name} | {want:.5f} | {got:.5f} | {got-want:+.5f} |')
    lines+=['','第 15 幅以左塔投影反求中心后镜像，轻微偏轴的镜头使投影左右不完全对称。第 14 幅定尺端点取 125、2226 px，墙体控制线向内各收 1 px，墙顶还存在外挑。两处建模差值均小于 0.1%，远小于定尺本身的不确定性。第 16 幅两种状态、两种精度的中央石件均回读为 1.14 × 2.20 × 0.63 米。','',
       '### 未用于定尺的交叉检查','']
    plan=site['palace_plan']
    w=ratio('west_east',plan)
    outer=ratio('north_south',plan)
    checks=site['checks']['src_0044']
    est=[]
    for key,val in zip(['middle_room','side_room_width','side_room_depth'],checks['interior_m']):
        est.append(val*w/ratio(key,plan))
    lines += [
      f'- {ref("src_0049")} 地样上图的外沿约 {w} × {outer} px，单端试取 ±{plan["pick_each_pm_px"]} px。以 {ref("src_0044")} 所载内宽、侧廊宽、侧廊深分别换算，主殿外宽对应约 {"、".join(f"{v:.1f}" for v in est)} 米。三种读法无法确认室内净边和柱心边一致，未用于锁定外宽。只取进深面宽比 {outer/w:.3f} 推演背墙。',
      f'- {ref("src_0020")} 报告的 1,465 平方米为工程范围。{ref("src_0046")} 的考古清理范围也不等同于台基建筑面积。二者均不参与米制换算。',
      f'- {ref("src_0011")} 定位误差字段约 21.77 米，大于可用的近距离约束。采用照片的可见形制，未由拍摄点推算石券高度。',
      f'- {ref("src_0050")} 的总图和 {ref("src_0048")} 可互核轴线顺序，示意图自带图尺把两端间隔算成约 {ties["ruler_axis_m"]:.1f} 米。因此对第 15、14 幅另保留大尺幅情景。']
    csvrows=[]
    for cam in scene['cameras']:
        k=cam['plate']
        r=drawings[str(k)]['reference']
        lines+=['',f'## 第 {k} 幅 · {cam["name"]}','',f'图像来源 {ref(cam["source"])}。'+
            ('中央石件直接定尺。其他部位仍受透视、造型和深度假设影响。' if k==16 else '米制比例由地图位置和示意图转接，属 D 级推演复原。'),'',
            '| 构件与控制框 | 宽 · 米 | 高 · 米 | 深 · 米 |','| --- | --- | --- | --- |']
        for info in scene['components']:
            if info['plate']!=k:continue
            c=yaml.safe_load((DATA/info['card']).read_text())
            model=c['model']
            for key,b in model['boxes'].items():
                label=NAMES[key]
                if key=='central' and k==16:label='中央屏心'
                fields=[]
                for axis,ax in AXES.items():
                    a,z=b['scenario_m'][axis];m=b[axis];g=b['levels'][axis]
                    n=3 if m<0.15 else 2
                    fields.append(f'{g} {m:.{n}f}（{span([a,z],n)}）')
                    note={'A':'公布实物尺寸','B':'B 级图像推导','D':'D 级推演复原'}[g]
                    refs=['src_0043'] if g=='A' else [cam['source']]
                    if g=='D':note+='。'+model['assumption']
                    for rule in ['adjustments','rules']:
                        row=b.get(rule,{}).get(axis)
                        if row:note+='。'+row['rule'];refs=list(row['sources'])
                    if g!='A':refs+=['src_0043','src_0015'] if k==16 else ['src_0047','src_0048']
                    ids=list(dict.fromkeys(refs))
                    csvrows.append([k,c['id'],c['name_zh'],key,label,ax,m,a,z,round(m-a,5),round(z-m,5),g,r['level'],
                        ' '.join(ids),' '.join(records[t]['url'] for t in ids),json.dumps(b['pick_px'],ensure_ascii=False),note,info['card']])
                lines.append(f'| [{c["name_zh"]}](../data/{info["card"]}) · {label} | '+' | '.join(fields)+' |')
    photos=get('photo-references')
    lines+=['','## 现状照片的参照物与换算','',
        '下表只供残迹状态使用。各照片中可直接辨认的外表面属 A 级依据。比值换算还需假定绘画标尺、共面或视线关系，米数按 D 级推演复原。数值与复原图不吻合的原因未定，不能推断损失或位移量。','',
        '[照片手录点](../data/calibration/photo-references.json) · [逐张取边情景](../data/calibration/photo-checks.json) · [取舍依据](../data/conflicts.md#remnants)','',
        '| 现状外部量 | 采用值 · 米 | 工作范围 · 米 | 证据与换算 |','| --- | ---: | ---: | --- |']
    nphoto=0
    for info in scene['components']:
        c=yaml.safe_load((DATA/info['card']).read_text())
        model=c['model']
        if not model.get('ruin_keys'):continue
        group='arch' if model['plate']==15 else 'screen'
        for code,label in model['ruin_keys'].items():
            nphoto+=1
            d=model['additional_dimensions'][label]
            x=d['metres'];a,b=d['scenario_m'];ids=d['sources']
            entries={sid:photos[group][sid][code] for sid in ids if sid in photos[group] and code in photos[group][sid]}
            line=d['expression'].replace(ids[0],ref(ids[0]))
            lines.append(f'| [{label}](../data/{info["card"]}) | {x:.2f} | {span([a,b])} | {line} |')
            csvrows.append([model['plate'],c['id'],c['name_zh'],code,label,'现状量',x,a,b,round(x-a,5),round(b-x,5),
                'D','D' if group=='arch' else 'A',' '.join(ids),' '.join(records[t]['url'] for t in ids),
                json.dumps(entries,ensure_ascii=False),'D 级推演复原。'+d['expression'],info['card']])
    lines+=['',f'大水法以 {ref("src_0012")} 为主、{ref("src_0011")} 校核。观水法以 {ref("src_0015")} 为主、{ref("src_0014")} 校核。两端柱宽与尖塔位置仅在后一张照片完整可读。']
    report['photo_dimensions']=nphoto
    details=yaml.safe_load((DATA/'evidence/dashuifa_outlets.yaml').read_text())['model']['additional_dimensions']
    lines+=['','## 双塔管端补充量','',
        '每塔 44 根暂按 C 级园方文字。内 8、外 36 为 D 级分配。表中方位用于定位两圈实心体块，不含内径、水流或地下结构。','',
        '| 外部量 | 采用值 · 米 | 工作范围 · 米 | 级别 | 比例关系 |','| --- | ---: | ---: | --- | --- |']
    for label,d in details.items():
        x=d['metres'];a,b=d['scenario_m'];ids=d['sources']
        lines.append(f'| {label} | {x:.3f} | {span([a,b],3)} | D 推演复原 | {d["expression"]} |')
        csvrows.append([15,'dashuifa_outlets','两塔外露铜管占位','additional',label,'外部量',x,a,b,round(x-a,5),round(b-x,5),'D','D',
            ' '.join(ids),' '.join(records[t]['url'] for t in ids),'','D 级推演复原。'+d['expression'],'evidence/dashuifa_outlets.yaml'])
    lines+=['','相对位置、旋转角、树冠层线和犬群落位均随卡片登记。成组排列的精确位置与残损断口多为 D 级，未赋予虚构的测量标准差。详细规则见[方法说明](methodology.md)。']
    with (CAL/'dimensions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['plate','evidence_id','name_zh','part','part_zh','axis','metres','low_m','high_m','minus_m','plus_m',
            'dimension_level','scale_level','sources','source_urls','pick_px','method','card'])
        w.writerows(csvrows)
    assert len(csvrows)==report['boxes']*3+len(details)+nphoto
    (DOC/'dimensions.md').write_text(table(lines))
    report['dimensions_csv_rows']=len(csvrows)

def error_note(px, width=2360):
    return f'{100*px/width:.3f}%（{px:.2f} px）'

def compare(scene,records,report):
    draws=get('observations')
    stats=get('registration')
    lines=['# 西洋楼三幅铜版画与模型对照','',
        '先打开[离线审阅页](../model.html)，默认进入第 15 幅。点击「叠加 50%」或拖动滑块，放大后可以同步平移两层。表内百分比均取该幅图像宽度为分母，图像坐标以原图像素计。所有原幅叠图均以同尺寸的复原渲染为底，铜版画置顶，不做局部变形、裁切或二次平移。','',
        '[方法](../methodology.md) · [逐项尺寸与误差](../dimensions.md) · [相机矩阵](../../data/scene.json) · [投影点](../../data/calibration/registration.json)','',
        '## 对照索引','',
        '| 机位 | 画幅 | 渲染 | 对照 | 标定 | 八点均方根偏差 / 最大偏差 |',
        '| --- | --- | --- | --- | --- | --- |']
    for i,cam in enumerate(scene['cameras'],1):
        k=cam['plate']; row=records[cam['source']];d=stats[str(k)]
        lines.append(f'| {i} | [{k} · {cam["name"]}]({row["url"]}) | [复原]({k}-render.png) · [残迹]({k}-ruins.png) | [并排]({k}-pair.jpg) · [50% 叠图]({k}-overlay.png) · [交互](../model.html#{k}-50) | [取点]({k}-calibration.jpg) · [fSpy](../../data/calibration/plate-{k}.fspy) | {error_note(d["rms_px"],d["size"][0])} / {error_note(d["max_px"],d["size"][0])} |')
    lines+=['','八个取点参与了拟合。残差衡量模型在原画画面中的对齐，不能代替独立测绘或遮挡区的验证。标定图的红色方点和延长线表示进深边，绿线标出地平线、轴线和标尺。编号红点为读图目标，十字是高精度 GLB 的实际投影。']
    for i,cam in enumerate(scene['cameras'],1):
        k=str(cam['plate']); record=records[cam['source']]
        c=draws[k]; d=stats[k]; f=get('plate-'+k)
        lines+=['',f'## 机位 {i} · 第 {k} 幅 {cam["name"]}正面','',
          f'![第 {k} 幅铜版画与复原模型]({k}-pair.jpg)','',
          f'[{record["title"]} · 公有领域原图]({record["url"]})，{record["width"]} × {record["height"]} 像素。{c["description"]}','',
          f'图像落点以左上为原点，向右为横坐标，向下为纵坐标。消失点 ({f["vp_px"][0]:.2f}, {f["vp_px"][1]:.2f})，主点 ({cam["principal"][0]:.2f}, {cam["principal"][1]:.2f})。焦距 {cam["focal_px"]} px，36 mm 画幅宽下约 {cam["lens_mm"]:.2f} mm。','',
          f'{c["focus_note"]} 焦距另试 {span(c["focus_test_px"],0)} px。{c["alignment_note"]}','',
          f'相机到横向标尺所在平面的工作纵距约 {abs(cam["world_blender"][1][-1]-cam["y_origin_m"]):.2f} 米，随镜头、取点和标尺改变的试算范围 {span(cam["distance_trial_m"])} 米。此处是虚拟机位参数。','',
          '| 部位 | 原图 (x, y) | 渲染投影 (x, y) | 偏差 / 幅宽 |','| --- | ---: | ---: | ---: |']
        for q in d['landmarks']:
            lines.append(f'| {q["label"]} | {q["target"][0]}, {q["target"][1]} | {q["rendered"][0]:.2f}, {q["rendered"][1]:.2f} | {error_note(q["error_px"],d["size"][0])} |')
        if k=='15':
            scan=d['edges']
            front=scan['front']
            old=get('review-15-initial')
            test=get('review-15-interim')
            fit=yaml.safe_load((DATA/'evidence/dashuifa_side_pools.yaml').read_text())['model']['profile_fit']
            lines+=['','### 双塔、层树、侧池与步道','',
                '[查看 40 处轮廓读数与四张局部放大图](15-edges.jpg) · [原图取点](../../data/calibration/edge-picks-15.json) · [初次复核](../../data/calibration/review-15-initial.json) · [调整塔座后](../../data/calibration/review-15-interim.json)','',
                f'初次复核发现，八个构图点的均方根偏差只有 {error_note(old["rms_px"])}，但塔身和池沿的差异更大。按方塔台帽的近边换算中心面，再检查两侧池形。八点偏差降至 {error_note(d["rms_px"])}。','',
                f'另取 28 个横坐标，初版、调整塔座后和当前版的均方根偏差分别为 {error_note(old["edges"]["rms_x_px"])}、{error_note(test["edges"]["rms_x_px"])}、{error_note(scan["rms_x_px"])}。侧池前缘另量 12 个纵坐标，调整池形前后从 {error_note(test["edges"]["front"]["rms_y_px"])} 降至 {error_note(front["rms_y_px"])}。两种单向偏差与上方八点的二维距离分别统计。','',
                f'侧池在两处画框外被截去。以左池三个横坐标、六个纵坐标对照 {fit["n"]:,} 组轮廓，选择九点均方根偏差最小者，右池镜像。有 {fit["within_reading"]} 组候选在最低偏差加 0.212% 幅宽（5 px） 以内。池形、分瓣与外宽均为 D 级。读数用来改进模型，不能用作独立验证。','',
                '| 位置 | 读数方向 | 数量 | 判线试差 | 均方根 | 最大绝对值 |','| --- | --- | ---: | ---: | ---: | ---: |']
            for g in scan['groups']+[front]:
                axis='y' if g is front else 'x'
                lines.append(f'| {g["name"]} | {axis} | {g["samples"]} | ±{error_note(g["read_pm_px"])} | {error_note(g["rms_"+axis+"_px"])} | {error_note(g["max_"+axis+"_px"])} |')
            lines+=['','投影坐标减去原画读数，向右、向下为正。差值按原幅宽度计算百分比，保留像素值。','',
                '| 部位 | 扫描行 y | 左、右原画 x | 左、右投影 x | 左、右差值 Δx |',
                '| --- | ---: | ---: | ---: | ---: |']
            pair=lambda v:', '.join(f'{i:.2f}' for i in v)
            signed=lambda v:', '.join(f'{i*100/2360:+.3f}%（{i:+.2f} px）' for i in v)
            for g in scan['groups']:
                for p in g['rows']:
                    lines.append(f'| {g["name"]} | {p["y"]} | {pair(p["original_x"])} | {pair(p["projected_x"])} | {signed(p["delta_px"])} |')
            lines+=['','| 部位 | 左、右扫描列 x | 左、右原画 y | 左、右投影 y | 左、右差值 Δy |',
                '| --- | ---: | ---: | ---: | ---: |']
            for p in front['rows']:
                lines.append(f'| {front["name"]} | {pair(p["x"])} | {pair(p["original_y"])} | {pair(p["projected_y"])} | {signed(p["delta_px"])} |')
    lines+=['','图像版本与像素校验见[来源目录](../../data/sources.jsonl)。版画题字、云纹、树种、水线、细雕和材质均不在本次构图拟合目标内。']
    (DOC/'compare/README.md').write_text(table(lines))

def review(scene,report):
    inputs=[DATA/'sources.jsonl', *sorted((DATA/'evidence').glob('*.yaml')),
        *sorted((ROOT/'blender').glob('*.py')),
        *[ROOT/'scripts/model'/name for name in ['cards.py','fspy.cjs','survey.py','photo_refs.py','sidepool.py']],
        ROOT/'web/compress.mjs',
        *[CAL/name for name in ['survey.json','picks.json','ties.json','observations.json','massing.yaml','surface.yaml','photo-references.json','photo-checks.json','edge-picks-15.json']]]
    report['inputs']={f.relative_to(ROOT).as_posix():digest(f) for f in inputs}
    report['artifacts']={}
    files=[ROOT/'docs/model.html',DATA/'scene.json',CAL/'dimensions.csv',CAL/'registration.json',CAL/'mesh-bounds.json',CAL/'review-15-initial.json',CAL/'review-15-interim.json']
    for group in ('mobile','high'):files.extend((DATA/'models'/group).glob('*.glb'))
    files.extend((DATA/'models/high').glob('*.blend'))
    files.extend(CAL.glob('*.fspy'))
    for ext in ('.jpg','.png'):files.extend((DOC/'compare').glob('*'+ext))
    for f in sorted(files):
        report['artifacts'][f.relative_to(ROOT).as_posix()]={'bytes':f.stat().st_size,'sha256':digest(f)}
    fx=report.get('flow',{})
    fx_faces=fx.get('triangles',0)
    estimated_max=report['mobileTriangles']+fx_faces+2
    report['max_with_particle_quads']=estimated_max+fx.get('points',0)*2
    assert report['max_with_particle_quads']<=300000
    report['max_scene_triangles']=estimated_max
    (CAL/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    lines=['# 模型技术复核','',
        '[打开模型](model.html) · [机位与图像](compare/README.md) · [判级方法](methodology.md) · [机器可读结果与文件校验值](../data/calibration/validation.json)','',
        '本表由本地文件和浏览器实测汇总。验证范围包括外表面、相机配准和网页交互，未作建筑测绘认证。','',
        '## 交付网格','',
        '| 版本 | 状态 | 网格 | 构件组 | A / B / C / D 网格 | 三角形 | GLB 字节 |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: |']
    labels={'mobile':'移动','high':'高精度','restored':'复原','ruins':'残迹'}
    for key,d in report['states'].items():
        tier,mode=key.split('/')
        counts=' / '.join(str(d['counts'][k]) for k in 'ABCD')
        lines.append(f'| {labels[tier]} | [{labels[mode]}](../data/models/{key}.glb) | {d["meshes"]} | {d["ids"]} | {counts} | {d["faces"]:,} | {d["bytes"]:,} |')
    lines+=['',
        f'- 移动 GLB 两态合计 {report["mobileTriangles"]:,} 个三角形，另计实时水景 {fx_faces:,} 面与地面 2 面，合计 **{estimated_max:,} 面**，上限 300,000。水雾另有 {fx.get("points",0):,} 个点精灵，按每点两面折算后为 {estimated_max+fx.get("points",0)*2:,} 面。已用网页相同的 Meshopt 解码器回读两种状态，核对各级别、来源、变换矩阵及节点绑定。每塔从实际三角网格分出 44 个实心标记。高精度工程中 {report["markers_on_plane"]} 个标记均接触对应池面，未与池沿或塔身相交。残迹状态无管端。',
        f'- 两份 Blender 工程共 {sum(report["solids"].values())} 个分立体块。逐块检查非流形边、退化三角形和接地连接，悬空组 {report["detached_groups"]}。按同一机位内的接触关系检查，容差 0.1 毫米只用于浮点计算。模型允许体块相交，不作结构分析或加工。',
        '- [Khronos glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) 复核四个文件，错误和警告均为 0。其 2.0.0-dev.3.10 版本不识别 Meshopt 扩展，压缩文件各有两条提示。用网页同款解码器从交付件重建无压缩缓冲，再验几何和三角面计数，均无提示。',
        f'- 核对 {report["cards"]} 张证据卡和 {report["records"]} 条来源，入模 {report["modelled"]} 组。控制框及补充量共 [登记 {report["dimensions_csv_rows"]} 行](../data/calibration/dimensions.csv)。',
        f'- 静态站所有文件共 {report["bytes"]:,} 字节。三机位中，首屏仅读取第 15 幅大图及三幅缩略图。连同代码和两份移动模型，首屏资源上界 {report["initialBound"]:,} 字节。离线 HTML 内嵌三机位图像及两份经 gzip 无损压缩的移动模型，共 {report["standalone"]:,} 字节。首屏实测和离线包各按十进制 8,000,000 字节验收。','',
        '## 相机与对照图','',
        '| 幅 | 源像素 | 均方根偏差 / 幅宽 | 最大偏差 / 幅宽 | 叠图平均通道差 / 峰值 |',
        '| --- | --- | ---: | ---: | ---: |']
    for k,d in report['images'].items():
        lines.append(f'| [{k}](compare/{k}-overlay.png) | {" × ".join(map(str,d["frame_size"]))} | {error_note(d["rms_px"],d["frame_size"][0])} | {error_note(d["max_px"],d["frame_size"][0])} | {d["overlay_mean_error"]:.3f} / {d["overlay_peak_error"]:.1f} |')
    lines+=['','投影偏差在每幅八个构图点上计算。通道差是 0–255 的 sRGB 通道值与原图、模型各半算术平均值的绝对差，含浏览器合成取整。fSpy 文件的头部、原图 SHA-256、相机矩阵和标尺距离已回读。','',
        f'第 15 幅另用[横向和纵向轮廓图](compare/15-edges.jpg)查验高精度与移动版。高精度 28 个横坐标均方根偏差 {error_note(report["edge_high"]["rms_x_px"])}，12 个池前缘纵坐标 {error_note(report["edge_high"]["rms_y_px"])}。移动版分别为 {error_note(report["edge_mobile"]["rms_x_px"])} 和 {error_note(report["edge_mobile"]["rms_y_px"])}。两档模型 40 个位置的投影相差最多 {error_note(report["edge_mobile"]["max_shift_px"])}。见[逐项对照](compare/README.md)。','',
        '## 浏览器','']
    if report['views']:
        lines+=[f'Chromium {report["chromium"]}，使用本地构建件。静态站拦截资源请求并以本地文件响应。离线单文件不向外请求素材。','',
            '| 运行方式 | 视口 | 实测结果 | 首屏资源字节 |','| --- | --- | --- | ---: |']
        for v in report['views']:
            kind={'file':'离线文件','dist':'静态站','fallback':'禁用 WebGL'}[v['kind']]
            downloaded=f'{v["network_requests_bytes"]:,}' if v['kind']=='dist' else '本地读取'
            lines.append(f'| {kind} | {v["width"]} × {v["height"]} | 通过 | {downloaded} |')
        lines+=['','覆盖三机位、两状态、透明度端点与键盘步进、缩放平移、点选塔体、全轴线、复位、证据分级和 A/B 筛选。桌面逐张打开构件卡。无 WebGL 时保留同机位渲染图、叠图和构件目录。']
    else:lines+=['本次只运行了离线数据检查，未执行浏览器回归。']
    if fx:
        lines+=['', '### 水流回归','',
            '检查每塔 44 个实心外露管端的顶部与喷线起点一一对应，误差阈值 0.1 毫米，仅评价两份数字数据的接合。复核水束重力轨迹的起落点、池面高度和实际生成的面数。浏览器比较两次动画截图，核实正常模式下画面随时间变化。减少动态效果时水景定格，关闭水流、切换残迹和按等级着色时不显示水流。']
    if 'touch' in report:
        v=report['touch']
        landscape='、'.join(str(w)+' × '+str(h) for w,h in v['landscape'])
        lines+=['',f'在 390 × 844 视口派发触摸事件，实测点选、双指缩放、拖动透明度至 {v["slider_percent"]}%、两层同步平移和复位。旋转模拟到 {landscape}，核对叠图、滑块与退出按钮可见。']
    if report.get('webkit'):
        stats=report['webkit']
        lines+=['',f'另以 Playwright WebKit {stats["version"]} 在 macOS 打开本地文件，拦截所有 HTTP(S) 请求，实测页面加载和交互均未请求外部资源。'+
            '、'.join(str(e['width'])+' × '+str(e['height'])+'（'+('WebGL 2' if e['state']=='ready' else '静态后备')+'）' for e in stats['screens'])+' 通过三机位、两状态、滑块和来源面板测试。']
    lines+=['','未核验安卓微信、iOS Safari 真机、弱网帧率与现场尺寸。研究用图、外链正文和历史测试方块均不在网页包内。']
    (DOC/'review-checks.md').write_text(table(lines))
if __name__=='__main__':
    result=check()
    scene=read(DATA/'scene.json')
    rows={r['id']:r for r in map(json.loads,(DATA/'sources.jsonl').read_text().splitlines())}
    qa=read(BUILD/'solid-audit.json')
    bounds={mode:{k:{'id':row['evidence_id'],'level':row['level'],'plate':row['plate'],'xyz_min_max_m':row['bounds_blender_m']}
        for k,row in group['meshes'].items()} for mode,group in qa.items()}
    (CAL/'mesh-bounds.json').write_text(json.dumps(bounds,indent=2,ensure_ascii=False)+'\n')
    dimensions(scene,rows,result)
    compare(scene,rows,result)
    review(scene,result)
    print('PASS ·',result['dimensions_csv_rows'],'dimension rows,',len(result['artifacts']),'review artefacts')
