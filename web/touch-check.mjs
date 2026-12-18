import assert from 'node:assert/strict'

// A touch-capable Chromium viewport, not a claim about handset frame rate or WebKit.
export async function checkTouch(p,ready,directory){
  const session=await p.context().newCDPSession(p)
  const tap=id=>p.locator('#'+id).tap()
  const coords=async(id,x=.5,y=.5)=>{
    const el=p.locator('#'+id)
    await el.scrollIntoViewIfNeeded()
    const b=await el.boundingBox()
    return {x:b.x+b.width*x,y:b.y+b.height*y}
  }
  const touch=async(type,...locations)=>session.send('Input.dispatchTouchEvent',{
    type:'touch'+type,touchPoints:locations.map((point,id)=>({...point,id}))})
  const shots=[]
  try{
    await tap('reset')
    const pos=await coords('surface',.125,.63)
    await p.touchscreen.tap(pos.x,pos.y)
    assert.match(await p.locator('#panelTitle').innerText(),/塔/)
    await tap('close')
    const l=await coords('surface',.39,.45),r=await coords('surface',.61,.45)
    await touch('Start',l,r)
    await touch('Move',{x:l.x-20,y:l.y},{x:r.x+20,y:r.y})
    await touch('Move',{x:l.x-32,y:l.y},{x:r.x+32,y:r.y})
    await touch('End')
    await ready()
    assert.equal(await p.locator('#viewtype').innerText(),'自由视角')
    await tap('reset')
    const slider=await coords('opacity',0,.5)
    await touch('Start',{x:slider.x+10,y:slider.y})
    await touch('Move',await coords('opacity',.3,.5))
    await touch('Move',await coords('opacity',.69,.5))
    await touch('End')
    const alpha=Number(await p.locator('#opacity').inputValue())
    assert(alpha>60&&alpha<80,'触摸滑块读数 '+alpha)
    await tap('half')
    await tap('expand')
    await tap('zoomIn')
    await tap('zoomIn')
    const mid=await coords('surface')
    const before=await p.locator('#sheet').getAttribute('style')
    await touch('Start',mid)
    await touch('Move',{x:mid.x-72,y:mid.y})
    await touch('End')
    await ready()
    assert.notEqual(before,await p.locator('#sheet').getAttribute('style'))
    assert.equal(await p.locator('#opacity').inputValue(),'50')
    for(const [width,height] of [[844,390],[667,375],[568,320]]){
      await p.setViewportSize({width,height})
      await ready()
      const rects=await p.evaluate(()=>Object.fromEntries(['zoomIn','zoomScale','expand','frame','opacity','half','restored'].map(id=>{
        const r=document.getElementById(id).getBoundingClientRect()
        return [id,[r.left,r.top,r.right,r.bottom]]
      })))
      await p.screenshot({path:directory+'/touch-'+width+'-compare.png'})
      for(const [id,[x,y,x2,y2]] of Object.entries(rects)){
        assert(x>=-.5&&x2<=width+.5&&y>=-.5&&y2<=height+.5&&x2>x&&y2>y,id+' '+JSON.stringify(rects))
      }
      assert(rects.expand[3]<=rects.frame[1]+.5&&rects.opacity[1]>=rects.frame[3]-.5)
      await tap('zoomScale')
      assert.equal(await p.locator('#zoomScale').innerText(),'1×')
      await tap('zoomIn')
      shots.push([width,height])
    }
    await tap('expand')
    await p.setViewportSize({width:390,height:844})
    await tap('reset')
    await ready()
    assert.equal(await p.locator('#opacity').inputValue(),'0')
    assert.equal(await p.locator('#zoomScale').innerText(),'1×')
    return {pinch:true,pick:true,slider_percent:alpha,pan:true,reset:true,landscape:shots}
  }finally{await session.detach()}
}
