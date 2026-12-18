// The printable sheet contains a private address. Only write to the ignored local path.
import {chromium} from 'playwright'
import {createRequire} from 'node:module'
import {readFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const local=createRequire(resolve('.tools/deploy/package.json'))
const jsQR=local('jsqr'),{PNG}=local('pngjs')
const qr=img=>jsQR(new Uint8ClampedArray(img.data),img.width,img.height)?.data
const inputs=['qr.png','qr-github.png','qr-lan.png'].map(name=>{
  const img=readFileSync('docs/'+name)
  const url=new URL(qr(PNG.sync.read(img)))
  assert(!url.username&&!url.password&&!url.search&&!url.hash)
  return {target:url.href,uri:'data:image/png;base64,'+img.toString('base64')}
})
assert.equal(inputs[0].target,'https://dashuifa.pages.dev/')
assert.equal(inputs[1].target,'https://mrtanhui.github.io/dashuifa/')
assert(/^http:\/\/(?:192\.168\.|10\.|172\.(?:1[6-9]|2\d|3[01])\.)/.test(inputs[2].target))
const browser=await chromium.launch()
try{
  const page=await browser.newPage({viewport:{width:1110,height:504},offline:true,deviceScaleFactor:2})
  await page.setContent('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><style>'+[
    '*{box-sizing:border-box}body{margin:0;background:#f6f4ed;color:#16342d;font-family:"PingFang SC",system-ui,sans-serif;padding:26px 32px}',
    'header{display:flex;align-items:center;gap:21px;padding:0 0 19px}header span{color:#974020;letter-spacing:.08em;font-weight:650;font-size:18px;border-left:1px solid #b6bbaa;padding-left:20px}h1{font:700 35px "Songti SC",serif;margin:0;letter-spacing:.09em}',
    'article{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;text-align:center}section{background:white;border:1px solid #dedfd3;border-radius:10px;padding:16px 0 21px}',
    'h2{margin:0;font:620 21px -apple-system,"PingFang SC",sans-serif;line-height:1.45}img{display:block;width:260px;height:260px;margin:5px auto;image-rendering:pixelated}',
    'small{font-family:ui-monospace,monospace;font-size:16px;letter-spacing:-.04em;color:#47605a}footer{font-size:17px;margin-top:16px;text-align:center;color:#496156;letter-spacing:.045em}'
  ].join('')+'</style><body><header><h1>大水法重生</h1><span>西洋楼三景 · 扫码预览</span></header><article></article><footer>微信「扫一扫」打开预览。局域网入口需手机和预览电脑接入同一 Wi-Fi。</footer></body></html>')
  const rects=await page.evaluate(async rows=>{
    const names=['Cloudflare Pages','GitHub Pages','局域网 · 同一 Wi-Fi']
    const images=[]
    for(const [i,item] of rows.entries()){
      const section=document.createElement('section'),title=document.createElement('h2'),note=document.createElement('small')
      const img=new Image()
      img.src=item.uri
      title.innerText=names[i]
      note.innerText=item.target.replace(/^https?:\/\//,'').replace(/\/$/,'')
      section.append(title,img,note)
      document.querySelector('article').append(section)
      images.push(img)
    }
    await Promise.all(images.map(i=>i.decode()))
    await document.fonts.ready
    return images.map(i=>{const r=i.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(n=>Math.round(n*devicePixelRatio))})
  },inputs)
  const image=PNG.sync.read(await page.screenshot({path:'docs/qr-lan-sheet.png',fullPage:true}))
  for(const [i,[x,y,w,h]] of rects.entries()){
    const crop=new PNG({width:w,height:h})
    PNG.bitblt(image,crop,x,y,w,h,0,0)
    assert.equal(qr(crop),inputs[i].target)
  }
  console.log('PASS · QR sheet decoded 3/3')
}finally{await browser.close()}
