// Remove private JPEG APP1/APP13 and COM metadata from derivative files.
// Leave colour profiles and the original entropy-coded image bytes untouched.
const {readFileSync,writeFileSync,realpathSync}=require('node:fs')
const {resolve,dirname,basename}=require('node:path')
const assert=require('node:assert/strict')
const allowed=['thumbs','preview'].map(d=>resolve(__dirname,'../docs',d))
for(const path of process.argv.slice(2)){
  const p=realpathSync(path)
  assert(allowed.includes(dirname(p))&&/^src_\d+(-alt)?\.jpg$/.test(basename(p)))
  const src=readFileSync(p)
  assert.equal(src.readUInt16BE(0),0xffd8)
  let i=2,parts=[src.subarray(0,2)]
  while(i<src.length){
    const tag=src.readUInt16BE(i)
    assert((tag&0xff00)===0xff00)
    if(tag===0xffda||tag===0xffd9)break
    const size=src.readUInt16BE(i+2)
    assert(size>=2&&i+size+2<=src.length)
    if(![0xffe1,0xffed,0xfffe].includes(tag))parts.push(src.subarray(i,i+size+2))
    i+=size+2
  }
  assert(i<src.length)
  const out=Buffer.concat([...parts,src.subarray(i)])
  assert(out.subarray(-src.length+i).equals(src.subarray(i)))
  if(out.length!==src.length)writeFileSync(p,out)
}
