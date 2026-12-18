"""Single-image ruler checks. No photogrammetry, inferred intrinsics or raw photos in the app."""
from survey import get,put


def evaluate(field, width):
    raw=get('photo-references')
    pics=raw['screen']
    assert raw['reference']==field['stone']['source']
    pad=field['stone']['measurements']
    def span(row,key):return abs(row[key][1]-row[key][0])
    dims={}
    for key,(label,axis,n) in raw['measures'].items():
        estimates={}
        for sid in (pics['primary'],pics['check']):
            pic=pics[sid]
            if key not in pic:continue
            a=span(pic,key);b=span(pic,axis)
            ref,_,e=pad[axis]
            delta=2*pic['pick_each_pm_px']
            # The two extents can be affected by opposite endpoint errors.
            mid=a*ref/b/n
            low=(a-delta)*(ref-e)/(b+delta)/n
            high=(a+delta)*(ref+e)/(b-delta)/n
            assert 0<low<mid<high
            estimates[sid]=dict(reference_axis=axis,observed=a,reference=b,divisor=n,
                metres=round(mid,5),pick_and_reference_m=[round(low,5),round(high,5)])
        primary=next(iter(estimates))
        low=min(x['pick_and_reference_m'][0] for x in estimates.values())
        high=max(x['pick_and_reference_m'][1] for x in estimates.values())
        # A displaced, tilted or partly covered surface requires a D transfer.
        chosen=estimates[primary]
        r=chosen['observed'];q=chosen['reference']
        rule=f'{primary} 的 {r} / {q} × 中央屏心' + ('实宽' if axis=='width_m' else '实高')
        if n>1:rule+=' ÷ '+str(n)
        dims[key]=dict(label=label,metres=chosen['metres'],scenario_m=[round(low*2/3,5),round(high*4/3,5)],
            level='D',source_level='A',state='ruins',sources=[*estimates,raw['reference']],
            estimates=estimates,expression=rule+'。两次取边包络另作非共面 ±1/3 试算。')
        if len(estimates)==1:dims[key]['expression']=rule+'。单张斜视照片，非共面另作 ±1/3 试算。'
    shape={}
    for sid in (raw['arch']['primary'],raw['arch']['check']):
        row=raw['arch'][sid]
        a=span(row,'outer');d=2*row['pick_each_pm_px']
        shape[sid]={}
        for part in raw['arch_measures']:
            x=span(row,part)
            shape[sid][part]=[round(v,5) for v in (x/a,(x-d)/(a+d),(x+d)/(a-d))]
    assert all(dims['near']['metres']<dims[k]['metres'] for k in ['far','end'])
    assert dims['marker']['metres']>dims['endWidth']['metres']/2
    arch={}
    low,high=width['scenario_m']['width_m']
    primary=raw['arch']['primary']
    for part,label in raw['arch_measures'].items():
        ratio=shape[primary][part][0]
        lo=min(row[part][1] for row in shape.values())
        hi=max(row[part][2] for row in shape.values())
        # Absolute span comes from a D transfer, the two contemporary photos control only proportions.
        a=span(raw['arch'][primary],part);b=span(raw['arch'][primary],'outer')
        arch[part]=dict(label=label,metres=round(ratio*width['width_m'],5),
            scenario_m=[round(lo*low*2/3,5),round(hi*high*4/3,5)],level='D',source_level='A',
            state='ruins',sources=[*shape,'src_0001','src_0047','src_0048'],
            ratios={s:shape[s][part] for s in shape},
            expression=f'{primary} 的 {a} / {b} × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。')
    result=dict(ruins=dims,arch=arch,arch_ratios=shape)
    put('photo-checks',result)
    return result
