// Deterministic image registration in sRGB at original pixel dimensions.
// No generated imagery, warping, automatic cropping or visual alignment offsets.
import {chromium} from 'playwright'
import {readFileSync as read, writeFileSync as write, mkdirSync as mkdir} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const js=f=>JSON.parse(read(f))
const refs=read('data/sources.jsonl','utf8').trim().split('\n').map(s=>JSON.parse(s))
const image=(filename,mime)=>'data:image/'+mime+';base64,'+read(filename).toString('base64')
const exportImage=(path,uri)=>write(path,Buffer.from(uri.split(',')[1],'base64'))
const observations=js('data/calibration/observations.json')
const residuals=js('data/calibration/registration.json')
const plates=js('data/scene.json').cameras
mkdir('.build/public/images',{recursive:true})
mkdir('docs/compare',{recursive:true})
const browser=await chromium.launch()
const p=await browser.newPage({offline:true})
try {
 for (const {plate,source} of plates) {
    const d={...observations[plate],vp:js('data/calibration/plate-'+plate+'.json').vp_px}
    const rec=refs.find(r=>r.id===source)
    assert(rec.usable_in_product&&rec.license==='public_domain'&&rec.type==='engraving')
    assert.equal(createHash('sha256').update(read(rec.local_path)).digest('hex'),rec.sha256)
    const result=await p.evaluate(async({original,render,ruins,d,plate,stats})=>{
      async function decode(uri) {
        const img=new Image()
        img.src=uri
        await img.decode();return img
      }
      const [a,b,c]=await Promise.all([original,render,ruins].map(decode))
      const [w,h]=d.pixels
      for(const pic of [a,b,c])if(pic.width!==w||pic.height!==h)throw Error('mismatched registration')
      function canvas(width=w,height=h){
        const n=document.createElement('canvas');n.width=width;n.height=height
        const g=n.getContext('2d',{alpha:false,colorSpace:'srgb'})
        g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';return g
      }
      function webp(img,width,quality){
        const height=Math.round(width*h/w), g=canvas(width,height)
        g.drawImage(img,0,0,width,height)
        return g.canvas.toDataURL('image/webp',quality)
      }
      const blend=canvas()
      blend.drawImage(b,0,0)
      blend.globalAlpha=0.50
      blend.drawImage(a,0,0)
      const overlay=blend.canvas.toDataURL()
      const pw=1320,ph=Math.round(pw*h/w),gap=22,ext=48
      const pair=canvas(pw*2+gap+ext*2,ph+214)
      function rect(g,x,y,w,h,color){g.fillStyle=color;g.fillRect(x,y,w,h)}
      function word(g,t,x,y,size,color,face='sans-serif',weight=400){
         g.font=weight+' '+size+'px '+face;g.fillStyle=color;g.fillText(t,x,y)
      }
      const ink='#1d302f',muted='#555f5d',red='#963824',paper='#faf8f3'
      const serif='"Songti SC", "Noto Serif CJK SC", serif'
      const sans='"PingFang SC",system-ui,sans-serif'
      const mono='Menlo,monospace'
      rect(pair,0,0,pair.canvas.width,pair.canvas.height,paper)
      word(pair,'第 '+plate+' 幅   /   '+d.name+'正面',ext,67,39,ink,serif,600)
      word(pair,'1786    清宫西洋楼铜版画',ext,116,25,muted,sans)
      word(pair,'复原模型    /    同机位渲染',ext+pw+gap,67,39,ink,serif,600)
      word(pair,'外部体量    ·    含 D 级推演复原',ext+pw+gap,116,25,muted,sans)
      pair.drawImage(a,ext,142,pw,ph)
      pair.drawImage(b,ext+pw+gap,142,pw,ph)
      word(pair,'图源   Wikimedia Commons   /   '+d.source+'   ·   公有领域',ext,ph+188,22,muted,sans)
      word(pair,'原幅 '+w+' × '+h+' px     ·     同构图取点偏差 RMS '+(100*stats.rms_px/w).toFixed(3)+'% 幅宽     ·     非测绘',ext+pw+gap,ph+188,22,red,sans)
      const guide=canvas(w,h+360)
      rect(guide,0,0,w,h+360,paper)
      guide.drawImage(a,0,0)
      const [u,v]=d.vp
      function stroke(points,color,width,dash=[]){
        guide.beginPath()
        guide.lineJoin='round';guide.setLineDash(dash)
        points.forEach(([x,y],i)=>i?guide.lineTo(x,y):guide.moveTo(x,y))
        guide.lineWidth=width; guide.strokeStyle=color;guide.stroke()
      }
      stroke([[0,v],[w,v]],'#065c61',3,[15,10])
      stroke([[u,0],[u,h]],'#155762',2,[14,13])
      for(const [a,b] of d.lines){
        stroke([a,[u,v]],red,3,[10,8])
        stroke([a,b],red,7)
        for(const [x,y] of [a,b]){rect(guide,x-8,y-8,16,16,'white');rect(guide,x-5,y-5,10,10,red)}
      }
      const [x1,x2]=d.reference.x,base=d.origin[1]
      stroke([[x1,base],[x2,base]],'#075d6b',4)
      for(const x of [x1,x2])stroke([[x,base-15],[x,base+15]],'#075d6b',7)
      function point(x,y,r,fill){guide.beginPath();guide.arc(x,y,r,0,Math.PI*2);guide.fillStyle=fill;guide.fill()}
      point(u,v,13,'white');point(u,v,9,red)
      word(guide,'第 '+plate+' 幅   '+d.name+'   /   fSpy 单消失点',44,h+62,38,ink,serif,600)
      word(guide,'红线  进深边     绿线  地平线、轴线与横向标尺     '+d.reference.label+'  ≈ '+d.reference.metres.toFixed(2)+' m   '+(d.reference.level==='D'?'（D 级推演转接）':'（A 级实物读数）'),44,h+121,27,muted,sans)
      stats.landmarks.forEach(({label,target,rendered,error_px},i)=>{
        const [x,y]=target
        point(x,y,10,'#fff');point(x,y,7,red)
        stroke([[rendered[0]-10,rendered[1]],[rendered[0]+10,rendered[1]]],'#003c4c',4)
        stroke([[rendered[0],rendered[1]-10],[rendered[0],rendered[1]+10]],'#003c4c',4)
        point(x+26,y-29,19,'#f9f8ef')
        word(guide,i+1,x+19,y-21,23,red,mono,600)
        const xx=48+Math.floor(i/2)*w/4,yy=h+190+(i%2)*54
        word(guide,(i+1)+'   '+label,xx,yy,26,ink,sans,500)
        word(guide,(100*error_px/w).toFixed(3)+'%',xx+260,yy,26,red,mono)
      })
      word(guide,'红点为读图位置，十字为模型投影。取点参与构图，不能独立验证建筑精度。焦距和透视为工作假设。',44,h+315,26,muted,sans)
      // Plate 15 only. The composite itself is untouched. Coordinates below are
      // multiplied by one common zoom per inset for both the plate and render.
      function edgeSheet(scan){
        const sheet=canvas(w,h+722)
        const blue='#005768',red='#ad3417'
        const marks=[]
        for(const group of scan.groups)for(const row of group.rows)for(const j of [0,1]){
          marks.push([[row.original_x[j],row.y],[row.projected_x[j],row.y]])
        }
        for(const row of scan.front.rows)for(const j of [0,1]){
          marks.push([[row.x[j],row.original_y[j]],[row.x[j],row.projected_y[j]]])
        }
        function draw(x,y,x0,y0,width,height,k){
          const g=sheet
          g.save()
          g.beginPath();g.rect(x,y,width,height);g.clip()
          g.drawImage(blend.canvas,x0,y0,width/k,height/k,x,y,width,height)
          for(const [[u,v],[a,b]] of marks){
            const cx=x+(u-x0)*k,cy=y+(v-y0)*k,tx=x+(a-x0)*k,ty=y+(b-y0)*k
            const r=k>1?10:7,arm=k>1?10:6
            g.beginPath();g.moveTo(cx,cy);g.lineTo(tx,ty)
            g.lineWidth=3;g.strokeStyle=ink;g.stroke()
            g.beginPath();g.arc(cx,cy,r,0,Math.PI*2)
            g.strokeStyle='white';g.lineWidth=7;g.stroke()
            g.strokeStyle=red;g.lineWidth=4;g.stroke()
            g.beginPath();g.moveTo(tx-arm,ty);g.lineTo(tx+arm,ty);g.moveTo(tx,ty-arm);g.lineTo(tx,ty+arm)
            g.strokeStyle='white';g.lineWidth=7;g.stroke()
            g.strokeStyle=blue;g.lineWidth=4;g.stroke()
          }
          g.restore()
        }
        rect(sheet,0,0,w,h+722,paper)
        word(sheet,'第 15 幅　大水法正面　 /　轮廓复核',42,63,40,ink,serif,600)
        word(sheet,'红圈　版画读数',w-563,61,29,red,sans,600)
        word(sheet,'蓝十字　模型投影',w-311,61,29,blue,sans,600)
        word(sheet,'原幅等大叠加 50%　 ·　28 处横向偏差 RMS '+(100*scan.rms_x_px/w).toFixed(3)+'% 幅宽　 ·　12 处前缘纵向偏差 RMS '+(100*scan.front.rms_y_px/w).toFixed(3)+'% 幅宽　 ·　图内复核，非实测',42,114,27,muted,sans)
        draw(0,148,0,0,w,h,1)
        const cw=(w-80-3*24)/4
        const views=[['左塔内边',222,725],['左池前缘',298,1108],['右池侧沿',1676,1036],['中轴步道',1060,1160]]
        views.forEach(([title,x0,y0],j)=>{
          const xpos=40+j*(cw+24)
          word(sheet,title+'    /    2.5 ×',xpos,h+211,29,ink,serif,600)
          draw(xpos,h+235,x0,y0,cw,368,2.5)
        })
        word(sheet,'局部与原幅使用相同投影。池前缘起伏、遮挡处和侧池外宽仍含 D 级推演。每个位置的判线范围与带方向偏差见对照索引。',42,h+663,26,muted,sans)
        word(sheet,'src_0001   /   Wikimedia Commons',w-579,h+663,24,muted,mono)
        return sheet.canvas.toDataURL('image/jpeg',0.95)
      }
      return {overlay,edge:stats.edges?edgeSheet(stats.edges):null,pair:pair.canvas.toDataURL('image/jpeg',0.94),guide:guide.canvas.toDataURL('image/jpeg',0.92),
        original:webp(a,w,0.856),restore:webp(b,w,0.853),ruin:webp(c,w,0.847),thumb:webp(a,338,0.842)}
    },{original:image(rec.local_path,'jpeg'),render:image('docs/compare/'+plate+'-render.png','png'),
      ruins:image('docs/compare/'+plate+'-ruins.png','png'),d,plate,stats:residuals[plate]})
    const prefix='docs/compare/'+plate
    exportImage(prefix+'-overlay.png',result.overlay)
    exportImage(prefix+'-pair.jpg',result.pair)
    exportImage(prefix+'-calibration.jpg',result.guide)
    if(result.edge)exportImage(prefix+'-edges.jpg',result.edge)
    const web='.build/public/images/'+plate
    for (const [slot,filename] of [['original','plate'],['restore','restored'],['ruin','ruins'],['thumb','thumb']]){
      assert(result[slot].startsWith('data:image/webp;base64,'))
      exportImage(web+'-'+filename+'.webp',result[slot])
    }
    console.log('Composited plate',plate,d.pixels)
 }
}finally{await browser.close()}
