import {
  BufferGeometry, DirectionalLight, Fog, HemisphereLight, Matrix4, Mesh, MeshStandardMaterial,
  PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, Quaternion, Raycaster, Scene, Vector2, Vector3, WebGLRenderer,
} from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {finish} from './stone'
import {Water} from './water'
import {asset,cards,get} from './data'
import type {Camera,Mode} from './data'

export type Filters={mode:Mode,colored:boolean,only:boolean,whole:boolean}
const clamp=(x:number,low:number,high:number)=>Math.max(low,Math.min(high,x))
const makeMatrix=(rows:number[][])=>new Matrix4().fromArray(rows.flat()).transpose()
const up=new Vector3(0,1,0)
type Piece=Mesh<BufferGeometry,MeshStandardMaterial>
const palette:Record<string,number>={white:0xf3f2ec,A:0x6cbf92,B:0x6eaee4,C:0xedb947,D:0x91959a}
const mats=Object.fromEntries(Object.entries(palette).map(([k,color])=>[k,new MeshStandardMaterial({color,roughness:1})]))
const ray=new Raycaster()

async function binary(path:string){
  const url=asset(path)
  if(url.startsWith('data:')){
    const decoded=atob(url.slice(url.indexOf(',')+1))
    const bytes=Uint8Array.from(decoded,s=>s.charCodeAt(0))
    if(url.startsWith('data:application/gzip;')){
      const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
      return new Response(stream).arrayBuffer()
    }
    return bytes.buffer
  }
  const r=await fetch(url)
  if(!r.ok)throw Error('模型读取失败，'+r.status)
  return r.arrayBuffer()
}

