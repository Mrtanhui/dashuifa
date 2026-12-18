// Mobile-layout QA against the published site, not a test of a physical handset.
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import {createHash} from 'node:crypto'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const [key,engine='chromium',address='']=process.argv.slice(2)
const sites={cf:'https://dashuifa.pages.dev/',gh:'https://mrtanhui.github.io/dashuifa/',lan:address}
assert(Object.hasOwn(sites,key)&&['chromium','webkit'].includes(engine))
const endpoint=new URL(sites[key])
if(key==='lan')assert(/^http:\/\/(?:192\.168\.|10\.|172\.(?:1[6-9]|2\d|3[01])\.)/.test(endpoint.origin)&&endpoint.pathname==='/')
const qa=resolve('../.build/qa')
mkdirSync(qa,{recursive:true})
if(engine==='webkit')process.env.PLAYWRIGHT_BROWSERS_PATH=resolve('../.tools/pw-webkit')
const driver=(await import('playwright'))[engine]
const browser=await driver.launch(engine==='chromium'?{args:['--enable-unsafe-swiftshader']}:undefined)
const label='online-'+key+'-'+engine
const checksum=data=>createHash('sha256').update(data).digest('hex')
const capture={service:key,engine,version:browser.version(),viewport:{width:390,height:844},dpr:2,tests:[]}
const prefix=endpoint.pathname
const expected=JSON.parse(readFileSync('../.build/model-tests.json')).initialAssets
try{
  const p=await browser.newPage({viewport:capture.viewport,isMobile:true,hasTouch:true,locale:'zh-CN',deviceScaleFactor:capture.dpr})
  const errors=[],promises=[],seen={}
  p.setDefaultTimeout(35000)
  p.on('pageerror',e=>errors.push(e.name))
  p.on('response',r=>{
    if(!/^https?:/.test(r.url()))return
    const url=new URL(r.url())
    if(url.origin!==endpoint.origin||!url.pathname.startsWith(prefix))return errors.push('invalid origin')
    const name=url.pathname.slice(prefix.length)||'index.html'
    if(!/^(index\.html|(assets|images|models)\/[\w.-]+)$/.test(name))return errors.push('unexpected asset')
    if(r.status()!==200)return errors.push(name+' HTTP '+r.status())
    promises.push(r.body().then(buf=>{
      const sha256=checksum(buf)
      if(sha256!==checksum(readFileSync('dist/'+name)))errors.push(name+' mismatch')
      seen[name]={sha256,bytes:buf.length}
    }).catch(()=>errors.push(name+' read')))
  })
  const el=id=>p.locator('#'+id)
  const tap=id=>el(id).tap()
  const stat=id=>el('canvas').getAttribute('data-'+id)
  const settle=async()=>{
    await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
    await p.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok()))))
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await Promise.all(promises)
    assert.deepEqual(errors,[])
  }
  const shot=name=>p.screenshot({path:qa+'/'+label+'-'+name+'.png',fullPage:true})
  await p.goto(endpoint.href,{waitUntil:'load',timeout:60000})
  await p.waitForSelector('body[data-state=ready]')
  await p.waitForSelector('#canvas[data-drawn]',{state:'attached'})
  await settle()
  assert.deepEqual(Object.keys(seen).sort(),expected.slice().sort())
  capture.first_bytes=Object.values(seen).reduce((a,b)=>a+b.bytes,0)
  assert(capture.first_bytes<8_000_000)
  capture.tests.push('first-view')
  await shot('first')
  assert.equal(await stat('flow'),'running')
  for (const on of [false,true]){
    await tap('flow')
    assert.equal(await el('flow').getAttribute('aria-pressed'),String(on))
    await p.waitForSelector(on?'#canvas[data-flow=running]':'#canvas[data-flow=off]',{state:'attached',timeout:5000})
    await settle()
    assert.equal(await stat('flow'),on?'running':'off')
  }
  capture.tests.push('water')
  for(const [i,plate] of [15,14,16].entries()){
    await tap('view'+(i+1))
    await tap('restored')
    await settle()
    assert.equal(await stat('plate'),String(plate))
    for(const [id,value] of [['half',50],['plateOnly',100],['modelOnly',0]]){
      await tap(id)
      await settle()
      assert.equal(await el('opacity').inputValue(),String(value))
      assert.equal(await el('plate').evaluate(e=>Number(getComputedStyle(e).opacity)),value/100)
      if(value===50)await shot('half'+plate)
    }
    await tap('ruins')
    await settle()
    assert.equal(await stat('state'),'ruins')
    assert.equal(await stat('flow'),'off')
    capture.tests.push(plate+'-three-opacity-modes-and-ruins')
  }
  await tap('view1');await tap('restored')
  await tap('why')
  assert.match(await el('panelText').innerText(),/每塔[\s\S]*44[\s\S]*88/)
  await tap('close');await tap('method')
  assert.match(await el('panelText').innerText(),/颜家珍.*第 64 页.*1\.14.*2\.20.*0\.63/)
  assert.equal(await p.locator('a[href*="scribd"]').count(),0)
  await tap('close')
  await p.locator('#only+.track').tap()
  await settle()
  assert.equal(await stat('flow'),'off')
  assert(!String(await stat('visible')).includes('outlets'))
  await p.locator('#only+.track').tap()
  await tap('whole')
  await settle()
  assert.equal(await el('whole').getAttribute('aria-pressed'),'true')
  await shot('whole')
  await tap('reset')
  await settle()
  capture.tests.push('jet-conflict','screen-citation','shape-filter','whole-axis','reset')
  capture.assets=Object.keys(seen).length
  assert.equal(capture.assets,17)
  capture.assets_sha256=seen
  writeFileSync(qa+'/'+label+'.json',JSON.stringify(capture,null,2)+'\n')
  console.log('PASS',key,engine,capture.version,capture.assets,'matched',capture.first_bytes,'bytes',capture.tests.length,'checks')
}finally{await browser.close()}
