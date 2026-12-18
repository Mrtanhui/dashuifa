import {cards,cameras,grades,ties,sources,pic,clean,get,icon,link,labels} from './data'
import type {Axis,Dimensions,Camera} from './data'

const panel=get<HTMLDialogElement>('panel')
const content=get('panelText')
const back=get<HTMLButtonElement>('back')
const fixed=(x:number)=>x.toFixed(2)
const range=(nums:number[])=>nums.map(fixed).join(' – ')
const badge=(level:string)=>'<span class="marker '+level+'">'+level+'</span>'
const paramLabels:Record<string,string>={
  arch:'券框',socle:'台座',backing:'后衬',envelope:'总轮廓',pier:'壁柱',connector:'连接段',wing:'侧翼',
  foundation:'墙脚',crown:'主冠',pinnacles:'侧冠',head:'狮首',bowls:'盘组',pool:'池缘',tower:'塔身',base:'基座',
  tip:'管端',body:'躯干',plinth:'底座',tree:'层树',bank:'树丛',crosswalk:'横向甬路',walk:'轴线甬路',wall:'墙身',
  urn:'前景树冠',platform:'台基',podium:'台脚',patio:'前庭',outer:'院墙',front:'正立面',centre:'中央体块',
  eave:'檐部',ridge:'屋脊',finial:'顶饰',lantern:'屋顶亭',spire:'小尖顶',window:'窗洞',door:'门洞',wingCap:'侧翼屋顶',
  portal:'门楼',disc:'圆饰',column:'石柱',central:'中央段',flanks:'侧段',small:'侧屏',end:'端部',
  cornice:'压檐',peak:'外端顶饰',intermediate:'中段顶饰',inner:'内侧顶饰',obelisk:'尖塔',steps:'台阶',apron:'平台',seat:'宝座',hood:'座背',
  pavement:'院坪铺石',balustrade:'台侧栏板',gate:'门',stair:'阶梯',hedge:'树篱',
}
function dialog(title:string,html:string,dir?:()=>void){
  get('panelTitle').textContent=title
  content.innerHTML=html
  back.hidden=!dir
  back.onclick=dir??null
  if(!panel.open)panel.showModal()
  get('close').focus({preventScroll:true})
  panel.scrollTop=0
}
get('close').onclick=()=>panel.close()
panel.addEventListener('click',e=>{if(e.target===panel&&e.clientX<panel.getBoundingClientRect().left)panel.close()})
function refs(ids:string[]){
  return ids.map(id=>{
    const r=sources[id]
    if(id==='src_0043')return '<div class="reference"><small>'+id+'　原书</small>'+clean(r.locator)+'<small>'+link(id,'清华附中作者简介')+'仅核对作者和题名。</small></div>'
    return '<div class="reference"><small>'+id+'　'+clean(r.creator)+'</small>'+link(id)+'<small>'+clean(r.locator)+(r.license_label?' · '+clean(r.license_label):'')+'</small></div>'
  }).join('')
}
function dimensions(box:Dimensions){
  const axes:Axis[]=['width_m','height_m','depth_m']
  return '<table><thead><tr><th>方向</th><th>依据</th><th>取值 / 米</th><th>试算范围 / 米</th></tr></thead><tbody>'+
    axes.map((key,i)=>'<tr><td>'+['宽','高','深'][i]+'</td><td>'+badge(box.levels[key])+'</td><td>'+fixed(box[key])+'</td><td>'+range(box.scenario_m[key])+'</td></tr>').join('')+'</tbody></table>'
}
const conflict='<p class="notice">每塔暂取 <strong>44 根</strong>，双塔共 88 个外露标记。这一合计不能证明另一份文献采用了同样的口径。</p>'+
  '<p>'+link('src_0021','圆明园管理处的景点说明')+'专述大水法，提到塔周四十四根铜管。鹿犬和双塔与第十五幅相符，因此优先采用。按单塔计是本版读法，统计范围尚待核实。</p>'+
  '<p>'+link('src_0032','北京市园林绿化局的文章')+'载八十八根，同文另有生肖喷泉的归属混用。颜家珍《中国园林的瑰宝——圆明园》第 63 页并列两种数字，尚无逐根可数的早期图像。</p>'+
  '<p>数量取自 C 级文字。'+link('src_0045','另一篇研究')+'提到内圈 8、外圈 28。本版只借用内圈数，外圈 36 为差额。分圈、尺寸与落点均属 D 级推演复原。实心占位不表示出水结构。</p>'
