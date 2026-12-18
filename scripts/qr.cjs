// Install the pinned CLI-only QR dependencies into .tools/deploy.
const {resolve}=require('node:path')
const {readFileSync}=require('node:fs')
const lib=name=>require(resolve(__dirname,'../.tools/deploy/node_modules',name))
const QRCode=lib('qrcode'),jsQR=lib('jsqr'),{PNG}=lib('pngjs')
const assert=require('node:assert/strict')
const targets={'qr.png':'https://dashuifa.pages.dev/','qr-github.png':'https://mrtanhui.github.io/dashuifa/'}
if(process.argv[2]){
  const u=new URL(process.argv[2])
  assert(u.protocol==='http:'&&/^(?:192\.168\.|10\.|172\.(?:1[6-9]|2\d|3[01])\.)/.test(u.hostname)&&u.pathname==='/'&&!u.username&&!u.password)
  targets['qr-lan.png']=u.href
}
async function make(){
  for(const [name,url] of Object.entries(targets)){
    const file=resolve(__dirname,'../docs',name)
    await QRCode.toFile(file,url,{type:'png',errorCorrectionLevel:'Q',width:520,margin:5,color:{dark:'#112c28ff',light:'#ffffffff'}})
    const {data,width,height}=PNG.sync.read(readFileSync(file))
    const scan=jsQR(new Uint8ClampedArray(data),width,height)
    assert.equal(scan?.data,url)
    console.log('PASS',name,width+' x '+height,scan.data)
  }
}
make().catch(e=>{console.error(e);process.exitCode=1})

