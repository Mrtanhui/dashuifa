// Verify delivered GLBs with the browser's own decoder, then test the real UI with networking off.
import assert from 'node:assert/strict'
import {readFileSync as read,writeFileSync as write,statSync as stat,readdirSync as entries,mkdirSync as mkdir} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {extname,resolve,sep} from 'node:path'
import {createHash} from 'node:crypto'
import {Box3,Vector3} from 'three'
import {checkTouch} from './touch-check.mjs'
import {edgeAudit} from './edge-audit.mjs'
import {verifyGLB} from './validate-glb.mjs'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const js=p=>JSON.parse(read(p,'utf8'))
const meta=js('../data/scene.json'), materials=js('src/content.json')
const allowed=js('../.build/public-list.json')
const refs=Object.fromEntries(read('../data/sources.jsonl','utf8').trim().split('\n').map(x=>{const r=JSON.parse(x);return [r.id,r]}))
const roots=Object.keys(allowed)
const files=entries('dist',{recursive:true}).filter(p=>stat('dist/'+p).isFile())
for(const path of files){
  assert(!path.includes('probe')&&!path.includes('raw/'),path)
  if(!['index.html','THIRD_PARTY_NOTICES.txt'].includes(path)&&!/^assets\/index-[^/]+\.(js|css)$/.test(path)){
    assert(roots.includes(path),path)
    const origin=allowed[path]
    assert(origin==='render'||origin==='model'||refs[origin]?.usable_in_product)
    assert(read('dist/'+path).equals(read('../.build/public/'+path)))
  }
}
assert(roots.every(path=>files.includes(path)))
const bytes=files.reduce((a,f)=>a+stat('dist/'+f).size,0)
const pageBytes=stat('../docs/model.html').size
const bootFiles=files.filter(path=>/^(?:index\.html|assets\/|models\/|images\/(?:1[456]-thumb|15-(?:restored|plate))\.webp)/.test(path))
const bootBytes=bootFiles.reduce((a,f)=>a+stat('dist/'+f).size,0)
assert(bootBytes<8000000&&pageBytes<8000000,JSON.stringify({bootBytes,pageBytes}))
console.log('首屏文件上界',bootBytes,'全站',bytes,'本地离线包',pageBytes)
assert.deepEqual(meta.cameras.map(c=>c.plate),[15,14,16])
assert.deepEqual(Object.keys(materials.cards).sort(),meta.components.map(c=>c.evidence_id).sort())
const report={bytes,initialAssets:bootFiles,initialBound:bootBytes,standalone:pageBytes,states:{},mobileTriangles:0,views:[]}
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
const meshes={}
function islands(o){
  // The exporter duplicates positions at flat normal boundaries. Weld exact coincident vertices.
  const p=o.geometry.getAttribute('position'), index=o.geometry.index.array
  const roots=new Map(),weld=[],lookup=new Map()
  function find(i){if(roots.get(i)!==i)roots.set(i,find(roots.get(i)));return roots.get(i)}
  for(let i=0;i<p.count;i++){
    const key=[p.getX(i),p.getY(i),p.getZ(i)].join('/')
    if(!lookup.has(key)){lookup.set(key,i);roots.set(i,i)}
    weld[i]=lookup.get(key)
  }
  for(let i=0;i<index.length;i+=3){
    const a=find(weld[index[i]])
    roots.set(find(weld[index[i+1]]),a)
    roots.set(find(weld[index[i+2]]),a)
  }
  const bounds=new Map()
  for(let i=0;i<p.count;i++){
    const key=find(weld[i])
    if(!bounds.has(key))bounds.set(key,new Box3())
    bounds.get(key).expandByPoint(new Vector3().fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld))
  }
  return [...bounds.values()]
}
for(const tier of ['high','mobile']){
  for(const mode of ['restored','ruins']){
    const key=tier+'/'+mode
    const record=meta.audit[key]
    const bytes=read('../data/'+meta.models[tier][mode])
    if(tier==='mobile')assert(bytes.equals(read('dist/models/'+mode+'.glb')))
    assert.equal(createHash('sha256').update(bytes).digest('hex'),record.sha256)
    assert.equal(bytes.length,record.bytes)
    const format=await verifyGLB(bytes,tier==='mobile')
    const parsed=await loader.parseAsync(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),'')
    const raw=parsed.parser.json
    assert.equal(Boolean(raw.extensionsRequired?.includes('EXT_meshopt_compression')),tier==='mobile')
    assert(!raw.images?.length&&!raw.textures?.length)
    for(const item of raw.nodes.filter(x=>x.mesh!=null))assert(item.extras?.evidence_level&&item.extras?.evidence_id)
    parsed.scene.updateMatrixWorld(true)
    if(mode==='restored'){
      const edges=edgeAudit(parsed.scene,meta.cameras[0])
      const high=js('../data/calibration/registration.json')['15'].edges
      if(tier==='high')assert.deepEqual(edges,high)
      const flat=scan=>[...scan.groups.flatMap(g=>g.rows.flatMap(r=>r.projected_x)),...scan.front.rows.flatMap(r=>r.projected_y)]
      const hi=flat(high)
      const maxShift=Math.max(...flat(edges).map((x,i)=>Math.abs(hi[i]-x)))
      assert(maxShift<3,JSON.stringify({tier,maxShift}))
      report['edge_'+tier]={rms_x_px:edges.rms_x_px,rms_y_px:edges.front.rms_y_px,max_shift_px:Number(maxShift.toFixed(2))}
      console.log('Plate 15',tier,JSON.stringify(report['edge_'+tier]))
    }
    const anchors={},towerAxes=[]
    const measured=v=>Number(v.toFixed(5))
    const ids=[],outlets=[],counts={A:0,B:0,C:0,D:0}
    const transforms={}
    let faces=0
    parsed.scene.traverse(o=>{
      if(!o.isMesh)return
      const {evidence_level:grade,evidence_id:id,state,plate,primary_source:source,shape_level:shape}=o.userData
      const card=materials.cards[id]
      assert(card&&card.plate===plate&&state===mode&&card.level===shape,JSON.stringify(o.userData))
      assert(card.sources.includes(source)&&refs[source])
      assert('ABCD'.includes(grade)&&grade.length===1)
      counts[grade]++
      ids.push(id)
      assert.equal(o.userData.dimension_assumptions,'D')
      if(meta.surface_stage>=2){
        assert.equal(o.userData.finish_level,'D')
        assert(o.material.vertexColors&&o.geometry.attributes.color.count===o.geometry.attributes.position.count)
        assert(o.material.metalness>=0&&o.material.roughness>0)
      }
      if(id==='dashuifa_outlets'){
        assert.equal(grade,'D')
        assert.equal(o.userData.per_tower,44)
        assert.equal(o.userData.inner+o.userData.outer,44)
        const tips=islands(o)
        const actual=tips.length
        if(meta.surface_stage>=3)for(const box of tips){
          const p=box.getCenter(new Vector3())
          p.y=box.max.y
          const matches=meta.water.streams.filter(v=>v.id===id&&p.distanceTo(new Vector3(...v.start))<.0001)
          assert.equal(matches.length,1,'Each jet must originate on a distinct tip')
        }
        assert.equal(actual,44)
        outlets.push(actual)
      }
      if(o.userData.inferred_relief)assert.equal(grade,'D')
      if(id==='dashuifa_towers'&&!o.userData.inferred_relief){
        assert.equal(o.userData.tier_count,13)
        towerAxes.push(new Box3().setFromObject(o,true).getCenter(new Vector3()).x)
      }
      if(id==='guanshuifa_screen'&&!o.userData.inferred_relief){
        const central=card.boxes.central
        const standard=new Vector3(central.width_m,central.height_m,central.depth_m)
        const matches=islands(o).filter(b=>Math.abs(b.getCenter(new Vector3()).x)<.0001&&b.getSize(new Vector3()).distanceTo(standard)<.0001)
        assert.equal(matches.length,1,'Could not identify the single centre screen '+key)
        anchors.stone_whd_m=matches[0].getSize(new Vector3()).toArray().map(measured)
      }
      if(id==='yuanyingguan_base'&&mode==='restored'&&!o.userData.inferred_relief){
        const centers=islands(o).map(b=>b.getCenter(new Vector3()).x)
        anchors.court_axis_m=measured(Math.max(...centers)-Math.min(...centers))
        assert(Math.abs(anchors.court_axis_m-card.boxes.outer.width_m)<.0001)
      }
      const a=o.geometry.attributes.position
      assert(a.count&&a.array.every(Number.isFinite))
      const bb=new Box3().setFromObject(o,true)
      assert(bb.min.y>=-1e-5&&bb.getSize(new Vector3()).length()>0,JSON.stringify({key,id,min:bb.min.y}))
      assert(o.geometry.index.array.every(v=>v>=0&&v<a.count))
      faces+=o.geometry.index.count/3
      transforms[o.userData.name??o.name]=o.matrixWorld.toArray()
    })
    assert(anchors.stone_whd_m)
    if(mode==='restored'){
      assert.equal(towerAxes.length,2)
      anchors.tower_axis_m=measured(Math.abs(towerAxes[0]-towerAxes[1]))
      for(const [k,field]of [[0,'tower_axis_m'],[1,'court_axis_m']]){
        const ref=materials.cameras[k].reference
        assert(Math.abs(anchors[field]/ref.metres-1)<.002&&anchors[field]>=ref.scenario_m[0]&&anchors[field]<=ref.scenario_m[1])
      }
    }
    if(tier==='mobile')assert.deepEqual(anchors,report.states['high/'+mode].anchors)
    assert.deepEqual(outlets,mode==='restored'?[44,44]:[])
    assert.deepEqual([...new Set(ids)].sort(),record.ids)
    assert.equal(faces,record.triangles)
    assert.equal(ids.length,record.meshes)
    if(tier==='mobile'){
      report.mobileTriangles+=faces
      assert.deepEqual(transforms,meshes['high/'+mode])
    }
    meshes[key]=transforms
    assert.equal(format.geometry.triangles,faces)
    report.states[key]={format,anchors,faces,meshes:ids.length,ids:[...new Set(ids)].length,bytes:bytes.length,counts,outlets}
    console.log(key,ids.length,'meshes',faces,'triangles',bytes.length,'bytes',JSON.stringify(counts))
  }
  for(const [k,m]of Object.entries(meshes[tier+'/ruins'])){
    assert.deepEqual(meshes[tier+'/restored'][k],m,'world matrix mismatch '+k)
  }
}
assert(report.mobileTriangles<=300000)
if(meta.surface_stage>=3){
  assert.deepEqual(materials.water,meta.water)
  assert.equal(meta.water.evidence_level,'D')
  const keys=new Set()
  for(const v of meta.water.streams){
    const [h,k]=[v.start[1],v.end[1]],dt=v.seconds,G=meta.water.gravity
    const vy=(k-h)/dt+G*dt*.5
    assert(v.radius>0&&dt>0&&vy>0&&vy<G*dt)
    assert(Math.abs(h+vy*dt-.5*G*dt*dt-k)<1e-5)
    if(v.id==='dashuifa_outlets')keys.add(v.start.join('/'))
    if(v.splash)assert(meta.water.surfaces.some(s=>Math.abs(k-s.y)<1e-5))
  }
  assert.equal(keys.size,88)
}
console.log('全站',bytes,'bytes，离线文件',pageBytes,'bytes')
if(process.argv.includes('--browser'))await checkBrowser()
write('../.build/model-tests.json',JSON.stringify(report,null,2)+'\n')
console.log('PASS · GLB + budget'+(report.views.length?' + browser':''))


