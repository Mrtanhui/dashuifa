import {chromium} from 'playwright'
import {pathToFileURL,fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const browser=await chromium.launch({args:['--enable-unsafe-swiftshader']})
try{
  const p=await browser.newPage({offline:true,viewport:{width:1440,height:960}})
  p.on('pageerror',e=>console.log('error',String(e).slice(0,300)))
  p.on('console',e=>console.log(e.type(),e.text().slice(0,200)))
  await p.goto(pathToFileURL(resolve('../docs/white-model.html')).href)
  await p.locator('body[data-state]').waitFor({timeout:12000})
  const shot=async (name,selector='body')=>{
    await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode())))
    await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))))
    await p.locator(selector).screenshot({path:'../.build/ui-'+name+'.png',animations:'disabled',timeout:12000})
    console.log(name,await p.evaluate(()=>[document.body.dataset.state,document.documentElement.scrollWidth,document.documentElement.scrollHeight,document.querySelector('canvas').dataset.drawn]))
  }
  await shot('initial')
  if(await p.locator('body').getAttribute('data-state')==='ready'){
    await p.locator('#whole').click()
    await p.mouse.move(1,1)
    await shot('all','#frame')
    await p.locator('#reset').click()
    await p.locator('#colors+.track').click()
    await shot('color','#frame')
    await p.locator('#colors+.track').click()
    await p.focus('#surface')
    await p.keyboard.press('ArrowUp')
    await shot('live','#frame')
    await p.click('#reset')
  }
  await p.click('#half')
  await p.mouse.move(0,0)
  await shot('half','#frame')
  await p.click('#modelOnly')
  await p.click('#why')
  await shot('conflict','#panel')
  await p.keyboard.press('Escape')
  for(const [width,height]of [[1280,800],[1024,768],[768,1024],[390,844],[320,720]]){
    await p.setViewportSize({width,height});await shot(width)
  }
}finally{await browser.close()}