export class Viewer{
  private scene=new Scene()
  private camera=new PerspectiveCamera(42,1,.05,400)
  private light=new DirectionalLight(0xfff5e5,2.16)
  private renderer:WebGLRenderer
  private obj:Piece[]=[]
  private surfaceMats=new Map<Piece,MeshStandardMaterial>()
  private canvas=get<HTMLCanvasElement>('canvas')
  private surface=get('surface')
  private tip=get('tip')
  private start=new Vector3()
  private rotation=new Quaternion()
  private centre=new Vector3()
  private heading=0
  private pitch=0
  private factor=1
  private plate=15
  private pending=false
  private water?:Water
  private wet=false
  private fixed=true
  private onscreen=true
  private clock=0
  private last=0
  private lastDraw=0
  private motion=matchMedia('(prefers-reduced-motion: reduce)')
  private reduced=this.motion.matches
  private ground=new Mesh(new PlaneGeometry(520,520),new MeshStandardMaterial({color:0x87906f,roughness:1}))
  constructor(private unlock:()=>void,private select:(id:string,level:string)=>void){
    const gl=this.canvas.getContext('webgl2',{antialias:true,alpha:true,powerPreference:'low-power'})
    if(!gl)throw Error('当前浏览器未提供 WebGL 2')
    this.renderer=new WebGLRenderer({canvas:this.canvas,antialias:true,alpha:true,context:gl})
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,2))
    this.renderer.shadowMap.enabled=true
    this.renderer.shadowMap.type=PCFSoftShadowMap
    this.renderer.shadowMap.autoUpdate=false
    this.scene.fog=new Fog(0xd6e0da,96,350)
    this.scene.add(new HemisphereLight(0xf0f5ff,0xddd2bd,1.87))
    const light=this.light
    light.castShadow=true
    light.shadow.mapSize.set(2048,2048)
    light.shadow.bias=-.00018
    light.shadow.normalBias=.012
    this.scene.add(light,light.target)
    this.ground.rotation.x=-Math.PI/2
    this.ground.position.y=-.025
    this.ground.receiveShadow=true
    this.scene.add(this.ground)
  }
  async load(){
    const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    await Promise.all(['restored','ruins'].map(async mode=>{
      const doc=await loader.parseAsync(await binary('models/'+mode+'.glb'),'')
      doc.scene.traverse(o=>{
        if(!(o instanceof Mesh))return
        const id=o.userData.evidence_id
        if(!cards[id]||!mats[o.userData.evidence_level]||o.userData.state!==mode)throw Error('证据属性不完整')
        o.castShadow=true
        o.receiveShadow=true
        if(o.userData.finish_level==='D'&&o.geometry.attributes.color){
          this.surfaceMats.set(o as Piece,finish(o.material as MeshStandardMaterial))
        }else o.material=mats.white
        this.obj.push(o as Piece)
      })
      this.scene.add(doc.scene)
    }))
    this.scene.updateMatrixWorld(true)
    this.water=new Water(this.obj)
    this.canvas.dataset.flowStats=JSON.stringify(this.water.stats)
    this.motion.addEventListener('change',ev=>{
      this.reduced=ev.matches
      this.last=0
      this.draw()
    })
    document.addEventListener('visibilitychange',()=>{this.last=0;this.draw()})
    if('IntersectionObserver' in window)new IntersectionObserver(entries=>{
      this.onscreen=entries[0].isIntersecting
      this.last=0
      if(this.onscreen)this.draw()
    }).observe(this.canvas)
    this.canvas.dataset.nodes=String(this.obj.length)
    this.listen()
    const resize=()=>{
      const {clientWidth:width,clientHeight:height}=this.canvas
      this.renderer.setSize(Math.max(1,Math.round(width)),Math.max(1,Math.round(height)),false)
      this.draw()
    }
    new ResizeObserver(resize).observe(this.canvas)
    resize()
  }
  setCamera(c:Camera,whole:boolean){
    this.plate=c.plate
    this.heading=this.pitch=0
    this.factor=1
    const eye=this.camera
    if(whole){
      this.centre.set(0,3,0)
      eye.position.set(68,78,75)
      eye.lookAt(this.centre)
      eye.aspect=c.image_size[0]/c.image_size[1]
      eye.updateProjectionMatrix()
    }else{
      const [x,y,z]=c.axis_point
      // Orbit pivot affects navigation only. The initial camera is the Blender export.
      this.centre.set(x,z+({15:5,14:6,16:1.65}[c.plate]??0),-y)
      makeMatrix(c.world_three).decompose(eye.position,eye.quaternion,eye.scale)
      eye.projectionMatrix.copy(makeMatrix(c.projection))
      eye.projectionMatrixInverse.copy(eye.projectionMatrix).invert()
    }
    this.start.copy(eye.position).sub(this.centre)
    this.rotation.copy(eye.quaternion)
    const size=whole?65:(c.plate===16?19:42)
    this.light.target.position.copy(this.centre)
    this.light.position.copy(this.centre).add(new Vector3(-43,38,31))
    Object.assign(this.light.shadow.camera,{left:-size,right:size,top:size,bottom:-size,near:.05,far:156})
    this.light.shadow.camera.updateProjectionMatrix()
    this.ground.position.y=-.025
    this.renderer.shadowMap.needsUpdate=true
    this.orient()
  }
  filter(f:Filters){
    const ids=new Set<string>()
    for(const o of this.obj){
      const {state,evidence_level:level,plate,evidence_id:id}=o.userData
      o.visible=state===f.mode&&!(f.whole&&o.name.endsWith('backdrop'))&&(f.whole||plate===this.plate)&&(!f.only||level==='A'||level==='B')
      o.material=f.colored?mats[level]:f.only?mats.white:(this.surfaceMats.get(o)??mats.white)
      if(o.visible)ids.add(id)
    }
    this.canvas.dataset.visible=Array.from(ids).sort().join(',')
    this.canvas.dataset.state=f.mode
    this.canvas.dataset.plate=f.whole?'all':String(this.plate)
    this.renderer.shadowMap.needsUpdate=true
    this.tip.hidden=true
    this.draw()
  }
  private orient(){
    const base=Math.asin(this.start.y/this.start.length())
    this.pitch=clamp(this.pitch,.009-base,Math.PI/2-.018-base)
    this.factor=clamp(this.factor,.24,2.35)
    const right=new Vector3(1,0,0).applyQuaternion(this.rotation)
    const q=new Quaternion().setFromAxisAngle(up,this.heading).multiply(new Quaternion().setFromAxisAngle(right,-this.pitch))
    this.camera.position.copy(this.start).applyQuaternion(q).multiplyScalar(this.factor).add(this.centre)
    this.camera.quaternion.copy(q).multiply(this.rotation)
    this.camera.updateMatrixWorld(true)
    this.draw()
  }
  waterMode(active:boolean,fixed:boolean){
    if(this.wet===active&&this.fixed===fixed)return
    this.wet=active
    this.fixed=fixed
    this.last=0
    this.draw()
  }
  private dirty=true
  private draw(changed=true){
    if(changed){this.dirty=true;this.water?.invalidate()}
    if(this.pending||this.canvas.hidden)return
    this.pending=true
    requestAnimationFrame(time=>{
      this.pending=false
      if(this.canvas.hidden)return
      const play=this.wet&&this.onscreen&&!document.hidden&&!this.reduced
      if(!this.dirty&&(!play||time-this.lastDraw<30)){
        if(play)this.draw(false)
        return
      }
      this.dirty=false
      this.lastDraw=time
      if(this.wet&&this.water){
        if(play&&this.last)this.clock+=Math.min(90,time-this.last)*.001
        this.last=time
        this.water.render(this.renderer,this.scene,this.camera,this.reduced?1.472:this.clock,this.fixed)
      }else this.renderer.render(this.scene,this.camera)
      this.canvas.toggleAttribute('data-over',this.wet&&this.fixed)
      this.canvas.dataset.flow=!this.wet?'off':this.reduced?'still':'running'
      this.canvas.dataset.drawn=String(this.renderer.info.render.frame)
      if(play)this.draw(false)
    })
  }
  private pick(x:number,y:number){
    if(this.surface.parentElement?.hasAttribute('data-flat'))return
    const b=this.surface.getBoundingClientRect()
    ray.setFromCamera(new Vector2(2*(x-b.left)/b.width-1,1-2*(y-b.top)/b.height),this.camera)
    return ray.intersectObjects(this.obj.filter(o=>o.visible),false)[0]?.object.userData
  }
  private listen(){
    const surface=this.surface, pts=new Map<number,Vector2>()
    const distance=()=>{const [a,b]=[...pts.values()];return a.distanceTo(b)}
    let movement=0,span=0
    surface.onpointerdown=e=>{
      if(e.button!==0||surface.parentElement?.hasAttribute('data-flat'))return
      this.tip.hidden=true
      surface.setPointerCapture(e.pointerId)
      pts.set(e.pointerId,new Vector2(e.clientX,e.clientY))
      if(pts.size===1)movement=0
      else {span=distance();movement=10}
    }
    surface.onpointermove=e=>{
      const p=pts.get(e.pointerId)
      if(!p){
        if(e.pointerType!=='mouse'||document.querySelector('dialog[open]'))return
        const hit=this.pick(e.clientX,e.clientY)
        this.tip.hidden=!hit
        surface.style.cursor=hit?'pointer':''
        if(hit){
          const b=surface.getBoundingClientRect()
          this.tip.textContent=cards[hit.evidence_id].name+' · '+hit.evidence_level+(hit.evidence_level==='D'?' 推演复原':'')
          this.tip.style.left=clamp(e.clientX-b.left+14,5,b.width-this.tip.offsetWidth-5)+'px'
          this.tip.style.top=clamp(e.clientY-b.top-45,6,b.height-40)+'px'
        }
        return
      }
      const dx=e.clientX-p.x,dy=e.clientY-p.y
      movement+=Math.hypot(dx,dy)
      p.set(e.clientX,e.clientY)
      if(movement<5)return
      this.unlock()
      surface.style.cursor='grabbing'
      if(pts.size>1){
        const next=distance()
        if(next>0&&span>0)this.factor*=span/next
        span=next
      }else{
        this.heading-=dx/surface.clientWidth*4.2
        this.pitch+=dy/surface.clientHeight*2.1
      }
      this.orient()
    }
    const end=(e:PointerEvent)=>{
      if(!pts.has(e.pointerId))return
      pts.delete(e.pointerId)
      surface.style.cursor=''
      if(e.type==='pointerup'&&movement<5&&pts.size===0){
        const data=this.pick(e.clientX,e.clientY)
        if(data)this.select(data.evidence_id,data.evidence_level)
      }
    }
    surface.onpointerup=end
    surface.onpointercancel=end
    surface.onlostpointercapture=end
    surface.onpointerleave=()=>{this.tip.hidden=true}
    surface.addEventListener('wheel',e=>{
      if(surface.parentElement?.hasAttribute('data-flat')||e.ctrlKey&&e.deltaMode!==0)return
      e.preventDefault()
      this.tip.hidden=true
      this.unlock()
      this.factor*=Math.exp(clamp(e.deltaY*(e.deltaMode?0.03:0.0013),-.32,.32))
      this.orient()
    },{passive:false})
    surface.onkeydown=e=>{
      if(e.key==='Home'){get('reset').click();return}
      if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','=','-','_'].includes(e.key))return
      e.preventDefault()
      this.unlock()
      if(e.key==='ArrowLeft')this.heading-=.1
      if(e.key==='ArrowRight')this.heading+=.1
      if(e.key==='ArrowUp')this.pitch+=.07
      if(e.key==='ArrowDown')this.pitch-=.07
      if(['+','='].includes(e.key))this.factor*=.89
      if(['-','_'].includes(e.key))this.factor/=.89
      this.orient()
    }
  }
}
