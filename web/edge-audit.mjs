// Post-fit appearance check. This file and its data are never inputs to the geometry or camera.
import assert from 'node:assert/strict'
import {Vector3,Matrix4} from 'three'
import {readFileSync as read} from 'node:fs'
const input=JSON.parse(read(new URL('../data/calibration/edge-picks-15.json',import.meta.url),'utf8'))
const round=v=>Number(v.toFixed(2))
const rms=values=>round(Math.sqrt(values.reduce((s,v)=>s+v*v,0)/values.length))
const peak=values=>round(Math.max(...values.map(Math.abs)))
const stats=rows=>{
  const d=rows.flatMap(x=>x.delta_px)
  return {samples:d.length,rms_x_px:rms(d),max_x_px:peak(d)}
}
function cutTriangle(rows,side,points){
  for(const {y,cuts} of rows)for(let i=0;i<3;i++){
    const p=points[i],q=points[(i+1)%3]
    if((p.v<=y)===(q.v<=y))continue
    cuts[side].push(p.u+(q.u-p.u)*(y-p.v)/(q.v-p.v))
  }
}
export function edgeAudit(world,camera){
  const [w,h]=camera.image_size
  assert.deepEqual([w,h],input.pixels)
  assert.equal(camera.plate,input.plate)
  assert.equal(camera.source,input.source)
  world.updateMatrixWorld(true)
  const proj=new Matrix4().set(...camera.projection.flat()).multiply(new Matrix4().set(...camera.world_three.flat()).invert())
  const frontRows=input.front.x_y_left.map(([x,y],i)=>({
    x:[x,input.front.x_y_right[i][0]],original_y:[y,input.front.x_y_right[i][1]],cuts:[[],[]]
  }))
  const groups=input.groups.map(g=>{
    const rows=g.y_xleft_xright.map(([y,x1,x2])=>({y,original_x:[x1,x2],cuts:[[],[]]}))
    const name={stems:'garden',pools:'side_pools',walk:'garden',towers:'towers'}[g.id]
    world.traverse(o=>{
      if(!o.isMesh||o.userData.evidence_id!=='dashuifa_'+name)return
      const pos=o.geometry.getAttribute('position'),index=o.geometry.index.array
      const corners=[]
      const m=proj.clone().multiply(o.matrixWorld)
      for(let i=0;i<pos.count;i++){
        const p=new Vector3().fromBufferAttribute(pos,i).applyMatrix4(m)
        corners.push({u:(p.x+1)*w/2,v:(1-p.y)*h/2,x:pos.getX(i)})
      }
      for(let i=0;i<index.length;i+=3){
        const a=corners[index[i]],b=corners[index[i+1]],c=corners[index[i+2]]
        // The path is the only garden object that crosses the central axis below the transversal walk.
        const mid=Math.min(a.x,b.x,c.x)<0&&Math.max(a.x,b.x,c.x)>0
        if((g.id==='walk')!==mid)continue
        const side=a.x<0?0:1
        cutTriangle(rows,side,[a,b,c])
        if(g.id==='pools')cutTriangle(frontRows.map(t=>({y:t.x[side],cuts:t.cuts})),side,
          [a,b,c].map(p=>({u:p.v,v:p.u})))
      }
    })
    const measures=rows.map(({y,original_x,cuts})=>{
      const bounds=pts=>[Math.min(...pts),Math.max(...pts)]
      const mid=pts=>bounds(pts).reduce((a,b)=>a+b)/2
      const xy=g.id==='stems'?cuts.map(mid):g.id==='walk'?bounds(cuts.flat()):[Math.max(...cuts[0]),Math.min(...cuts[1])]
      assert(xy[0]>0&&xy[1]<w&&xy[0]<xy[1]&&xy.every(Number.isFinite),g.id+' '+y)
      const projected_x=xy.map(round)
      const delta_px=projected_x.map((v,i)=>round(v-original_x[i]))
      return {y,original_x,projected_x,delta_px}
    })
    return {id:g.id,name:g.name,criterion:g.criterion,read_pm_px:g.read_pm_px,...stats(measures),rows:measures}
  })
  const rows=frontRows.map(({x,original_y,cuts})=>{
    const projected_y=cuts.map(c=>round(Math.max(...c)))
    assert(projected_y.every(y=>Number.isFinite(y)&&y>0&&y<h))
    return {x,original_y,projected_y,delta_px:projected_y.map((v,i)=>round(v-original_y[i]))}
  })
  const dy=rows.flatMap(r=>r.delta_px)
  const {name,criterion,read_pm_px}=input.front
  const front={name,criterion,read_pm_px,rows,samples:dy.length,rms_y_px:rms(dy),max_y_px:peak(dy)}
  return {plate:input.plate,source:input.source,...stats(groups.flatMap(g=>g.rows)),groups,front}
}
