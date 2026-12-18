"""Project fSpy rays onto declared planes and write all values before invoking bpy."""
from pathlib import Path
from copy import deepcopy
import json, math, itertools, yaml, numpy as np
from survey import get, put, ROOT, CAL
from photo_refs import evaluate
from sidepool import propose

SPEC=yaml.safe_load((CAL/'massing.yaml').read_text())
SURFACE=yaml.safe_load((CAL/'surface.yaml').read_text())
SOURCE={r['id']:r for r in map(json.loads,(ROOT/'data/sources.jsonl').read_text().splitlines())}
PHOTOS=get('observations')
FIELD=get('survey')
TIES=get('ties')
BATCH=json.loads((ROOT/'.build/fspy-sensitivity.json').read_text())
ALIAS={'dashuifa':'15','yuanyingguan':'14','guanshuifa':'16'}
DIR=ROOT/'data/evidence'
shapes={
    'dashuifa_outlets': ('两塔外露铜管占位','未辨认原位整组外露铜管。','只表达外部管口的个数、圈组和体量。数量有争议。','src_0021','分圈、材质、是否按座计及外露高度未核。','jets'),
    'yuanyingguan_garden':('远瀛观前庭树列','现状照不能确认版画原树。','前庭两侧为成排树木，中央留通道。','src_0002','树种、后排位置和原树高度未核。',''),
    'guanshuifa_garden':('观水法两侧层树与围合','修整后树木未作历史对应。','第16幅可见画面两端的层树、较矮绿篱与后墙。','src_0003','与大水法植物的对应关系和原始边界。','')}
def template(name):
    n,state,geom,first,unknown,conf=shapes[name]
    grade=SOURCE[first]['evidence_level']
    return {'id':name,'name_zh':n,'current_state':state,
        'reconstruction':{'geometry':geom,'dimensions':{},'material':'仅白模，不据此定质地或本色。','evidence_level':grade},
        'sources':[first],'primary_source':first,'confidence':0.55 if grade=='C' else 0.75,
        'confidence_scope':'形制依据，不覆盖数量争议与尺寸推演','unresolved':unknown,
        'conflicts':['../conflicts.md#'+conf] if conf else [],'verification_status':'未校验'}
def rounded(x):return round(float(x),5)
def plus(seq):
    return list(dict.fromkeys(seq))
def frame_height(k,ref):
    if k=='16':
        # The painting's projected foot and the modern raised apron have different datums.
        l,r,_,bottom,ground,_=SPEC['guanshuifa_screen']['boxes']['central']
        return ref*(ground-bottom)/(r-l)
    if k=='14':return ref*SPEC['yuanyingguan_base']['ratios']['wall_to_span']
    return 0.
class Camera:
    def __init__(self,k,t=None):
        self.k=k
        o=PHOTOS[k]
        if t:
            a=t['world'];self.f=t['focus'];self.p=t['principal'];ref=t['ref']
        else:
            data=get('plate-'+k)
            a=data['cameraParameters']['cameraTransform']['rows']
            self.f=o['focus_px'];self.p=o['principal'];ref=o['reference']['metres']
        self.ref=ref
        self.shift=frame_height(k,ref)
        self.m=np.array(a,dtype=float)
        self.m[2,3]+=self.shift
        self.eye=self.m[:3,3]
        self.R=self.m[:3,:3]
        assert np.allclose(self.R.T@self.R,np.identity(3))
        u,v=o['origin']
        assert np.linalg.norm(self.intersection(u,v,1,0)-[0,0,self.shift])<1e-5
        assert abs((self.intersection(o['reference']['x'][1]+(t['handleOffset'] if t else 0),v,1,0)[0] -
                    self.intersection(o['reference']['x'][0]-(t['handleOffset'] if t else 0),v,1,0)[0])-ref)<0.003
    def intersection(self,u,v,axis,val=0):
        d=self.R@np.array([u-self.p[0],self.p[1]-v,-self.f])
        ray=(val-self.eye[axis])/d[axis]
        assert ray>0,(self.k,u,v,axis,val)
        return self.eye+d*ray
    def ground(self,u,v):
        return self.intersection(u,v,2,0)
    def y(self,v):return self.ground(PHOTOS[self.k]['origin'][0],v)[1]
    def box(self,read,errors=(0,0,0)):
        l,r,t,b,g,d=read; e,ev,eg=errors
        if r-l<=2*abs(e):e=math.copysign((r-l)/4,e)
        if b-t<=2*abs(ev):ev=math.copysign((b-t)/4,ev)
        u=(l+r)*0.5
        y=self.y(g+eg)
        x0=self.intersection(l-e,b,1,y)[0]
        x1=self.intersection(r+e,b,1,y)[0]
        z0=self.intersection(u,b+ev,1,y)[2] if b!=g else 0.
        z1=self.intersection(u,t-ev,1,y)[2]
        width=x1-x0
        dep=(self.y(d['far']-e)-self.y(d['near']+e)) if isinstance(d,dict) else width*d
        return dict(x_m=rounded((x0+x1)/2),y_m=rounded(y),z_m=rounded(z0),
                    width_m=rounded(width),height_m=rounded(z1-z0),depth_m=rounded(dep))

