// SPDX-License-Identifier: GPL-3.0-or-later
// Offline batch driver. The only solver here is fSpy's own, from a pinned local checkout.
const fs = require("node:fs"), path = require("node:path"), cp = require("node:child_process")
const root = path.resolve(__dirname, "../..")
const ts = require(path.join(root, "web/node_modules/typescript"))
const repo = process.env.FSPY_SOURCE || path.join(root, ".tools/fSpy")
const commit = cp.execFileSync("git",["-C",repo,"rev-parse","HEAD"],{encoding:"utf8"}).trim()
if (commit !== "702189ec5acbbd2c8ba492db0e52ecb5fc908f5c") throw Error("Check the pinned fSpy revision")
cp.execFileSync("git", ["-C",repo,"diff","--exit-code","HEAD","--","src/gui"])
require.extensions[".ts"] = (module, filename) => {
  if (!filename.startsWith(path.join(repo, "src")+path.sep)) throw Error(filename)
  const code=ts.transpileModule(fs.readFileSync(filename,"utf8"),{
    compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2019}
  })
  module._compile(code.outputText, filename)
}
const f = key => require(path.join(repo,"src/gui",key))
const Solver = f("solver/solver").default
const {Axis, PrincipalPointMode1VP} = f("types/calibration-settings")
const {CalibrationMode} = f("types/global-settings")
const defaults = Object.assign({},...["calibration-settings","control-points-state","global-settings","result-display-settings"].map(k=>f("defaults/"+k)))
const dir = path.join(root,"data/calibration")
const check = process.argv.includes("--check")
const config = JSON.parse(fs.readFileSync(path.join(dir,"observations.json")))
const sources = fs.readFileSync(path.join(root,"data/sources.jsonl"),"utf8").trim().split("\n").map(s=>JSON.parse(s))
const blob = (file, data) => {
  if (!check) fs.writeFileSync(file,data)
  else if (!fs.readFileSync(file).equals(Buffer.from(data))) throw Error("Mismatch "+file)
}
function solve(key, p, delta=0, save=false) {
  const [w,h] = p.pixels
  const norm = ([x,y]) => ({x:x/w, y:y/h})
  const {lines,origin,reference,principal,focus_px} = p
  const base = structuredClone(defaults.defaultCalibrationSettingsBase)
  const settings = structuredClone(defaults.defaultCalibrationSettings1VP)
  const controls = structuredClone(defaults.defaultControlPointsStateBase)
  const one = structuredClone(defaults.defaultControlPointsState1VP)
  const image = {width:w,height:h}
  base.cameraData.customSensorWidth = 36
  base.cameraData.customSensorHeight = 36*h/w
  base.firstVanishingPointAxis = Axis.PositiveY
  base.secondVanishingPointAxis = Axis.PositiveX
  base.referenceDistanceAxis = Axis.PositiveX
  base.referenceDistance = reference.metres
  controls.firstVanishingPoint.lineSegments = lines.map(line=>line.map(norm))
  controls.origin = controls.referenceDistanceAnchor = norm(origin)
  // fSpy v1 uses relative offsets, measured along a ray from origin to the horizontal VP.
  controls.referenceDistanceHandleOffsets = reference.x.map(x=>(x-origin[0])/w)
  controls.principalPoint=norm(principal)
  one.horizon = [[0.15*w,principal[1]], [0.85*w,principal[1]]].map(norm)
  settings.principalPointMode = PrincipalPointMode1VP.Manual
  settings.absoluteFocalLength = (focus_px+delta)*36/w
  const result=Solver.solve1VP(base,settings,controls,one,image)
  if (result.errors.length || !result.cameraParameters) throw Error(key+JSON.stringify(result.errors))
  const cameraParameters=result.cameraParameters
  const state={
    globalSettings:{...defaults.defaultGlobalSettings,calibrationMode:CalibrationMode.OneVanishingPoint,imageOpacity:0.72},
    calibrationSettingsBase:base, calibrationSettings1VP:settings,
    calibrationSettings2VP:defaults.defaultCalibrationSettings2VP,
    controlPointsStateBase:controls,controlPointsState1VP:one,controlPointsState2VP:defaults.defaultControlPointsState2VP,
    cameraParameters, resultDisplaySettings:defaults.defaultResultDisplaySettings
  }
  const safe=(k,v)=>{if(typeof v==="number"&&!isFinite(v)) throw Error(key+" nonfinite "+k);return v}
  const meta=Buffer.from(JSON.stringify(state,safe))
  const vp=cameraParameters.vanishingPoints.map(a=>[(1+a.x)*w/2,(h-w*a.y)/2])
  if(vp[1][0]<w || vp[1][0]<principal[0]) throw Error("Reference axis reversed "+key)
  const cam=cameraParameters.cameraTransform.rows
  if(cam[2][1]<0.9 || cam[1][3]>=0) throw Error("Invalid up vector or view direction")
  const handles=Solver.referenceDistanceHandlesWorldPositions(controls,Axis.PositiveX,w,h,cameraParameters)
  const handleDistance=handles[0].subtracted(handles[1]).length
  if(Math.abs(handleDistance-reference.metres)>1e-6)throw Error("Reference mismatch")
  if(save){
    const src=sources.find(s=>s.id===p.source)
    if(!src.usable_in_product || src.license!=="public_domain") throw Error("Rights")
    const jpg=fs.readFileSync(path.join(root,src.local_path))
    if(require("node:crypto").createHash("sha256").update(jpg).digest("hex")!==src.sha256)throw Error("Wrong original")
    const header=Buffer.alloc(16)
    header.write("fspy")
    header.writeUInt32LE(1,4)
    header.writeUInt32LE(meta.length,8)
    header.writeUInt32LE(jpg.length,12)
    const name=path.join(dir,"plate-"+key)
    blob(name+".fspy",Buffer.concat([header,meta,jpg]))
    const info={solver:"stuffmatic/fSpy "+require(path.join(repo,"package.json")).version, commit, mode:"Solver.solve1VP",
      source:p.source, image_sha256:src.sha256, reference_m:handleDistance, warnings:result.warnings,
      vp_px:vp[0], cameraParameters}
    blob(name+".json",JSON.stringify(info,safe,2)+"\n")
    console.log(key,"VP",vp[0].map(x=>x.toFixed(2)), "lens", settings.absoluteFocalLength.toFixed(2),"mm",
      "camera",cam.slice(0,3).map(row=>row[3].toFixed(2)), "warnings", result.warnings)
  }
  return cameraParameters
}
for(const key of ["15","14","16"])solve(key,config[key],0,true)

// Rerun the very same solver at the corners of the stated sensitivity envelope.
// These artificial line fits are only scenarios, never saved as field observations.
const tests={}
for(const [key,p] of Object.entries(config)){
  tests[key]=[]
  const [u,v]=p.origin
  for(const focal of p.focus_test_px)for(const y of p.test_vp_y)
  for(const size of p.reference.scenario_m)for(const e of [-p.pick_px,p.pick_px]){
    const q=structuredClone(p)
    q.focus_px=focal
    q.reference.metres=size
    q.reference.x[0]-=e
    q.reference.x[1]+=e
    q.principal=[u+2,y+2]
    q.lines=q.lines.map(([a,b])=>[a,[b[0],a[1]+(y-a[1])*(b[0]-a[0])/(u-a[0])]])
    const c=solve(key,q)
    tests[key].push({focus:focal,vpY:y,ref:size,handleOffset:e,principal:q.principal,world:c.cameraTransform.rows})
  }
}
fs.mkdirSync(path.join(root,'.build'),{recursive:true})
fs.writeFileSync(path.join(root,'.build/fspy-sensitivity.json'),JSON.stringify(tests))
