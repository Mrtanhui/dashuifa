// Test the standalone artifact with a second rendering engine. No HTTP server or network.
import assert from 'node:assert/strict'
import {existsSync,readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const home=resolve('../.tools/pw-webkit')
if(existsSync(home))process.env.PLAYWRIGHT_BROWSERS_PATH=home
const {webkit}=await import('playwright')
const reportFile='../.build/model-tests.json'
const report=JSON.parse(readFileSync(reportFile,'utf8'))
const url=pathToFileURL(resolve('../docs/model.html')).href
const browser=await webkit.launch()
const results={version:browser.version(),screens:[]}
mkdirSync('../.build/qa',{recursive:true})
async function exercise(width,height){
  const page=await browser.newPage({viewport:{width,height},hasTouch:width<700,locale:'zh-CN'})
  // On macOS this WebKit's network-offline switch also prevents file: navigations.
  // Reject all HTTP(S) at the route and fail the test if any request was attempted.
  await page.route(/^https?:/,r=>r.abort())
  page.setDefaultTimeout(12000)
  const issues=[]
  page.on('pageerror',e=>issues.push(e.message.slice(0,160)))
  page.on('request',r=>{if(r.url().startsWith('http'))issues.push(r.url().slice(0,160))})
  const el=id=>page.locator('#'+id)
  const click=async id=>el(id).click()
  const assertFrame=async(n,title,mode='restored')=>{
    await page.waitForFunction(([n,title,mode])=>document.querySelector('#opacity').value===String(n)
        &&document.querySelector('#title').innerText===title
        &&document.getElementById(mode).getAttribute('aria-pressed')==='true',[n,title,mode])
    await page.evaluate(()=>Promise.all(['render','plate'].map(id=>document.getElementById(id).decode())))
    assert.equal(await el('plate').evaluate(i=>Number(getComputedStyle(i).opacity)),n/100)
    assert.equal(await el('percentage').textContent(),n+'%')
    assert.equal(await el('opacity').getAttribute('aria-valuetext'),'铜版画 '+n+'%，模型 '+(100-n)+'%')
    const fits=await page.evaluate(()=>{
      const [a,b]=['render','plate'].map(id=>document.getElementById(id))
      const [A,B]=[a,b].map(i=>i.getBoundingClientRect())
      return a.naturalWidth>1000&&a.naturalWidth===b.naturalWidth&&a.naturalHeight===b.naturalHeight&&
        A.width>0&&A.x===B.x&&A.y===B.y&&A.width===B.width&&A.height===B.height&&document.documentElement.scrollWidth<=innerWidth
    })
    assert(fits,'frame does not fit '+title+' '+width)
  }
  try{
    await page.goto(url+'#15-50')
    await page.waitForSelector('body[data-state]')
    const state=await page.locator('body').getAttribute('data-state')
    assert(['ready','flat'].includes(state))
    await assertFrame(50,'大水法正面')
    await page.screenshot({path:'../.build/qa/webkit-'+width+'.png',fullPage:true,animations:'disabled'})
    await click('why')
    assert.match(await el('panelText').innerText(),/八十八根/)
    await click('close')
    await click('method')
    const edges=page.locator('#panelText details').filter({hasText:'40 处轮廓复核'})
    await edges.locator('summary').click()
    assert.equal(await edges.locator('tbody tr').count(),5)
    assert(await el('panel').evaluate(d=>d.scrollWidth<=d.clientWidth+1))
    await click('close')
    await click('plateOnly')
    await assertFrame(100,'大水法正面')
    await click('modelOnly')
    await assertFrame(0,'大水法正面')
    await click('ruins')
    await assertFrame(0,'大水法正面','ruins')
    await click('view2')
    await click('restored')
    await el('opacity').fill('33')
    await assertFrame(33,'远瀛观正面')
    await click('method')
    assert.match(await el('panelText').innerText(),/fSpy/)
    await click('close')
    await click('view3')
    await click('half')
    await assertFrame(50,'观水法正面')
    await click('directory')
    assert.equal(await page.locator('button.item').count(),24)
    await click('close')
    await page.goto(url+'#16-ruins')
    await assertFrame(0,'观水法正面','ruins')
    await page.goto(url+'#14-50')
    await assertFrame(50,'远瀛观正面')
    if(state==='ready'){
      await page.waitForSelector('#canvas[data-drawn]',{state:'attached'})
      assert.equal(await el('canvas').getAttribute('data-nodes'),String(report.states['mobile/restored'].meshes+report.states['mobile/ruins'].meshes))
      await page.locator('#colors + .track').click()
      assert(await el('legend').isVisible())
      await click('whole')
      assert.equal(await el('canvas').getAttribute('data-plate'),'all')
      await click('reset')
      assert.equal(await el('canvas').getAttribute('data-plate'),'14')
    }else assert(await el('whole').isDisabled())
    assert.deepEqual(issues,[])
    results.screens.push({width,height,state})
    console.log('WebKit',browser.version(),width,height,state,'PASS')
  }catch(e){console.error('WebKit errors',issues);throw e}
  finally{await page.close()}
}
try{
  await exercise(1280,800)
  await exercise(390,844)
  report.webkit=results
  writeFileSync(reportFile,JSON.stringify(report,null,2)+'\n')
}finally{await browser.close()}