def readbox(name,key,raw,cam,tests):
    k=cam.k
    pick=PHOTOS[k]['pick_px']
    e=min(pick,(raw[1]-raw[0])*0.24)
    ev=min(pick,(raw[3]-raw[2])*0.24)
    obj=cam.box(raw)
    dims=['width_m','height_m','depth_m']
    errors=list(itertools.product([-e,e],[-ev,ev],[-pick,pick]))
    trials=[c.box(raw,es) for c in tests for es in errors]
    lvls=['B','B','B' if isinstance(raw[5],dict) else 'D']
    if SPEC[name].get('all_d'):lvls=['D']*3
    if name=='dashuifa_side_pools':lvls[0]='D'
    if name=='yuanyingguan_base' and key=='platform':lvls[1]='D'
    if name=='guanshuifa_screen' and key=='central':
        obj['z_m']=rounded(cam.shift)
        obj['x_m']=obj['y_m']=0.
        for a in dims:obj[a]=FIELD['stone']['measurements'][a][0]
        lvls=['A']*3
    intervals={}
    for d,grade in zip(dims,lvls):
        if grade=='A':
            val,_,err=FIELD['stone']['measurements'][d]
            lo,hi=val-err,val+err
        else:
            values=[trial[d] for trial in trials]+[obj[d]]
            lo,hi=min(values),max(values)
            if grade=='D':lo*=2/3;hi*=4/3
        assert 0<lo<=obj[d]<=hi,(name,key,d,lo,hi,obj)
        intervals[d]=[rounded(lo),rounded(hi)]
    obj.update({'levels':dict(zip(dims,lvls)), 'scenario_m':intervals,'pick_px':raw})
    return obj
