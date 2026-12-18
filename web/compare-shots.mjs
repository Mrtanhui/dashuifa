// Nine unretouched browser screenshots per build. The contact sheet clips the viewport only.
import {chromium} from 'playwright'
import assert from 'node:assert/strict'
import {readFileSync as read,writeFileSync as write,mkdirSync as mkdir} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const [name='white',file='../docs/white-model.html',opt='']=process.argv.slice(2)
assert(/^[a-z0-9-]+$/.test(name))
const remote=/^https?:\/\//.test(file)
const url=remote?file:pathToFileURL(resolve(file)).href
const base=(opt==='private'?'../.build/round4/':'../docs/screens/')+name
mkdir(base,{recursive:true})
const sha=buf=>createHash('sha256').update(buf).digest('hex')
const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']})
const results={build:name,browser:browser.version(),...(remote?{url}:{html_sha256:sha(read(file))}),frames:[]}
const raw=[]
try{
  const p=await browser.newPage({viewport:{width:1500,height:950},offline:!remote,reducedMotion:'reduce',locale:'zh-CN',deviceScaleFactor:1})
  p.setDefaultTimeout(24000)
  const errors=[],samples=[]
  if(remote){
    results.http_sha256={}
    await p.setExtraHTTPHeaders({'Cache-Control':'no-cache'})
    p.on('response',res=>{
      const u=new URL(res.url())
      if(u.origin!==new URL(url).origin)return
      const prefix=new URL('.',url).pathname
      const local=u.pathname.slice(prefix.length)||'index.html'
      if(!/^(index\.html|(assets|images|models)\/[\w.-]+)$/.test(local))return
      samples.push(res.body().then(body=>{
        const h=sha(body)
        if(h!==sha(read('dist/'+local)))errors.push('mismatched deployment · '+local)
        results.http_sha256[local]=h
      }).catch(()=>errors.push('response check failed · '+local)))
    })
  }
  p.on('pageerror',e=>errors.push(e.message.slice(0,140)))
  p.on('request',r=>{if(/^https?:/.test(r.url())&&(!remote||new URL(r.url()).origin!==new URL(url).origin))errors.push('unexpected origin')})
  await p.goto(url,{waitUntil:'load'})
  await p.waitForSelector('body[data-state=ready]')
  await p.waitForSelector('#canvas[data-drawn]',{state:'attached'})
  await p.evaluate(()=>document.fonts.ready)
  const $=n=>p.locator('#'+n)
  const series=[15,14,16]
  for(const [index,plate] of series.entries()){
    await $('view'+(index+1)).click()
    await $('restored').click()
    assert.equal(await $('canvas').getAttribute('data-plate'),String(plate))
    for(const n of [0,50,100]){
      await $('opacity').fill(String(n))
      await p.mouse.move(0,0)
      await p.evaluate(async()=>{
        await Promise.all([...document.images].map(img=>img.decode()))
        await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
      })
      const diag=await p.evaluate(()=>{
        const el=id=>document.getElementById(id)
        const {x,y,width,height}=el('frame').getBoundingClientRect()
        const sizes=['canvas','render','plate'].map(id=>{
          const {x,y,width,height}=el(id).getBoundingClientRect()
          return [x,y,width,height]
        })
        return {width,height,x,y,flow:el('canvas').dataset.flow,coincident:sizes.every(b=>b.every((v,i)=>Math.abs(v-sizes[0][i])<.1)),render:!el('render').hidden,opacity:Number(getComputedStyle(el('plate')).opacity),source:[el('plate').naturalWidth,el('plate').naturalHeight],label:el('viewtype').innerText,controls:el('opacity').getBoundingClientRect().bottom<=innerHeight}
      })
      assert(diag.coincident&&diag.controls&&diag.render&&diag.opacity===n/100,JSON.stringify(diag))
      if(/^(03|04)-/.test(name))assert.equal(diag.flow,plate===15&&n<100?'still':'off')
      const filename=plate+'-'+n+'.jpg'
      const snap=await p.screenshot({path:base+'/'+filename,fullPage:true,animations:'disabled',type:'jpeg',quality:91})
      raw.push({n,plate,diag,data:'data:image/jpeg;base64,'+snap.toString('base64')})
      results.frames.push({plate,n,...diag,filename,sha256:sha(snap)})
    }
  }
  await Promise.all(samples)
  if(remote){
    for(const key of ['index.html','models/restored.glb','models/ruins.glb',...series.flatMap(k=>['plate','restored'].map(t=>'images/'+k+'-'+t+'.webp'))])assert(results.http_sha256[key],'missing response '+key)
  }
  assert.deepEqual(errors,[])
  const contact=await p.evaluate(async shots=>{
    const c=document.createElement('canvas')
    c.width=2220;c.height=1510
    const g=c.getContext('2d')
    g.fillStyle='#faf8f2';g.fillRect(0,0,c.width,c.height)
    g.fillStyle='#993215';g.font='600 32px sans-serif'
    for(const [j,name]of ['0%　模型','50%　同机位叠图','100%　铜版画'].entries())g.fillText(name,40+j*720,55)
    for(const [i,s]of shots.entries()){
      const im=new Image();im.src=s.data;await im.decode()
      const {x,y,width,height}=s.diag
      const u=40+(i%3)*720,v=132+Math.floor(i/3)*460
      g.fillStyle='#183834';g.font='600 30px sans-serif'
      if(i%3===0)g.fillText('第 '+s.plate+' 幅    '+({15:'大水法',14:'远瀛观',16:'观水法'})[s.plate],u,v-16)
      g.drawImage(im,x,y,width,height,u,v,700,700*height/width)
    }
    return c.toDataURL('image/jpeg',.94)
  },raw)
  write(base+'/index.jpg',Buffer.from(contact.split(',')[1],'base64'))
  write(base+'/capture.json',JSON.stringify(results,null,2)+'\n')
  console.log('PASS',name,results.frames.length,'screens from live browser',results.html_sha256?.slice(0,10)||url)
}finally{await browser.close()}
