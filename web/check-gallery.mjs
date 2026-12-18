import { chromium } from 'playwright'
import { strict as assert } from 'node:assert'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
const url=pathToFileURL(resolve('../docs/gallery.html')).href
const browser=await chromium.launch()
try {
  for(const [width,height] of [[1250,900],[390,844]]) {
    const p=await browser.newPage({viewport:{width,height},offline:true})
    const errors=[]
    p.on('pageerror',e=>errors.push(e.message))
    await p.goto(url)
    assert.equal(await p.locator('article:visible').count(),6)
    assert(await p.evaluate(()=>[...document.querySelectorAll('article img')].every(i=>i.complete&&i.naturalWidth>0)))
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await p.screenshot({path:'../.build/gallery-'+width+'.png'})
    for(const [group,count] of [['engraving',3],['photo',3],['all',6]]){
      await p.locator('[data-filter="'+group+'"]').click()
      assert.equal(await p.locator('article:visible').count(),count)
    }
    await p.locator('.pic').first().click()
    assert(await p.locator('dialog').isVisible())
    await p.keyboard.press('Escape')
    assert(!await p.locator('dialog').isVisible())
    assert.deepEqual(errors,[])
    await p.close()
    console.log('Offline gallery OK',width,height)
  }
} finally {await browser.close()}