def export_cards():
    cameras={k:Camera(k) for k in PHOTOS}
    tests={k:[Camera(k,t) for t in BATCH[k]] for k in PHOTOS}
    cards={}
    for name,s in SPEC.items():
        k=ALIAS[name.split('_')[0]]
        cam=cameras[k]
        path=DIR/(name+'.yaml')
        c=yaml.safe_load(path.read_text()) if path.exists() else template(name)
        o=PHOTOS[k]
        src=o['source']
        extra=['src_0043','src_0015'] if k=='16' else ['src_0047','src_0048']
        c['sources']=plus(c['sources']+[src]+s['refs']+extra)
        c['status']='exterior_review'
        boxes={key:readbox(name,key,raw,cam,tests[k]) for key,raw in s['boxes'].items()}
        model={'plate':int(k),'reference_part':s['title'],'image':src,'boxes':boxes,
           'method':('D 级推演复原。' if s.get('all_d') else 'B 级图像推导。')+('中央屏心取 A 级公开数字。' if k=='16' else '地图点至建筑的比例转接为 D 级。'),
           'assumption':s['note'],'assumption_level':'D','ratio_rule':'所有未直接定尺的比例、点位及补全均为推演复原。无独立读数的外形尺寸作上下各三分之一敏感性试算。',
           'evidence':plus([src]+s['refs']+extra)}
        if k=='14':model['plan_ratio']=FIELD['palace_plan'] if name in ('yuanyingguan_base','yuanyingguan_facade') else None
        if model.get('plan_ratio') is None:model.pop('plan_ratio',None)
        for key in ['ratios','profile','remnant_sites','counts','inferred_counts','ruin_level','ruin_note']:
            if key in s:model[key]=s[key]
        if 'stair_curve_px' in s:
            model['stair_curve_px']=s['stair_curve_px']
            model['stair_mouth_px']=s['stair_mouth_px']
            railing=boxes['flanks']['height_m']*s['ratios']['curve_rise']
            model['stair_curve_m']=[[rounded(t) for t in cam.intersection(u,v,2,q*railing)]
                                     for u,v,q in s['stair_curve_px']]
            model['stair_inner_m']=[[rounded(t) for t in cam.ground(*s['stair_mouth_px'])]]
            model['stair_rule']='D 级。引栏各点取图上横纵坐标，以翼栏高乘 curve_rise 和第三列的相对标高，用本幅相机射线与该水平面相交。梯口落在上层庭面。进深、栏高及画外段按 ±1/3 试算。'
        if 'walk_curve_px' in s:
            model['walk_curve_px']=s['walk_curve_px']
            model['walk_curve_m']=[[[rounded(v) for v in cam.ground(x,y+side*w/2)[:2]] for side in (-1,1)]
                for x,y,w in s['walk_curve_px']]
        if 'walk_edges_px' in s:
            model['walk_edges_px']=s['walk_edges_px']
            model['walk_curve_m']=[[[rounded(v) for v in cam.ground(x,y)[:2]] for x,y in ((u,v),(a,b))]
                for u,v,a,b in s['walk_edges_px']]
            for end in model['walk_curve_m'][-1]:end[0]=rounded(-boxes['walk']['width_m']/2)
        if 'bed_px' in s:
            model['bed_px']=s['bed_px']
            model['bed_m']=[[rounded(i) for i in cam.ground(x,y)[:2]] for x,y in s['bed_px']]
        if 'layers' in s:
            left,right,top,base,_,_=s['boxes']['tree']
            model['layers_h_h_width']=[[rounded((base-t)/(base-top)),rounded((base-b)/(base-top)),rounded(w/(right-left))] for t,b,w in s['layers']]
            model['layers_px']=s['layers']
            if 'near_lip_layer' in s:
                # The visible lower outline of the large dome is its front rim.
                # Intersect the ray with that plane, not the centre of the tree.
                index=s['near_lip_layer']-1
                tree=boxes['tree']
                u=(left+right)/2
                v=s['layers'][index][1]
                band=model['layers_h_h_width'][index]
                face_y=tree['y_m']-tree['depth_m']*band[2]/2
                z=cam.intersection(u,v,1,face_y)[2]
                model['near_lip_layer']=s['near_lip_layer']
                model['layer_rule']='下缘按同层树冠向相机移半径后的竖向平面反求高度，D 级进深。'
                band[1]=rounded(z/tree['height_m'])
                assert 0<band[1]<band[0]
        if 'placements' in s:
            model['placements_px']=s['placements']
            model['placements_m']=[[rounded(i) for i in cam.ground(x,y)[:2]]+[arg] for x,y,arg in s['placements']]
        model['surface_stage']=SURFACE['stage']
        if SURFACE['stage']>=2:
            finish=SURFACE['finish']
            model['finish']={'level':finish['level'],'note':finish['note'],'base':finish['defaults'].get(name,'stone')}
            if c['reconstruction']['material'].startswith('仅白模'):
                c['reconstruction']['material']='材质及原色未核，表面仅按 D 级作区分。'
        if SURFACE['stage']>=3 and name in SURFACE.get('water',{}):
            wet=SURFACE['water'][name]
            assert wet['source'] in c['sources']
            model['water']={'level':'D','scenario':'喷高、宽度和投距按所列比例上下各三分之一试算，非实测。',**wet}
        spec=SURFACE['parts'].get(name)
        if spec and SURFACE['stage']>=spec.get('stage',1):
            assert spec['source'] in c['sources']
            model['detail']={'level':'D','uncertainty':SURFACE['uncertainty'],**spec}
        c['model']=model
        cards[name]=c
    (ROOT/'.build/finishes.json').write_text(json.dumps(SURFACE['finish'],ensure_ascii=False))
    def box(i,q):return cards[i]['model']['boxes'][q]
    def infer(obj,d,value,factor=None):
        original=obj[d]
        scale=value/original if factor is None else factor
        obj['scenario_m'][d]=[rounded(x*scale) for x in obj['scenario_m'][d]]
        obj[d]=rounded(value)
        obj['levels'][d]='D'
    # A traceable D approximation for the vertical step between adjacent terraces.
    podium=box('yuanyingguan_base','platform')
    pillar=box('yuanyingguan_columns','column')
    terrace=pillar['height_m']*SPEC['yuanyingguan_base']['ratios']['rise_to_column']
    infer(podium,'height_m',terrace)
    podium['scenario_m']['height_m']=[rounded(h*f*SPEC['yuanyingguan_base']['ratios']['rise_to_column'])
        for h,f in zip(pillar['scenario_m']['height_m'],[2/3,4/3])]
    podium['z_m']=-podium['height_m']
    # Keep every derived dimension with its own scope, source and working interval.
    # Nominal boxes are view measurements. Where perspective foreshortening cannot
    # determine a thickness or a rear wall, retain the old reading, without using it.
    def replace_axis(group,key,axis,mid,lo,hi,rule,refs,level='D'):
        b=box(group,key)
        assert 0 < lo <= mid <= hi,(group,key,mid,lo,hi)
        b.setdefault('adjustments',{})[axis]=dict(
            measured_projection=b[axis],rule=rule,sources=refs,
            prior_scenario=b['scenario_m'][axis],prior_level=b['levels'][axis])
        b[axis]=rounded(mid)
        b['levels'][axis]=level
        b['scenario_m'][axis]=[rounded(lo),rounded(hi)]
    def from_ratio(group,key,axis,base,base_axis,ratio,rule,refs,assume=True):
        a,b=base['scenario_m'][base_axis]
        lo,hi=(2/3,4/3) if assume else (1,1)
        replace_axis(group,key,axis,base[base_axis]*ratio,a*lo*ratio,b*hi*ratio,
            rule,refs,'D' if assume else base['levels'][base_axis])
    for name,keys in [('dashuifa_garden',['walk','crosswalk']),('guanshuifa_garden',['walk'])]:
        for k in keys:
            from_ratio(name,k,'height_m',box(name,'wall'),'height_m',SPEC[name]['ratios']['edge'],
                '铺装厚度按同组背景墙高 × edge。纵向图距只用于进深。',[cards[name]['model']['image']])
    from_ratio('yuanyingguan_base','pavement','height_m',box('yuanyingguan_base','outer'),'height_m',
        SPEC['yuanyingguan_base']['ratios']['paving_lip'],'铺地面略高于院坪，借外墙高与铺石厚比。',['src_0002'])
    tip=box('dashuifa_outlets','tip')
    for d in ('width_m','depth_m'):
        scale=SPEC['dashuifa_outlets']['ratios']['tip_diameter']
        a,b=tip['scenario_m'][d]
        replace_axis('dashuifa_outlets','tip',d,tip[d]*scale,a*scale,b*scale,
            '按投影线宽 × tip_diameter 作为管端外径，原投影已计入 D 级波动。',['src_0001'])
    outlets=cards['dashuifa_outlets']['model']
    pool=box('dashuifa_side_pools','pool')
    side=cards['dashuifa_side_pools']['model']
    fit=propose(cameras['15'],pool,box('dashuifa_towers','tower'),
                SPEC['dashuifa_side_pools']['profile_search'],get('edge-picks-15'),side['counts']['lobes'])
    side['profile_fit']=fit
    side['ratios'].update(fit['chosen'])
    print('Side basin · D',fit['chosen'],fit['rms_px'],'px on left')
    extra={}
    for label,field,ratio,group,axis in [
            ('内圈外露高','tip','high',tip,'height_m'),
            ('内圈东西半径','pool','inner_radius',pool,'width_m'),
            ('内圈南北半径','pool','inner_radius',pool,'depth_m'),
            ('外圈东西半径','pool','outer_radius',pool,'width_m'),
            ('外圈南北半径','pool','outer_radius',pool,'depth_m')]:
        r=outlets['ratios'][ratio]; low,high=group['scenario_m'][axis]
        extra[label]={'metres':rounded(r*group[axis]),'level':'D','scenario_m':[rounded(low*2*r/3),rounded(high*4*r/3)],
            'expression':field+'.'+axis+' × '+ratio,'sources':['src_0001','src_0043','src_0045','src_0047','src_0048']}
    outlets['additional_dimensions']=extra
    # Projected far edges lie above the ground. Constrain the stairs to the raised
    # dais instead of taking their entire vertical image span as two ground points.
    seat=box('guanshuifa_throne','seat')
    steps=box('guanshuifa_steps','steps')
    apron=box('guanshuifa_steps','apron')
    base=box('guanshuifa_screen','base')
    xy=seat['y_m']-seat['depth_m']/2
    def raised(name,key,v,base,rule):
        r=v/base['depth_m']
        lo,hi=base['scenario_m']['depth_m']
        replace_axis(name,key,'depth_m',v,lo*r*2/3,hi*r*4/3,rule,['src_0003','src_0014','src_0043'])
    raised('guanshuifa_steps','steps',xy-steps['y_m'],steps,'台阶由前缘止于座前。按本幅前后边透视变化与 ±1/3 试算。')
    raised('guanshuifa_steps','apron',base['depth_m']-xy,apron,'平台从座前接至屏座后沿。按本幅前后边透视变化与 ±1/3 试算。')
    from_ratio('guanshuifa_steps','apron','height_m',steps,'height_m',1,'水平面与前侧台阶顶齐。',['src_0003'],False)
    apron['y_m']=rounded(xy)
    apron['z_m']=0.
    bal=box('guanshuifa_steps','balustrade')
    bal['y_m']=apron['y_m']
    bal['z_m']=apron['height_m']
    gate=box('guanshuifa_gates','gate')
    from_ratio('guanshuifa_gates','stair','height_m',gate,'height_m',gate['z_m']/gate['height_m'],
        '侧阶最高一级与门槛对齐，按门洞高度同比变化。',['src_0003','src_0004'])
    # Combine the engraved frontage with the upper, south-facing palace plan.
    group='yuanyingguan_facade'
    overall=box(group,'front')
    middle=box(group,'centre')
    wing=box(group,'wing')
    plan=FIELD['palace_plan']
    sx=abs(plan['west_east'][1]-plan['west_east'][0])
    sy=abs(plan['north_south'][1]-plan['north_south'][0])
    pm=plan['pick_each_pm_px']*2
    target_depth=overall['width_m']*sy/sx
    rear=wing['y_m']+target_depth
    def extend(group,key,back,reason):
        b=box(group,key)
        v=back-b['y_m']
        # Envelope includes uncertainty of the common frontage, plan tracing,
        # and one D transfer allowance for mapping a diagram to built fabric.
        low,high=overall['scenario_m']['width_m']
        unit=overall['width_m']
        replace_axis(group,key,'depth_m',v,
            v*low/unit*(sy-pm)/(sx+pm)*sx/sy*2/3,
            v*high/unit*(sy+pm)/(sx-pm)*sx/sy*4/3,
            reason,['src_0002','src_0049'])
    for key in ['front','wing','centre','eave','wingCap']:
        extend(group,key,rear,'地样上图南北长 / 东西宽 × 第14幅主殿面宽，两翼前面为起点，背墙取齐。')
    palace='yuanyingguan_base'
    wall=box(palace,'outer')
    from_ratio(palace,'platform','width_m',wall,'width_m',1,'台基采用两侧外院墙对位的宽度。',['src_0002'],False)
    from_ratio(palace,'podium','width_m',overall,'width_m',1,'台座宽度同主殿，压边另以墙厚外放。',['src_0002'],False)
    extend(palace,'podium',rear+wall['depth_m'],'台座覆盖主殿后沿，余宽取院墙厚度。')
    extend(palace,'platform',rear+wall['depth_m']*2,'以后墙为界，留两道院墙厚的余量，不复原未知后院。')
    for name,row in cards.items():
        for k,b in row['model']['boxes'].items():
            for d,level in b['levels'].items():
                if 'adjustments' in b and d in b['adjustments']:continue
                if level=='D':
                    if name=='yuanyingguan_base' and k=='platform' and d=='height_m':
                        note='柱高 × rise_to_column。台基残高受后期剥落影响，按 D 级试算。'
                        sources=['src_0013','src_0016','src_0002']
                    elif name=='dashuifa_side_pools' and d=='width_m':
                        note='两侧外缘超出原画，以朝向中轴一侧的半宽估算，未将图框当作可见池边。'
                        sources=['src_0001']
                    elif name=='dashuifa_outlets':
                        note='外露长度按管端占位投影估算，内圈高为其 high 倍，均不含内部。'
                        sources=['src_0001','src_0021','src_0043','src_0045']
                    else:continue
                    b.setdefault('rules',{})[d]={'rule':note,'sources':sources}
    obs=evaluate(FIELD,box('dashuifa_wings','envelope'))
    def remnant(group,family,parts,note):
        c=cards[group]
        m=c['model']
        m['additional_dimensions']={obs[family][k]['label']:obs[family][k] for k in parts.split()}
        m['ruin_keys']={k:obs[family][k]['label'] for k in parts.split()}
        m['ruin_note']=note
        c['conflicts']=plus([*c['conflicts'],'../conflicts.md#remnants'])
    remnant('dashuifa_arch','arch','height head shaft spring gap sill',
        '正面照中券顶与翼宽之比小于版画。现状依现存轮廓，米制仍借版画合宽。两态轮廓差不能用来量算损失高度。')
    remnant('dashuifa_wings','arch','left right join curl',
        '两翼总宽暂沿用第 15 幅的控制框，柱残高由两张 CC 现状照的比例限定。左低右高，台脚只示可见部分。')
    remnant('guanshuifa_screen','ruins','near far end plinth endRise sideW sideH endWidth',
        '按中央石件核算两张 CC 照片。现状内侧屏心距中轴约 2.26 米，版画约 1.62 米。复位后的间距与原画分开处理，不能据此认定移动量。')
    remnant('guanshuifa_top','ruins','marker',
        '现状仅示左侧可见的一件，距左端柱的横距按 2013 年正面偏侧照片试算。高度与进深暂借版画轮廓。')
    # The following placements are only a registration of the three views.
    cam15=cameras['15']; y15=-cam15.y(PHOTOS['15']['site_plane']['v'])
    arch=box('dashuifa_arch','arch')
    shield=arch['y_m']+arch['depth_m']+y15
    y14=shield+arch['width_m']*SPEC['yuanyingguan_base']['ratios']['offset_behind_arch']-podium['y_m']
    layouts={'15':[0,rounded(y15),0,0],'14':[0,rounded(y14),rounded(terrace),0],
             '16':[0,-rounded(TIES['centre_to_south_m']),0,180]}
    cardarray=[]
    for name,c in cards.items():
        model=c['model']
        k=str(model['plate']);model['origin_xyz_yaw_deg']=layouts[k]
        main=next(iter(model['boxes'].values()))
        dim={i:deepcopy(main[i]) for i in ('width_m','height_m','depth_m','levels','scenario_m')}
        dim.update(source='src_0043' if name=='guanshuifa_screen' else model['image'],
            method='公开实物尺寸' if name=='guanshuifa_screen' else ('D 级推演复原' if name=='dashuifa_outlets' else 'B 级图像推导，分轴见 levels，误差见 scenario_m'),
            scope=model['reference_part'],scale_transfer='A' if k=='16' else 'D')
        c['reconstruction']['dimensions']=dim
        (DIR/(name+'.yaml')).write_text(yaml.safe_dump(c,allow_unicode=True,sort_keys=False,explicit_start=True,width=120))
        cardarray.append(yaml.safe_load((DIR/(name+'.yaml')).read_text()))
    cache=ROOT/'.build'
    (cache/'cards.json').write_text(json.dumps(cardarray,ensure_ascii=False))
    metadata={}
    for k,cam in cameras.items():
        p=PHOTOS[k];mat=cam.m.copy(); layout=layouts[k]
        pole=np.diag([-1.,-1.,1,1]) if layout[-1]==180 else np.eye(4)
        pole[:3,3]=layout[:3]
        metric=get('plate-'+k)
        metadata[k]={'plate':int(k),'name':p['name'],'source':p['source'],'image_size':p['pixels'],
            'matrix_world':(pole@mat).tolist(),'principal':p['principal'],'focal_px':p['focus_px'],
            'fov_x_deg':math.degrees(metric['cameraParameters']['horizontalFieldOfView']),
            'y_origin_m':layout[1],'local_datum_z_m':cam.shift,'axis_point':(pole@np.array([0,cam.y(p['site_plane']['v']) if k!='16' else 0,0,1])).tolist()[:3],
            'distance_trial_m':[rounded(f(abs(t.eye[1]) for t in tests[k])) for f in (min,max)]}
    (cache/'cameras.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2))
    print('Prepared',len(cardarray),'cards,',sum(len(c['model']['boxes']) for c in cards.values()),'envelopes. Origin offsets',layouts)

if __name__=='__main__': export_cards()