async function checkBrowser(){
  const {chromium}=await import('playwright')
  const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']})
  const dist=resolve('dist')
  const standalone=pathToFileURL(resolve('../docs/model.html')).href
  const mime={'.html':'text/html','.css':'text/css','.js':'text/javascript','.glb':'model/gltf-binary','.webp':'image/webp'}
  const directory='../.build/qa'
  mkdir(directory,{recursive:true})
  report.chromium=browser.version()
  async function exercise(width,height,kind){
    const staticWeb=kind==='dist',flat=kind==='fallback'
    const p=await browser.newPage({viewport:{width,height},offline:!staticWeb,hasTouch:width<700,locale:'zh-CN'})
    p.setDefaultTimeout(10000)
    const errors=[]
    let requests=0
    p.on('pageerror',err=>errors.push(err.message.slice(0,400)))
    if(flat)await p.addInitScript(()=>{
      const original=HTMLCanvasElement.prototype.getContext
      HTMLCanvasElement.prototype.getContext=function(kind,...args){
        return kind==='webgl2'?null:original.call(this,kind,...args)
      }
    })
    if(staticWeb)await p.route('**/*',async route=>{
      const u=new URL(route.request().url())
      const file=resolve(dist,'.'+(u.pathname==='/'?'/index.html':u.pathname))
      if(u.origin!=='https://review.invalid'||!file.startsWith(dist+sep)||!mime[extname(file)]){
        errors.push(u.href.slice(0,200));return route.abort()
      }
      requests+=stat(file).size
      await route.fulfill({path:file,contentType:mime[extname(file)]})
    })
    else p.on('request',r=>{if(r.url().startsWith('http'))errors.push(r.url().slice(0,180))})
    const tag=kind+'-'+width
    const click=sel=>p.locator(sel).click()
    const canvas=p.locator('#canvas')
    const attr=key=>canvas.getAttribute('data-'+key)
    const fill=async n=>{
      await p.locator('#opacity').fill(String(n))
      assert.equal(await p.locator('#percentage').innerText(),n+'%')
      assert.equal(await p.locator('#plate').evaluate(el=>Number(getComputedStyle(el).opacity)),n/100)
    }
    const ready=async()=>{
      await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
      await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))))
    }
    const shot=async name=>{
      await ready()
      await p.mouse.move(0,0)
      await p.screenshot({path:directory+'/'+tag+'-'+name+'.png',fullPage:true,animations:'disabled'})
    }
    const checkWidth=async()=>{
      const size=await p.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth,
        extra:[...document.querySelectorAll('dialog[open],#frame:not([data-zoom]),.compare,.floating,#views')].filter(x=>x.getClientRects().length>0&&x.scrollWidth>x.clientWidth+1).map(x=>x.id||x.className)}))
      assert(size.document<=size.viewport,JSON.stringify(size))
      assert.deepEqual(size.extra,[])
    }
    const close=async()=>{await p.keyboard.press('Escape');assert(!await p.locator('dialog').isVisible())}
    try{
      await p.goto(staticWeb?'https://review.invalid/':standalone)
      await p.waitForSelector('body[data-state]')
      assert.equal(await p.locator('body').getAttribute('data-state'),flat?'flat':'ready',JSON.stringify(errors))
      if(!flat)await p.waitForSelector('#canvas[data-drawn]',{state:'attached'})
      await ready()
      await checkWidth()
      assert.equal(await p.locator('#title').innerText(),'大水法正面')
      assert.equal(await p.locator('#opacity').inputValue(),'0')
      assert.match(await p.locator('#annotation').innerText(),/44.*88.*每塔取 44/s)
      await shot('initial')
      const start=requests
      if(staticWeb)assert(start<8000000)
      if(meta.surface_stage>=3&&!flat){
        const stats=JSON.parse(await attr('flow-stats'))
        assert.deepEqual(stats.counts,{outlets:88,towers:24,lion:1,basins:91,deer:8,hounds:10})
        assert.equal(stats.streams,meta.water.streams.length)
        assert(stats.triangles>0&&stats.pool_faces>0&&report.mobileTriangles+stats.triangles+2+2*stats.points<=300000)
        assert.equal(await attr('flow'),'running')
        if(report.flow)assert.deepEqual(report.flow,stats)
        report.flow=stats
        if(staticWeb){
          const first=await p.locator('#frame').screenshot()
          await p.waitForTimeout(245)
          const next=await p.locator('#frame').screenshot()
          assert(!first.equals(next),'visible water must advance between frames')
        }
        await p.emulateMedia({reducedMotion:'reduce'})
        await p.waitForSelector('#canvas[data-flow="still"]',{state:'attached'})
        await ready()
        assert.equal(await attr('flow'),'still')
        const still=await p.locator('#frame').screenshot()
        await click('#flow');await ready()
        assert.equal(await attr('flow'),'off')
        assert(await p.locator('#flow').getAttribute('aria-pressed')==='false')
        assert(!(await p.locator('#frame').screenshot()).equals(still))
        await click('#flow');await ready()
        assert.equal(await attr('flow'),'still')
        if(width===1440)await shot('jets')
      }
      await click('#why')
      assert((await p.locator('#panel a').count())>=4)
      assert.match(await p.locator('#panelText').innerText(),/八十八根/)
      await checkWidth()
      await close()
      if(flat){
        assert(await p.locator('#whole').isDisabled())
        await click('#ruins');await click('#view3');await fill(50);await ready()
        assert(await p.locator('#render').isVisible())
        await click('#directory');assert.equal(await p.locator('.item').count(),24);await close()
      }else{
        assert.equal(Number(await attr('nodes')),meta.audit['mobile/restored'].meshes+meta.audit['mobile/ruins'].meshes)
        for(const [i,c] of meta.cameras.entries()){
          await click('#view'+(i+1))
          await click('#restored')
          await ready()
          assert.equal(await attr('plate'),String(c.plate))
          assert((await attr('visible')).split(',').every(id=>materials.cards[id].plate===c.plate))
          await click('#half')
          assert.equal(await p.locator('#opacity').inputValue(),'50')
          if(meta.surface_stage>=3){
            assert.equal(await attr('flow'),c.plate===15?'still':'off')
            assert.equal(await p.locator('#flow').isVisible(),c.plate===15)
          }
          const fit=await p.evaluate(()=>{
            const boxes=['canvas','render','plate'].map(id=>document.getElementById(id).getBoundingClientRect())
            const sizes=['render','plate'].map(id=>{const i=document.getElementById(id);return [i.naturalWidth,i.naturalHeight]})
            const rect=document.querySelector('.floating').getBoundingClientRect()
            return {sizes,covered:rect.bottom>boxes[0].top+.5,aligned:boxes.every(b=>b.x===boxes[0].x&&b.y===boxes[0].y&&b.width===boxes[0].width&&b.height===boxes[0].height)}
          })
          assert(fit.aligned&&!fit.covered,JSON.stringify(fit))
          assert.deepEqual(fit.sizes,[c.image_size,c.image_size])
          if(width>1150||width===390)await shot('overlay'+c.plate)
          await fill(26)
          await p.focus('#opacity');await p.keyboard.press('ArrowRight')
          assert.equal(await p.locator('#opacity').inputValue(),'27')
          await click('#plateOnly')
          assert.equal(await p.locator('#opacity').inputValue(),'100')
          await click('#modelOnly')
          await click('#ruins')
          assert.equal(await attr('state'),'ruins')
          if(meta.surface_stage>=3){
            await ready()
            assert.equal(await attr('flow'),'off')
            assert(await p.locator('#flow').isHidden())
          }
          const ids=(await attr('visible')).split(',').sort()
          assert.deepEqual(ids,meta.audit['mobile/ruins'].ids.filter(id=>materials.cards[id].plate===c.plate))
          if(width===1440)await shot('ruins'+c.plate)
          if(c.plate===15){
            await click('#only+.track')
            assert.deepEqual((await attr('visible')).split(','),['dashuifa_arch','dashuifa_wings'])
            await click('#only+.track')
          }
          await click('#restored')
          if(width===1440||(c.plate===15&&width<=390)){
            await click('#method')
            assert((await p.locator('#panelText').innerText()).includes(String(materials.cameras[i].accuracy.rms_px)))
            if(c.plate===15){
              const section=p.locator('#panelText details').filter({hasText:'40 处轮廓复核'})
              await section.locator('summary').click()
              assert.equal(await section.locator('tbody tr').count(),5)
              assert((await section.innerText()).includes(String(materials.cameras[i].accuracy.edges.front.max_y_px)))
              await checkWidth()
              await section.locator('table').scrollIntoViewIfNeeded()
              await shot('edges')
            }
            await close()
          }
        }
        await click('#view1');await click('#colors+.track')
        assert(await p.locator('#render').isHidden())
        if(meta.surface_stage>=3){await ready();assert.equal(await attr('flow'),'off')}
        if(width===1440)await shot('color')
        await click('#only+.track')
        const only=(await attr('visible')).split(',')
        assert(only.includes('dashuifa_arch')&&!only.includes('dashuifa_outlets')&&!only.includes('dashuifa_lion'))
        await click('#only+.track');await click('#colors+.track')
        await click('#whole')
        assert.equal(await attr('plate'),'all')
        assert.equal((await attr('visible')).split(',').length,24)
        if(width===1440)await shot('all')
        await fill(48)
        assert.equal(await attr('plate'),'15')
        await click('#reset')
        await ready()
        // A genuine ray intersection on the left tower, followed by a drag on the very same surface.
        const surface=p.locator('#surface')
        const bb=await surface.boundingBox()
        const x=bb.width*.125,y=bb.height*.63
        await surface.click({position:{x,y}})
        assert((await p.locator('#panelTitle').innerText()).includes('塔'))
        assert((await p.locator('#panelText').innerText()).includes('D 级推演复原'))
        await checkWidth()
        if(width===1440||width===390)await shot('card')
        await close()
        const frame=await attr('drawn')
        const drag=async()=>{
          const r=await surface.boundingBox()
          const sx=r.x+r.width*.5,sy=r.y+r.height*.43
          await p.mouse.move(sx,sy);await p.mouse.down()
          await p.mouse.move(sx+r.width*.18,sy+r.height*.18,{steps:4});await p.mouse.up()
          await ready()
        }
        await drag()
        assert.equal(await p.locator('#viewtype').innerText(),'自由视角')
        assert.notEqual(frame,await attr('drawn'))
        assert(await p.locator('#render').isHidden())
        if(width===1440)await shot('orbit')
        await click('#half')
        assert(await p.locator('#render').isVisible())
        await click('#expand')
        await click('#zoomIn');await click('#zoomIn')
        await checkWidth()
        assert.equal(await p.locator('#frame').evaluate(el=>getComputedStyle(el).overflow),'hidden')
        await drag()
        assert.equal(await p.locator('#zoomScale').innerText(),'2×')
        assert.match(await p.locator('#sheet').getAttribute('style'),/scale\(2\)/)
        await fill(68)
        assert.equal(await p.locator('#zoomScale').innerText(),'2×')
        if(width===1440||width===390)await shot('zoom')
        await p.keyboard.press('Escape')
        assert.equal(await p.locator('#zoomScale').innerText(),'1×')
        await click('#reset')
        await click('#directory')
        assert.equal(await p.locator('button.item').count(),24)
        if(width===1440){
          for(const [id,r] of Object.entries(materials.cards)){
            await click('[data-card="'+id+'"]')
            assert.equal(await p.locator('#panelTitle').innerText(),r.name)
            assert.equal(await p.locator('#panel table').count(),Object.keys(r.boxes).length+(Object.keys(r.extra).length?1:0))
            assert.equal(await p.locator('#panelText .reference').count(),r.sources.length)
            await click('#back')
          }
        }
        await close()
        if(kind==='file'&&width===390)report.touch=await checkTouch(p,ready,directory)
      }
      assert.deepEqual(errors,[])
      report.views.push({kind,width,height,network_requests_bytes:start})
      console.log(tag,height,'OK',staticWeb?'首屏 '+start+' bytes':'offline')
    }catch(e){
      console.log('失败',tag,'errors',errors)
      await p.screenshot({path:directory+'/'+tag+'-failed.png',fullPage:true})
      throw e
    }finally{await p.close()}
  }
  try{
    for(const args of [[1440,980,'file'],[390,844,'file'],[1280,800,'dist'],[390,844,'dist'],[768,1024,'file'],[320,690,'file'],[390,844,'fallback']]){
      await exercise(...args)
    }
  }finally{await browser.close()}
}
