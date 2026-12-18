// Validate the delivered file, then validate its real geometry after lossless CPU decoding.
// Khronos glTF-Validator 2.0.0-dev.3.10 does not itself understand EXT_meshopt_compression.
import validator from 'gltf-validator'
import assert from 'node:assert/strict'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'

const extension='EXT_meshopt_compression'
const uint=n=>{const b=Buffer.alloc(4);b.writeUInt32LE(n);return b}
async function decode(bytes){
  await MeshoptDecoder.ready
  const n=bytes.readUInt32LE(12), doc=JSON.parse(bytes.subarray(20,20+n))
  const encoded=bytes.subarray(28+n)
  assert.equal(doc.buffers.length,2)
  assert(doc.buffers[1].extensions[extension].fallback)
  assert.equal(doc.buffers[0].byteLength,encoded.length)
  const size=doc.buffers[1].byteLength
  const raw=Buffer.alloc(Math.ceil(size/4)*4)
  for(const v of doc.bufferViews){
    const f=v.extensions[extension]
    const offset=v.byteOffset??0, start=f.byteOffset??0
    assert.equal(f.buffer,0)
    assert.equal(v.buffer,1)
    assert.equal(start%4,0)
    assert(start+f.byteLength<=encoded.length&&offset+v.byteLength<=size)
    assert.equal(v.byteLength,f.count*f.byteStride)
    MeshoptDecoder.decodeGltfBuffer(raw.subarray(offset,offset+v.byteLength),f.count,f.byteStride,
      encoded.subarray(start,start+f.byteLength),f.mode,f.filter)
    v.buffer=0
    delete v.extensions[extension]
    if(!Object.keys(v.extensions).length)delete v.extensions
  }
  for(const key of ['extensionsUsed','extensionsRequired']){
    doc[key]=doc[key].filter(x=>x!==extension)
    if(!doc[key].length)delete doc[key]
  }
  doc.buffers=[{byteLength:size}]
  const json=Buffer.from(JSON.stringify(doc))
  const block=Buffer.concat([json,Buffer.alloc((-json.length)&3,32)])
  return Buffer.concat([Buffer.from('glTF'),uint(2),uint(28+block.length+raw.length),uint(block.length),
    Buffer.from('JSON'),block,uint(raw.length),Buffer.from('BIN\0'),raw])
}

async function inspect(bytes,compressed){
  const {issues,info}=await validator.validateBytes(new Uint8Array(bytes),{maxIssues:100})
  assert.equal(issues.numErrors+issues.numWarnings,0,JSON.stringify(issues.messages.slice(0,3)))
  for(const v of issues.messages)assert(compressed&&(
    (v.code==='UNSUPPORTED_EXTENSION' && v.message.includes(extension))||
    (v.code==='UNUSED_OBJECT'&&v.pointer==='/buffers/0')
  ),JSON.stringify(v))
  return {errors:issues.numErrors,warnings:issues.numWarnings,
    info:issues.messages.map(m=>m.code),triangles:info.totalTriangleCount}
}
export async function verifyGLB(bytes,mobile){
  const file=await inspect(bytes,mobile)
  const geometry=mobile?await inspect(await decode(bytes),false):file
  return {validator:validator.version(),file,geometry}
}
