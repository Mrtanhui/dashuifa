// Encode each Blender bufferView losslessly; no remeshing or merging of evidence groups.
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import Meshopt from 'meshoptimizer'
const {MeshoptEncoder: encoder, MeshoptDecoder: decoder}=Meshopt
await Promise.all([encoder.ready,decoder.ready])
process.chdir(fileURLToPath(new URL('..',import.meta.url)))
const ext='EXT_meshopt_compression'
function chunk(n){const b=Buffer.alloc(4);b.writeUInt32LE(n);return b}
function align(b,pad=0){return Buffer.concat([b,Buffer.alloc((-b.length)&3,pad)])}
function compress(src){
  assert.equal(src.toString('ascii',0,4),'glTF')
  const jsonLen=src.readUInt32LE(12)
  const data=JSON.parse(src.subarray(20,20+jsonLen))
  const bytes=src.subarray(28+jsonLen)
  assert.equal(data.buffers.length,1)
  const ids=JSON.stringify(data.nodes)
  let offset=0
  const parts=[]
  for(const [i,view] of data.bufferViews.entries()){
    const refs=data.accessors.filter(a=>a.bufferView===i)
    assert.equal(refs.length,1,'Expected un-interleaved vertex or index stream')
    const el=refs[0],count=el.count,size=view.byteLength/count
    // The index sequence codec preserves the exact corner order, including provoking vertices.
    const mode=view.target===34963?'INDICES':'ATTRIBUTES'
    const start=view.byteOffset||0
    const source=bytes.subarray(start,start+view.byteLength)
    const buf=Buffer.from(encoder.encodeGltfBuffer(source,count,size,mode))
    const check=Buffer.alloc(source.length)
    decoder.decodeGltfBuffer(check,count,size,buf,mode)
    assert(check.equals(source),'Non-lossless buffer compression')
    view.buffer=1
    view.extensions={[ext]:{buffer:0,byteOffset:offset,byteLength:buf.length,byteStride:size,count,mode}}
    const padded=align(buf)
    parts.push(padded);offset+=padded.length
  }
  data.extensionsUsed=[...new Set([...(data.extensionsUsed||[]),ext])]
  data.extensionsRequired=[...new Set([...(data.extensionsRequired||[]),ext])]
  data.buffers=[{byteLength:offset},{...data.buffers[0],extensions:{[ext]:{fallback:true}}}]
  assert.equal(ids,JSON.stringify(data.nodes))
  const encoded=align(Buffer.from(JSON.stringify(data)),32)
  return Buffer.concat([Buffer.from('glTF'),chunk(2),chunk(28+encoded.length+offset),chunk(encoded.length),
    Buffer.from('JSON'),encoded,chunk(offset),Buffer.from('BIN\0'),...parts])
}
const scene=JSON.parse(fs.readFileSync('data/scene.json'))
fs.mkdirSync('data/models/mobile',{recursive:true})
for (const state of ['restored','ruins']){
  const source=fs.readFileSync('.build/plain/'+state+'.glb')
  const result=compress(source)
  fs.writeFileSync('data/'+scene.models.mobile[state],result)
  for(const version of ['mobile','high']){
    const b=fs.readFileSync('data/'+scene.models[version][state])
    const rec=scene.audit[version+'/'+state]
    rec.bytes=b.length
    rec.sha256=createHash('sha256').update(b).digest('hex')
    rec.codec=version==='mobile'?ext:'none'
  }
  console.log(state,source.length,'→',result.length,'bytes, lossless')
}
fs.writeFileSync('data/scene.json',JSON.stringify(scene,null,2)+'\n')