export function conflictPanel(){
  dialog('喷水铜管是 44 根还是 88 根？',conflict+'<h3>查核原文</h3>'+refs(['src_0021','src_0032','src_0043','src_0044','src_0045']))
}
export function card(id:string,meshLevel?:string,dir?:()=>void){
  const c=cards[id]
  const cam=cameras.find(v=>v.plate===c.plate)!
  const more=Object.entries(c.boxes).slice(1)
  const g=meshLevel??(id==='dashuifa_outlets'?'D':c.level)
  const shapeGrade=badge(c.level)+' 形制依据 · '+grades[c.level]+'　<span class="meta">置信度 '+Math.round(c.confidence*100)+'%</span>'
  dialog(c.name,
    '<p>'+shapeGrade+'</p><p class="meta">'+id+' · 置信度仅评价形制，不代表尺寸精度。</p>'+
    (g!==c.level?'<p>'+badge(g)+' 当前网格 · '+grades[g]+'</p>':'')+
    '<h3>现状与复原</h3><p>'+clean(c.present)+'</p>'+(c.ruin_note?'<p class="notice">D 级推演复原 · '+clean(c.ruin_note)+'</p>':'')+'<p>'+clean(c.shape)+'</p>'+ 
    '<div class="source-preview"><img src="'+pic(c.plate,'thumb')+'" alt="">'+link(cam.source,labels[c.plate]+' · '+cam.name)+'</div>'+
    '<h3>'+(c.ruin_note?'复原参照 · ':'')+clean(c.dims.scope)+'</h3>'+dimensions(c.dims)+
    '<p class="meta">A 为实物公开数字，B 为图像推导，D 为推演复原。'+(c.dims.scale_transfer==='D'?'本幅缺少实测标尺，米制转接另含 D 级假设。':'以中央屏心实物为比例尺。')+'表中是参考体块的包络，范围来自敏感性试算。</p>'+
    (more.length?'<details><summary>其余 '+more.length+' 组参考尺寸</summary>'+more.map(([k,v])=>'<p>'+clean(paramLabels[k]??k)+' <small>'+k+'</small></p>'+dimensions(v)).join('')+'</details>':'')+
    (Object.keys(c.extra).length?'<details><summary>'+(id==='dashuifa_outlets'?'内外圈外露尺寸':'现状照片比例换算')+' · D 级推演复原</summary><table><thead><tr><th>部位</th><th>取值 / 米</th><th>试算范围 / 米</th></tr></thead><tbody>'+Object.entries(c.extra).map(([k,v])=>'<tr><td>'+clean(k)+'</td><td>'+fixed(v.metres)+'</td><td>'+range(v.scenario_m)+'</td></tr>').join('')+'</tbody></table>'+(id==='dashuifa_outlets'?'':'<p class="meta">按现状照片可见比例取值。与版画的差异不等于石材的实际移位或损失。</p>')+'</details>':'')+
    '<h3>材料依据</h3><p>'+clean(c.material)+'</p>'+
    '<h3>D 级推演复原</h3><p>石纹、铜器色泽、瓦色和植被配色用于辨识表面。原色未经实物测定，开启「只看 A/B」可移除推演着色。</p><p>'+clean(c.assumption)+'</p><p class="notice">待核实　'+clean(c.unknown)+'</p>'+
    (id==='dashuifa_outlets'||id==='dashuifa_towers'||id==='dashuifa_side_pools'?'<details><summary>44 与 88 的记载分歧</summary>'+conflict+'</details>':'')+
    '<h3>原始依据</h3>'+refs([c.main,...c.sources.filter(s=>s!==c.main)]),dir)
}
export function directory(active:Camera){
  const groups=[active,...cameras.filter(c=>c.plate!==active.plate)]
  dialog('构件依据','<p>复原模型共 '+Object.keys(cards).length+' 组构件。字母表示形制的主要依据，点开可按宽、高、深分别核对尺寸来源。</p>'+
    groups.map(cam=>'<h3>'+cam.name+'</h3>'+Object.entries(cards).filter(([,c])=>c.plate===cam.plate)
      .map(([id,c])=>'<button class="item" data-card="'+id+'">'+badge(c.level)+clean(c.name)+(id==='dashuifa_outlets'?'<small>外形 D</small>':'')+'<i>'+icon('chevron')+'</i></button>').join('')).join('')+
      '<p class="meta">卷尾铜兽缺少可靠定形和定位，留在证据库，未生成网格。</p>')
  content.querySelectorAll<HTMLButtonElement>('[data-card]').forEach(b=>b.onclick=()=>{
    const y=panel.scrollTop
    card(b.dataset.card!,undefined,()=>{directory(active);panel.scrollTop=y;content.querySelector<HTMLButtonElement>('[data-card="'+b.dataset.card+'"]')!.focus({preventScroll:true})})
  })
}
export function gradePanel(){
  dialog('证据分级','<p>着色依据取自可见网格。可以点选模型，或从「构件依据」查看每组尺寸。</p>'+
    Object.entries({A:'现存实物、残迹或公开实物数字。',B:'清宫铜版画、早期照片等一手图像或档案。',C:'有署名、可定位的研究或机构说明。',D:'推演复原。按图中同类构件或比例假设补足，尚无直接证据。'})
      .map(([g,t])=>'<p>'+badge(g)+'　'+t+'</p>').join('')+
    '<p class="notice">「只看 A/B」按网格的形制来源筛选。保留的体块仍可能使用 D 级厚度、位置或尺度转接。表面配色、纹样深度属 D 级，筛选时回到中性色。铜管数取 C 级记载，外形与排列属 D 级，开启筛选后隐藏。现状池沿的断口位置也标作 D 级。</p>')
}
export function method(cam:Camera){
  const r=cam.reference,a=cam.accuracy
  const deviation=(n:number)=>(n*100/cam.image_size[0]).toFixed(3)+'%（'+fixed(n)+' px）'
  const e='edges' in a?a.edges:null
  const edgeReport=e?'<details><summary>第十五幅的 40 处轮廓复核</summary>'+
    '<p>分别检查横向和纵向轮廓。侧池边缘在画框外有缺失，只能推演。表中左、右池的偏差分别保留在项目对照图中。</p>'+
    '<table><thead><tr><th>部位</th><th>读数</th><th>均方根</th><th>最大值</th></tr></thead><tbody>'+
    e.groups.map(g=>'<tr><td>'+clean(g.name)+'</td><td>'+g.samples+'</td><td>'+deviation(g.rms_x_px)+'</td><td>'+deviation(g.max_x_px)+'</td></tr>').join('')+
    '<tr><td>侧池前缘</td><td>'+e.front.samples+'</td><td>'+deviation(e.front.rms_y_px)+'</td><td>'+deviation(e.front.max_y_px)+'</td></tr></tbody></table>'+
    '<p class="meta">百分数以原图宽度为分母，括号内为原画像素。前四组比较横坐标，末组比较纵坐标。左池九个读数用于选择池沿体块，右池按中轴镜像。这些偏差只表示与版画的吻合程度。</p></details>':''
  dialog('标定与尺度','<h3>'+labels[cam.plate]+' · '+cam.name+'</h3>'+
    '<a href="'+clean(sources[cam.source].url)+'" target="_blank" rel="noopener noreferrer"><img class="thumb" src="'+pic(cam.plate,'thumb')+'" alt="'+labels[cam.plate]+'公版原图"></a>'+
    '<p>以 fSpy 单消失点模式配准。'+clean(cam.vp_note)+'原图 '+cam.image_size.join(' × ')+' 像素。焦距采用 '+cam.focal_px+' 像素，按 36 毫米画幅宽折算约 '+fixed(cam.lens_mm)+' 毫米。</p>'+
    '<details><summary>相机假设与八点偏差</summary><p>'+clean(cam.focus_reason)+' 焦距试算 '+range(cam.focus_range)+' 像素。主点取轴线与地平线交点向右下各约两像素，避免单点求解退化。</p>'+
    '<table><thead><tr><th>位置</th><th>原图像素</th><th>偏差 / 幅宽</th></tr></thead><tbody>'+
    a.landmarks.map(m=>'<tr><td>'+m.label+'</td><td>'+m.target.join(', ')+'</td><td>'+deviation(m.error_px)+'</td></tr>').join('')+'</tbody></table></details>'+
    '<p>复原模型八点投影的均方根偏差为 <strong>'+deviation(a.rms_px)+'</strong>，最大 '+deviation(a.max_px)+'。取点参与了构图，不能据此判断实物尺寸精度。</p>'+edgeReport+
    '<p class="notice">'+badge(r.level)+'　'+clean(r.label)+'约 '+fixed(r.metres)+' 米。试算范围 '+range(r.scenario_m)+' 米。'+(r.level==='D'?'按图转接，属 D 级推演复原。':'采用公开的实物数字。')+'</p>'+
    '<h3>三幅图怎样统一尺度</h3>'+
    '<p>颜家珍《中国园林的瑰宝——圆明园》第 64 页首段记载中央屏心宽 1.14、高 2.20、厚 0.63 米。暂按 ±0.05、±0.10、±0.06 米试算。第十六幅以这块石件的宽度为标尺。</p>'+
    '<p class="meta">出版社和出版年待核。'+link('src_0043','清华附中作者简介')+'可核对作者与题名。所列 2007 年为获奖年份。</p>'+
    '<p>第十五、十四幅暂缺可以直接量取的建筑边长。以 '+link('src_0047','公开地图的两端景点')+'间距 '+fixed(ties.north_to_south_m)+' 米，结合'+link('src_0048','西洋楼平面示意图')+'作 D 级转接。示意图自带图尺折算出 '+fixed(ties.ruler_axis_m)+' 米，差值已纳入上界试算。地图点不是建筑边角。</p>'+
    '<p>B 级图像推导可给出轮廓比例，绝对尺寸还受标尺、焦距、取点和遮挡影响。这里的范围是换用不同假设得到的结果，实际误差可能更大。</p>'+
    '<h3>水流 · D 级推演复原</h3><p>水线依第十五幅的水景和园方说明设置。每塔 44 根管口、狮首七级盘、鹿角八股与十犬向鹿喷水分别计数。塔顶水花的分支和水帘采样不计为额外管口。按重力绘制水线，喷高、速度、落点及波纹未经实测。开启系统「减少动态效果」时定格水流。</p>'+
    '<h3>画面范围</h3><p>定机位单独显示本幅主体。选择「全轴线」可检查三组体块的相对位置，接合处与前后间距暂按 D 级推演复原。现状仅概括可辨的残存部分。</p>'+
    '<p>本版只表现可见外表面。地下管网、喷嘴内部、排水、锚固等均在范围外。固定画面采用 Blender 同机位渲染，旋转、着色和筛选使用实时三维模型。</p>'+
    '<p class="meta">地图数据 © OpenStreetMap contributors · <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">ODbL 1.0</a>。平面图由 Maximilian Dörrbecker 绘制，CC BY-SA 2.5，仅供研究比对。版画图源为 Wikimedia Commons 公有领域版本。</p>')
}
