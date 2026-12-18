// Measure the actual exported vertices. No image warping or per-landmark shifts.
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {edgeAudit} from './edge-audit.mjs'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {Matrix4,Vector3} from 'three'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const js=path=>JSON.parse(read(path))
const scene=js('data/scene.json')
const settings=js('data/calibration/observations.json')
const cards=Object.fromEntries(js('.build/cards.json').map(c=>[c.id,c.model]))
const data=read('data/models/high/restored.glb')
const {scene:world}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),'')
world.updateMatrixWorld(true)
const result={}
const mean=ps=>ps.reduce((a,b)=>[a[0]+b.u/ps.length,a[1]+b.v/ps.length],[0,0])
const extreme=(ps,field,maximum=true,tol=0.0001)=>{
  assert(ps.length>0)
  const sign=maximum?1:-1
  const mx=ps.reduce((x,p)=>Math.max(x,sign*p[field]),-Infinity)
  return ps.filter(p=>mx-sign*p[field]<tol)
}
const tip=ps=>mean(extreme(ps,'z'))
const bottom=ps=>mean(extreme(ps,'v',true,0.3))
const left=ps=>ps.filter(p=>p.x<0)
const right=ps=>ps.filter(p=>p.x>0)
const at=(ps,field,x,eps=0.001)=>ps.filter(p=>Math.abs(p[field]-x)<eps)
const edge=(ps,max)=>mean(extreme(ps,'u',max))
const front=ps=>extreme(ps,'d',false)
for(const camera of scene.cameras){
  const id=camera.plate
  const proj=new Matrix4().set(...camera.projection.flat()).multiply(new Matrix4().set(...camera.world_three.flat()).invert())
  const [w,h]=camera.image_size
  const vertices={}
  world.traverse(obj=>{
    if(!obj.isMesh||obj.userData.plate!==id)return
    const a=obj.geometry.attributes.position,ps=[]
    const z0=cards[obj.userData.evidence_id].origin_xyz_yaw_deg[2]
    for(let i=0;i<a.count;i++){
      const loc=new Vector3().fromBufferAttribute(a,i)
      const p=loc.clone().applyMatrix4(obj.matrixWorld)
      const z=p.y-z0,q=p.applyMatrix4(proj)
      ps.push({x:loc.x,z,d:-loc.z,u:(q.x+1)*w/2,v:(1-q.y)*h/2})
    }
    vertices[obj.userData.name || obj.name]=ps
  })
  let measured
  if(id===15){
    const b=cards.dashuifa_arch.boxes.arch
    const spring=b.z_m+b.height_m*cards.dashuifa_arch.ratios.spring
    const shoulders=at(at(vertices.dashuifa_arch,'z',spring),'d',b.y_m)
    const trees=vertices.dashuifa_garden
    const pool=at(vertices.dashuifa_pool,'x',0)
    measured=[tip(vertices.dashuifa_crown),tip(vertices['dashuifa_towers.west']),tip(vertices['dashuifa_towers.east']),
      tip(left(trees)),tip(right(trees)),edge(shoulders,false),edge(shoulders,true),bottom(at(pool,'z',cards.dashuifa_pool.boxes.pool.height_m))]
  } else if(id===14){
    const fa=vertices.yuanyingguan_facade,entry=vertices.yuanyingguan_entry
    const f=cards.yuanyingguan_facade.boxes
    const wings=fa.filter(p=>Math.abs(p.x)>f.centre.width_m/2)
    const ridge=front(at(fa,'z',f.ridge.height_m+f.ridge.z_m))
    const plinth=front(at(fa,'z',f.wing.z_m))
    measured=[tip(fa),tip(left(wings)),tip(right(wings)),bottom(entry),edge(ridge,false),edge(ridge,true),
      edge(left(plinth),true),edge(right(plinth),false)]
  } else {
    const pk=vertices.guanshuifa_top,ob=vertices['guanshuifa_top.markers'],gt=vertices.guanshuifa_gates
    const b=cards.guanshuifa_top.boxes.cornice
    const cornice=front(at(pk.filter(p=>Math.abs(p.x)<b.width_m/5),'z',b.z_m+b.height_m))
    measured=[tip(left(pk)),tip(right(pk)),mean(cornice),tip(left(gt)),tip(right(gt)),
      bottom(vertices.guanshuifa_steps),tip(left(ob)),tip(right(ob))]
  }
  const round=n=>Math.round(n*100)/100
  const landmarks=settings[id].checks.map(([label,u,v],i)=>{
    const [x,y]=measured[i]
    const error=Math.hypot(x-u,y-v)
    assert(Number.isFinite(error),label)
    return {label,target:[u,v],rendered:[round(x),round(y)],error_px:round(error)}
  })
  const rms=round(Math.sqrt(landmarks.reduce((a,p)=>a+p.error_px**2,0)/landmarks.length))
  const max=round(Math.max(...landmarks.map(p=>p.error_px)))
  result[id]={size:[w,h],rms_px:rms,max_px:max,rms_pct_width:round(100*rms/w),landmarks}
  if(id===15){
    const scan=edgeAudit(world,camera)
    result[id].edges=scan
    console.log('Plate 15 ·',scan.samples,'additional x coordinates, RMS',scan.rms_x_px,'px, max',scan.max_x_px)
  }
  console.log(id,'rms',rms,'max',max,landmarks.map(p=>p.error_px))
}
write('data/calibration/registration.json',JSON.stringify(result,null,2)+'\n')
