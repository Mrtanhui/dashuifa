// Package a self-contained, local review copy. Never inline material from the research cache.
import {readFileSync as read, writeFileSync as write} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
let html=read('dist/index.html','utf8')
const licenses=['three/LICENSE','meshoptimizer/LICENSE.md'].map(p=>read('node_modules/'+p,'utf8')).join('\n')
write('dist/THIRD_PARTY_NOTICES.txt',licenses)
const allowed=JSON.parse(read('../.build/public-list.json','utf8'))
const embedded={}
for(const [path,origin]of Object.entries(allowed)){
  assert(/^(models\/(restored|ruins)\.glb|images\/1[456]-(plate|thumb|ruins|restored)\.webp)$/.test(path))
  assert(['model','render','src_0001','src_0002','src_0003'].includes(origin))
  const kind=path.endsWith('.glb')?'model/gltf-binary':'image/webp'
  embedded[path]='data:'+kind+';base64,'+read('dist/'+path).toString('base64')
}
html=html.replace(/<link rel="stylesheet" crossorigin href="\.\/(assets\/[^"]+)">/g,(_,name)=>'<style>'+read('dist/'+name,'utf8')+'</style>')
html=html.replace(/<script type="module" crossorigin src="\.\/(assets\/[^"]+)"><\/script>/g,(_,name)=>
  '<!--\n'+licenses+'\n--><script type="module">\nwindow.__FILES__='+JSON.stringify(embedded)+';\n'+
  read('dist/'+name,'utf8').replace(/<\/script/gi,'<\\/script')+'\n</script>')
assert(!html.includes('="./assets/')&&html.includes('window.__FILES__='))
const size=Buffer.byteLength(html)
assert(size<8_000_000)
write('../docs/white-model.html',html)
console.log('离线白模已嵌入',Object.keys(embedded).length,'项资源，',size,'bytes')
