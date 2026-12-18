// Fixed, semantic correspondences. Select original vertices in local model space,
// never by proximity to the requested 2D keypoint. Extra scans intersect GLB triangles.
import {readFileSync as read, writeFileSync as write, mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {Matrix4,Vector3} from 'three'
import {edgeAudit} from './edge-audit.mjs'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const stage=process.argv[2] || 'check'
assert(/^[a-z0-9-]+$/.test(stage))
const json=path=>JSON.parse(read(path))
const sha=buf=>createHash('sha256').update(buf).digest('hex')
const archive=process.argv[3]==='archive'
const raw=process.argv[3]==='geometry'
const frozen=!archive&&stage==='white'
const geometryOnly={}
const base=frozen?'data/models/white/':archive?'.build/round4/'+stage+'/':'data/'
const data=read(base+(frozen?'restored.glb':'models/high/restored.glb'))
const {scene:world}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.length),'')
world.updateMatrixWorld(true)
const targets='data/calibration/composition-targets.json'
const input=raw?null:json(targets)
const scene=json(base+'scene.json')
const evidence=process.argv[4]==='cards'?json(0):json(archive||frozen?base+'cards.json':'.build/cards.json')
const cards=Object.fromEntries(evidence.map(c=>[c.id,c.model]))
const out={stage,targets_sha256:sha(read(targets)),model_sha256:sha(data),scene_sha256:sha(read(base+'scene.json')),plates:{}}
const d=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1])
const nearest=(pt,line)=>{
  let best
  for(let j=1;j<line.length;j++){
    const [x,y]=line[j-1],u=line[j][0]-x,v=line[j][1]-y
    const t=Math.min(1,Math.max(0,((pt[0]-x)*u+(pt[1]-y)*v)/(u*u+v*v||1)))
    const q=[x+t*u,y+t*v]
    if(!best||d(pt,q)<d(pt,best))best=q
  }
  return best
}
const near=(x,y)=>Math.abs(x-y)<.00015
const avg=ps=>{
  if(!ps.length)return null
  return [0,1].map(i=>ps.reduce((a,p)=>a+p[i],0)/ps.length)
}
const rnd=(v,n=5)=>+v.toFixed(n)
const vec=p=>p?.map(q=>rnd(q,4))
const maximum=(ps,k)=>ps.length?ps.reduce((x,p)=>p[k]>x[k]?p:x):null
const minimum=(ps,k)=>ps.length?ps.reduce((x,p)=>p[k]<x[k]?p:x):null
const top=ps=>maximum(ps,'z')?.uv
const mid=ps=>avg(ps.map(p=>p.uv))
const both=[-1,1]
const side=s=>s<0?'左':'右'
const find=(ps,x,y,z)=>ps.find(p=>near(p.x,x)&&near(p.y,y)&&near(p.z,z))?.uv
const spanX=ps=>[minimum(ps,'x')?.uv,maximum(ps,'x')?.uv]
const pair=(ps,f)=>both.map(s=>f(ps.filter(p=>p.x*s>0),s))
const group=(k,v)=>Object.fromEntries(k.map((x,i)=>[x,v[i]]))
for(const cam of scene.cameras){
 const plate=cam.plate
 const [w,h]=cam.image_size
 const pct=v=>rnd(v*100/w,6)
 const proj=new Matrix4().set(...cam.projection.flat()).multiply(new Matrix4().set(...cam.world_three.flat()).invert())
 const prefix={15:'dashuifa_',14:'yuanyingguan_',16:'guanshuifa_'}[plate]
 const card=name=>cards[prefix+name]
 const box=(name,key)=>{
   const b=card(name).boxes[key]
   if(!b)return
   return {x:b.x_m,y:b.y_m,z:b.z_m,w:b.width_m,d:b.depth_m,h:b.height_m,t:b.height_m+b.z_m}
 }
 const G={}
 world.traverse(obj=>{
   if(!obj.isMesh||obj.userData.plate!==plate)return
   const name=(obj.userData.name||obj.name).slice(prefix.length)
   const a=obj.geometry.attributes.position,ps=G[name]||=[]
   const m=proj.clone().multiply(obj.matrixWorld)
   const seen=new Set()
   for(let i=0;i<a.count;i++){
     const p=new Vector3().fromBufferAttribute(a,i)
     const key=p.toArray().join()
     if(seen.has(key))continue
     seen.add(key)
     const q={x:p.x,y:-p.z,z:p.y}
     p.applyMatrix4(m)
     ps.push({...q,uv:[(1+p.x)*w/2,(1-p.y)*h/2]})
   }
 })
 const points={},lines={}
 function arch(name,b,r,x,y,rx,rz,level,angle=0){
   // Test points on a specific arc in its own plane. Attachments do not change the fiducial.
   const c=Math.cos(angle),s=Math.sin(angle)
   const arc=G[name].map(p=>({...p,X:(p.x-x)*c+(p.y-y)*s,Y:-(p.x-x)*s+(p.y-y)*c}))
     .filter(p=>near(p.Y,-b.d/2)&&p.z>=level-.0001&&near((p.X/rx)**2+((p.z-level)/rz)**2,1))
     .sort((a,b)=>a.X-b.X)
   if(!arc.length)return []
   return arc.map(p=>p.uv)
 }
 const joinArc=(arc,labels,name)=>{
   Object.assign(points,group(labels,[arc[0],arc[Math.floor(arc.length/2)],arc.at(-1)]))
   lines[name]=arc
 }
 let scan
 if(plate===15){
   for(const s of both){
     const t=G['towers.'+(s<0?'west':'east')],a=box('towers','base')
     const ring=t.filter(p=>near(p.z,a.h)&&near(Math.abs(p.y),a.d/2))
     const head=top(t)
     // Project the shaft's geometric centre. The front and back corners have different depths.
     const base=[0,1].map(i=>{
        const v=ring.map(p=>p.uv[i])
        return (Math.min(...v)+Math.max(...v))/2
     })
     points[side(s)+'塔顶']=head
     points[side(s)+'塔轴落座']=ring.length?base:null
     lines[side(s)+'塔中轴']=[head,points[side(s)+'塔轴落座']]
   }
   Object.assign(points,group(['左层树顶','右层树顶'],pair(G.garden,top)))
   points['冠顶']=top(G.crown)
   const b=box('arch','arch'),r=card('arch').ratios
   joinArc(arch('arch',b,r,0,b.y+b.d/2,b.w*r.brow/2,b.h*(1-r.spring),b.z+b.h*r.spring),['左拱脚','拱顶','右拱脚'],'券眉')
   const p=box('pool','pool')
   const rim=card('pool').profile.slice(0,8).map(([u,v])=>[p.w*u/2,p.y-p.d*v])
   const curve=s=>rim.map(([x,y])=>find(G.pool,x*s,y,p.h))
   const a=curve(-1),c=curve(1)
   lines['中池上缘']=[...a.reverse(),...c.slice(1)]
   Object.assign(points,group(['左凸瓣','中池前缘','右凸瓣'],[a.at(-4),c[0],c[3]]))
   const edge=(k,back)=>{
     const b=box('garden',k)
     return both.map(s=>find(G.garden,s*b.w/2,b.y+(back?b.d:0),b.h))
   }
   lines['横道后缘']=edge('crosswalk',true)
   lines['横道前缘']=edge('crosswalk',false)
   Object.assign(points,group(['横道左端','横道右端','纵道左肩','纵道右肩'],[...lines['横道前缘'],...edge('walk',true)]))
   scan=edgeAudit(world,cam)
 }else if(plate===14){
   const f=G.facade
   const b=box('facade','ridge'),e=box('facade','spire'),fin=box('facade','finial')
   const r=card('facade').ratios
   const peak=f.filter(p=>near(p.z,fin.t))
   points['正中宝顶']=mid(peak)
   const u=box('facade','wing')
   for(const s of both){
     const l=side(s)
     const fx=f.filter(p=>p.x*s>0)
     const high=find(f,s*b.w*r.slim/2,b.y+b.d*(1-r.hip)/2,b.t)
     points['正脊'+l]=high
     lines[l+'脊']=[find(f,s*b.w/2,b.y,b.z+b.h*r.eave),high]
     const tower=fx.filter(p=>near(p.z,e.t))
     points[l+'翼顶']=mid(tower)
     const base=fx.filter(p=>near(p.z,box('facade','lantern').t)&&near(Math.abs(Math.abs(p.x)-Math.abs(e.x)),e.w/2))
     points[l+'翼檐中']=mid(base)
     lines[l+'翼轴']=[mid(tower),mid(base)]
     const row=fx.filter(p=>near(p.z,u.z)&&near(p.y,u.y))
     points[l+'台口']=(s<0?maximum(row,'x'):minimum(row,'x'))?.uv
   }
   const a=box('entry','arch'),k=card('entry').ratios
   joinArc(arch('entry',a,k,0,a.y-a.d/2,a.w/2,a.h*(1-k.spring),a.z+a.h*k.spring),['左拱脚','拱顶','右拱脚'],'券眉')
   points['中门门槛']=mid(G.entry.filter(p=>near(p.z,a.z)&&near(p.y,a.y-a.d)))
   const podium=box('base','podium'),extent=box('base','outer').d
   lines['台基顶前缘']=both.map(s=>find(G.base,s*(podium.w+extent)/2,podium.y-extent/2,podium.t))
   const pavement=box('base','pavement')
   const centre=box('rail','central'),flank=box('rail','flanks')
   lines['横栏上缘']=both.map(s=>find(G.rail,s*centre.w/2,centre.y-centre.d/2,centre.t))
   for(const s of both){
     const l=side(s)
     points['横栏'+l+'柱']=lines['横栏上缘'][s<0?0:1]
     const paved=y=>pavement&&find(G.base,s*pavement.w/2,y,pavement.t)
     points['铺地'+l+'后角']=paved(pavement?.y+pavement?.d)
     lines['铺地'+l+'缘']=[points['铺地'+l+'后角'],paved(pavement?.y)]
     const curve=card('rail').stair_curve_m
     if(curve){
       const rail=curve.map(([x,y,z])=>find(G.rail,s*Math.abs(x),y,z))
       lines[l+'返栏顶']=rail
       points[l+'返栏']=rail[0]
       const stair=card('rail').stair_inner_m
       points[l+'梯上口']=find(G.rail,s*Math.abs(stair[0][0]),stair[0][1],stair[0][2])
     }
   }
 }else{
   const c=box('top','cornice'),marker=box('top','obelisk'),a=box('gates','gate'),r=card('gates').ratios
   const mar=G['top.markers']
   const co=G.top.filter(p=>near(p.z,c.t)&&Math.abs(p.x)<c.w/9)
   points['中部压檐']=mid(co.filter(p=>near(p.y,minimum(co,'y')?.y)))
   const main=box('screen','central')
   const st=both.map(s=>find(G.screen,s*main.w/2,0,main.t))
   points['屏心上中']=st.every(Boolean)?avg(st):null
   // The edge along the front of each of the five stone cornice slabs.
   const stepSize=card('top').ratios.end*c.h
   const cornice=G.top.filter(p=>[0,1,2].some(j=>near(p.z,c.t+j*stepSize)))
   const front=[]
   for(const z of [c.t,c.t+stepSize,c.t+2*stepSize]){
     const f=cornice.filter(p=>near(p.z,z))
     for(const s of both){
       const ps=f.filter(p=>s*p.x>0)
       if(!ps.length)continue
       const n=ps.sort((a,b)=>a.y-b.y).slice(0,z===c.t?1:2)
       front.push(...n)
     }
   }
   lines['压檐顶']=front.sort((a,b)=>a.x-b.x).map(p=>p.uv)
   const steps=box('steps','steps'),sides=box('steps','balustrade')
   const me=G.steps.filter(p=>near(p.z,0)&&p.y<steps.y+steps.d*.85).sort((a,b)=>a.x-b.x)
   lines['阶沿']=me.map(p=>p.uv)
   points['台阶前沿']=minimum(me,'y')?.uv
   for(const s of both){
     const l=side(s)
     points[l+'端顶']=top(G.top.filter(p=>p.x*s>0))
     points[l+'门顶']=mid(G.gates.filter(p=>p.x*s>0&&near(p.z,a.t)))
     const ob=mar.filter(p=>p.x*s>0)
     points[l+'侧塔尖']=mid(ob.filter(p=>near(p.z,marker.t)))
     lines[l+'塔轴']=[points[l+'侧塔尖'],mid(ob.filter(p=>near(p.z,marker.z)))]
     const arc=arch('gates',a,r,s*Math.abs(a.x),a.y,a.w*r.opening/2,a.h*(r.shoulder-r.spring)*(r.arch_rise||r.opening),a.z+a.h*r.spring,-s*r.yaw_deg*Math.PI/180)
     joinArc(arc,[l+'门左脚',l+'门拱顶',l+'门右脚'],l+'门内缘')
     const walk=box('garden','walk')
     for(const [j,part]of ['内','外'].entries()){
       const path=card('garden').walk_curve_m.map(p=>find(G.garden,s*Math.abs(p[j][0]),p[j][1],walk.h))
       points[part+l+'接缝']=path.at(-1)
       lines[part+l]=path
     }
     points[l+'阶角']=(s<0?me[0]:me.at(-1))?.uv
     if(sides){
        const rail=both.map(k=>find(G.steps,s*(Math.abs(sides.x)-k*sides.w/2),sides.y,sides.t))
        points[l+'栏端']=rail[0]
        points[l+'栏内角']=rail[1]
        lines[l+'台栏']=rail
     }
   }
 }
 if(raw){
    // Reviewer gets projections only, without earlier marks, errors or conclusions.
    const sections={}
    if(scan)for(const g of [...scan.groups,scan.front]){
      sections[g===scan.front?'front':g.id]=g.rows.flatMap(r=>[0,1].map(i=>
         g===scan.front?[r.x[i],r.projected_y[i]]:[r.projected_x[i],r.y]))
    }
    geometryOnly[plate]={size:[w,h],points,lines,sections}
    continue
 }
 const groups=[]
 const result={size:[w,h],groups}
 out.plates[plate]=result
 for(const item of input[plate]){
   const missing=[]
   const record=(label,target,projected)=>{
     if(!projected||!projected.every(Number.isFinite)){missing.push(label);return null}
     const px=d(target,projected)
     return {label,target,projected:vec(projected),px:rnd(px),pct_width:pct(px)}
   }
   const keys=Object.entries(item.points).map(([k,t])=>record(k,t,points[k])).filter(Boolean)
   const traces=[]
   for(const [label,marks] of Object.entries(item.edges)){
     const line=lines[label]
     if(!line||line.length<2||!line.every(p=>p&&p.every(Number.isFinite))){missing.push(label);continue}
     const rows=marks.map(t=>record(label,t,nearest(t,line)))
     traces.push({label,projected_line:line.map(vec),rows})
   }
   for(const code of item.extra||[]){
      const curve=code==='front'?scan.front:scan.groups.find(g=>g.id===code)
      const rows=curve.rows.flatMap(row=>[0,1].map(i=>code==='front'?
        record(curve.name,[row.x[i],row.original_y[i]],[row.x[i],row.projected_y[i]]):
        record(curve.name,[row.original_x[i],row.y],[row.projected_x[i],row.y])))
      traces.push({label:curve.name,rows})
   }
   const edges=traces.flatMap(t=>t.rows)
   const mean=rows=>rnd(rows.reduce((n,p)=>n+p.pct_width,0)/rows.length,6)
   for(const t of traces)t.mean_pct=mean(t.rows)
   const max_pct=rnd(Math.max(...keys.map(p=>p.pct_width)),6)
   const mean_pct=edges.length?mean(edges):null
   const worst_trace=Math.max(...traces.map(t=>t.mean_pct))
   const pass=!missing.length&&max_pct<=1.5&&mean_pct!==null&&mean_pct<=1&&worst_trace<=1
   groups.push({name:item.name,visibility:item.visibility,keys,traces,missing,max_pct,mean_pct,worst_trace,pass})
   console.log(plate,item.name,keys.length,edges.length,max_pct+'%',mean_pct+'%',worst_trace+'%',pass?'✓':'×',missing.join(),keys.filter(p=>p.pct_width>1).map(p=>p.label+' '+p.projected+' '+p.pct_width+'%').join(),traces.filter(t=>t.mean_pct>.8).map(t=>t.label+' '+t.mean_pct+'%').join())
 }
 result.pass=groups.every(g=>g.pass)
}
if(raw){
   mkdirSync('.build',{recursive:true})
   write('.build/review-input.json',JSON.stringify({geometryOnly,model:sha(data)}))
   process.exit(0)
}
out.pass=Object.values(out.plates).every(p=>p.pass)
const file='docs/screens/'+stage
mkdirSync(file,{recursive:true})
write(file+'/metrics.json',JSON.stringify(out,null,2)+'\n')
if(!out.pass)process.exitCode=1
