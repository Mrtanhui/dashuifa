// Magnification transforms a single sheet containing BOTH layers. It never edits the camera.
import {get} from './data'

const frame=get('frame'), sheet=get('sheet'), surface=get('surface')
const scales=[1,1.5,2,3,4]
let index=0, x=0,y=0
export function magnified(){return index>0}
function pan(){
  const scale=scales[index]
  frame.style.setProperty('--mag',String(scale))
  const w=Math.max(0,(sheet.clientWidth*scale-frame.clientWidth)/2)
  const h=Math.max(0,(sheet.clientHeight*scale-frame.clientHeight)/2)
  x=Math.max(-w,Math.min(x,w))
  y=Math.max(-h,Math.min(y,h))
  sheet.style.transform=index?'translate('+x+'px,'+y+'px) scale('+scale+')':'none'
}
export function resetZoom(){
  index=0
  move()
}
function move(){
  frame.toggleAttribute('data-zoom',index>0)
  pan()
  get('zoomScale').textContent=scales[index]+'×'
  get<HTMLButtonElement>('zoomOut').disabled=index===0
  get<HTMLButtonElement>('zoomIn').disabled=index===scales.length-1
  get('tip').hidden=true
}
export function magnification(lock:()=>void,notify:()=>void){
  const go=(next:number)=>{
    if(next<0||next>=scales.length)return
    if(!index&&next)lock()
    x*=scales[next]/scales[index]
    y*=scales[next]/scales[index]
    index=next
    move()
    notify()
  }
  get('zoomIn').onclick=()=>go(index+1)
  get('zoomOut').onclick=()=>go(index-1)
  get('zoomScale').onclick=()=>go(0)
  let id=-1,previousX=0,previousY=0
  for(const name of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'] as const){
    surface.addEventListener(name,(e:PointerEvent)=>{
      if(!index)return
      e.stopImmediatePropagation()
      if(e.type==='pointerdown'&&e.isPrimary){
        surface.setPointerCapture(e.pointerId)
        id=e.pointerId
        previousX=e.clientX
        previousY=e.clientY
      }else if(e.type==='pointermove'&&e.pointerId===id){
        x+=e.clientX-previousX
        y+=e.clientY-previousY
        previousX=e.clientX
        previousY=e.clientY
        pan()
      }else if(e.pointerId===id)id=-1
    },true)
  }
  surface.addEventListener('wheel',e=>{
    if(!document.body.classList.contains('large')||e.ctrlKey)return
    e.stopImmediatePropagation()
    e.preventDefault()
    go(index+(e.deltaY<0?1:-1))
  },{capture:true,passive:false})
  surface.addEventListener('keydown',e=>{
    if(!document.body.classList.contains('large'))return
    if(['+','=','-','_'].includes(e.key)){
      e.stopImmediatePropagation()
      e.preventDefault()
      go(index+(['+','='].includes(e.key)?1:-1))
    }else if(index&&e.key.startsWith('Arrow')){
      e.stopImmediatePropagation()
      e.preventDefault()
      x+=e.key==='ArrowRight'?-40:e.key==='ArrowLeft'?40:0
      y+=e.key==='ArrowUp'?40:e.key==='ArrowDown'?-40:0
      pan()
    }
  },true)
  new ResizeObserver(pan).observe(frame)
  resetZoom()
}
