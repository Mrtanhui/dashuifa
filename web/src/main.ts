import './style.css'
import {get,pic,cameras,labels,titles,link,icon} from './data'
import {card,method,conflictPanel,gradePanel,directory} from './panel'
import {Viewer} from './viewer'
import {magnification,magnified,resetZoom} from './magnify'
import type {Filters} from './viewer'

const frame=get('frame'), studio=get('studio'), views=get('views')
const render=get<HTMLImageElement>('render'),plate=get<HTMLImageElement>('plate')
const slider=get<HTMLInputElement>('opacity'), colors=get<HTMLInputElement>('colors'), only=get<HTMLInputElement>('only')
const f:Filters={mode:'restored',whole:false,colored:false,only:false}
let showFlow=true
let camera=cameras[0],viewer:Viewer|undefined,locked=true
const buttons=(sel:string)=>document.querySelectorAll<HTMLInputElement|HTMLButtonElement>(sel)
const press=(id:string,on:boolean)=>get(id).setAttribute('aria-pressed',String(on))
const pct=()=>Number(slider.value)
document.querySelectorAll<HTMLElement>('[data-icon]').forEach(el=>el.innerHTML=icon(el.dataset.icon!))
function hint(){
  const mobile=matchMedia('(max-width:600px)').matches||navigator.maxTouchPoints>0
  const label=f.whole?'全轴线 · 推演复原':!locked?'自由视角':pct()===100?'铜版画原图':pct()?'同机位叠图':f.colored||f.only?'标定机位 · 三维':'同机位渲染'
  if(get('viewtype').textContent!==label)get('viewtype').textContent=label
  if(viewer){
    get('gesture').textContent=pct()===100?'调低透明度可查看模型':mobile?'拖动旋转 · 双指缩放 · 点选构件':'拖动旋转　·　滚轮缩放　·　点选构件查看依据'
  }
  if(magnified())get('gesture').textContent='两层同步放大 · 拖动查看局部'
  else if(document.body.classList.contains('large')&&viewer)get('gesture').textContent='按 ＋ 同步放大两层图'
  const water=!!viewer&&f.mode==='restored'&&(f.whole||camera.plate===15)&&!f.only&&!f.colored&&pct()<100
  get('flow').hidden=!water
  press('flow',showFlow)
  viewer?.waterMode(water&&showFlow,locked&&!f.whole)
  frame.toggleAttribute('data-flat',!viewer||pct()===100)
  studio.toggleAttribute('data-overlay',pct()>0)
  get('scope').textContent=f.only?'形制 A/B · 尺寸含 D 级推演复原':'含 D 级推演复原'
}
function blend(n:number){
  slider.value=String(n)
  slider.style.setProperty('--value',n+'%')
  plate.style.opacity=String(n/100)
  plate.setAttribute('aria-hidden',String(n===0))
  get('percentage').textContent=n+'%'
  slider.setAttribute('aria-valuetext','铜版画 '+n+'%，模型 '+(100-n)+'%')
  press('half',n===50)
  hint()
}
function update(){
  render.hidden=!locked||f.whole||f.colored||f.only
  render.setAttribute('aria-hidden',String(render.hidden||pct()===100))
  press('whole',f.whole)
  press('restored',f.mode==='restored')
  press('ruins',f.mode==='ruins')
  colors.checked=f.colored
  only.checked=f.only
  get('legend').hidden=!f.colored
  get('title').textContent=f.whole?'西洋楼中轴':titles[camera.plate]
  get('series').textContent=f.whole?'远瀛观 · 大水法 · 观水法':'西洋楼铜版画 · '+labels[camera.plate]
  viewer?.filter(f)
  hint()
}
function position(all=false,n=0){
  resetZoom()
  f.whole=all
  locked=!all
  viewer?.setCamera(camera,all)
  blend(n)
  update()
}
function overlay(n:number){
  if(!locked||f.whole)position(false,n)
  else blend(n)
  render.setAttribute('aria-hidden',String(render.hidden||pct()===100))
}
function unlock(){
  if(!locked)return
  locked=false
  blend(0)
  update()
}
function changeState(keepPlate=false){
  render.src=pic(camera.plate,f.mode)
  render.alt=titles[camera.plate]+(f.mode==='ruins'?' · 残迹模型':' · 复原模型')
  if(!keepPlate&&pct()===100)blend(0)
  update()
}
const notes:Record<number,[string,string,string]>={
  15:['记载分歧','喷水铜管有 44 根和 88 根两种记载。模型暂依园方说明，<strong>每塔取 44 根</strong>。','查看两种记载'],
  14:['尺度待核','远瀛观正面轮廓取自第十四幅。庭院宽度约 <strong>'+cameras[1].reference.metres.toFixed(2)+' 米</strong>，由地图与示意图转接，属 D 级推演复原。','查看尺度依据'],
  16:['实物标尺','观水法以中央石屏为标尺。文献记载屏心宽 <strong>'+cameras[2].reference.metres.toFixed(2)+' 米</strong>，指中间一件，不含台座。','查看石屏依据'],
}
function choose(i:number){
  camera=cameras[i]
  const k=camera.plate, [w,h]=camera.image_size
  frame.style.aspectRatio=w+' / '+h
  studio.style.setProperty('--ratio',String(w/h))
  get('count').textContent='0'+(i+1)+' / 03'
  Array.from(views.children).forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
  const [label,note,why]=notes[k]
  get('noteTag').textContent=label
  get('annotation').innerHTML=note
  get('why').innerHTML=why+'<i>'+icon('arrow')+'</i>'
  get('why').onclick=k===15?conflictPanel:k===16?()=>card('guanshuifa_screen'):()=>method(camera)
  get('credit').innerHTML='图源　'+link(camera.source,'《'+titles[k]+'》')+' · Wikimedia Commons · 公有领域'
  plate.src=pic(k,'plate')
  plate.alt='清宫西洋楼铜版画'+labels[k]+'《'+titles[k]+'》'
  position(false,pct())
  changeState(true)
}
for(const [i,cam]of cameras.entries()){
  const b=document.createElement('button')
  b.className='shot'
  b.id='view'+(i+1)
  b.innerHTML='<img draggable="false" alt="" src="'+pic(cam.plate,'thumb')+'"><span><strong>'+cam.name+'</strong><small>'+labels[cam.plate]+'</small></span><i>'+icon('tick')+'</i>'
  b.onclick=()=>choose(i)
  views.append(b)
}
let savedOffset=0
function enlarge(enabled:boolean){
  if(enabled)savedOffset=window.scrollY
  document.body.classList.toggle('large',enabled)
  resetZoom()
  hint()
  press('expand',enabled)
  const b=get('expand')
  b.innerHTML='<i>'+icon(enabled?'reduce':'expand')+'</i>'
  b.title=enabled?'退出放大':'放大审阅'
  b.setAttribute('aria-label',b.title)
  document.querySelectorAll<HTMLElement>('header,.heading,aside,footer').forEach(e=>e.inert=enabled)
  b.focus({preventScroll:true})
  if(!enabled)window.scrollTo(0,savedOffset)
}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!get<HTMLDialogElement>('panel').open&&document.body.classList.contains('large'))enlarge(false)
})
get('expand').onclick=()=>enlarge(!document.body.classList.contains('large'))
get('restored').onclick=()=>{f.mode='restored';changeState()}
get('ruins').onclick=()=>{f.mode='ruins';changeState()}
get('reset').onclick=()=>position()
get('flow').onclick=()=>{showFlow=!showFlow;hint()}
get('whole').onclick=()=>position(!f.whole)
get('directory').onclick=()=>directory(camera)
get('method').onclick=()=>method(camera)
get('levels').onclick=gradePanel
get('modelOnly').onclick=()=>overlay(0)
get('plateOnly').onclick=()=>overlay(100)
get('half').onclick=()=>overlay(50)
slider.oninput=()=>overlay(pct())
colors.onchange=()=>{f.colored=colors.checked;if(pct()===100)blend(0);update()}
only.onchange=()=>{f.only=only.checked;if(pct()===100)blend(0);update()}
window.addEventListener('resize',hint)
function controls(on:boolean){
  buttons('[data-requires-3d]').forEach(el=>el.disabled=!on)
}
function fallback(){
  controls(false)
  viewer=undefined
  f.only=f.colored=false
  get('canvas').hidden=true
  get('gesture').textContent='三维暂不可用 · 可切换模型和叠图'
  document.body.dataset.state='flat'
  position(false,pct())
}
// Local review shortcuts. Only accept the three known plates and fixed controls.
function readView(){
  const target=location.hash.match(/^#(15|14|16)(?:-(50|100|ruins))?$/)
  const index=target?cameras.findIndex(c=>String(c.plate)===target[1]):0
  f.mode=target?.[2]==='ruins'?'ruins':'restored'
  f.only=f.colored=false
  slider.value=f.mode==='ruins'?'0':(target?.[2]??'0')
  choose(index)
}
async function init(){
  magnification(()=>{if(!locked||f.whole)position(false,pct())},hint)
  readView()
  window.addEventListener('hashchange',readView)
  controls(false)
  try{
    const engine=new Viewer(unlock,card)
    await engine.load()
    viewer=engine
    controls(true)
    position(false,pct())
    get('canvas').addEventListener('webglcontextlost',fallback,{once:true})
    document.body.dataset.state='ready'
  }catch(e){
    console.warn('三维模式未启动',e)
    fallback()
  }
}
init()
