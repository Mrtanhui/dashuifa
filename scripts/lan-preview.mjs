// Same-Wi-Fi preview. No directory listing, write endpoints, logging or proxy.
import {createServer} from 'node:http'
import {readFileSync,realpathSync} from 'node:fs'
import {networkInterfaces} from 'node:os'
import {join,resolve,extname,sep} from 'node:path'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const base=fileURLToPath(new URL('..', import.meta.url))
const hosts=Object.values(networkInterfaces()).flat().filter(s=>s.family==='IPv4'&&!s.internal&&/^(?:192\.168\.|10\.|172\.(?:1[6-9]|2\d|3[01])\.)/.test(s.address))
const host=process.argv[2]||hosts.find(s=>s.address.startsWith('192.168.'))?.address||hosts[0]?.address
const port=Number(process.argv[3]||4173)
assert(hosts.some(s=>s.address===host)&&port>1024&&port<65536,'Choose a private IPv4 address assigned to this computer.')
const root=resolve(base,'web/dist')
assert.equal(realpathSync(root),root)
const types={'.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.html':'text/html; charset=utf-8','.txt':'text/plain; charset=utf-8','.webp':'image/webp','.glb':'model/gltf-binary','.png':'image/png'}
const allowed=/^\/(?:index\.html|THIRD_PARTY_NOTICES\.txt|assets\/index-[\w-]+\.(?:js|css)|images\/1[456]-(?:plate|thumb|restored|ruins)\.webp|models\/(?:restored|ruins)\.glb)$/
const server=createServer((req,res)=>{
  const end=n=>{res.writeHead(n);res.end()}
  if(!['GET','HEAD'].includes(req.method))return end(405)
  if(req.headers.host!==host+':'+port)return end(403)
  const path=req.url.split('?')[0]||'/'
  const name=path==='/'?'/index.html':path
  if(!allowed.test(name))return end(404)
  try{
    const file=join(root,name)
    if(realpathSync(file)!==file||!file.startsWith(root+sep))return end(404)
    const buf=readFileSync(file)
    res.writeHead(200,{'Content-Type':types[extname(file)],'Content-Length':buf.length,'Cache-Control':'no-store','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'})
    res.end(req.method==='GET'?buf:undefined)
  }catch{return end(404)}
})
server.listen(port,host,()=>console.log('Wi-Fi preview http://'+host+':'+port+'/'))
for(const signal of ['SIGINT','SIGTERM'])process.on(signal,()=>server.close())

