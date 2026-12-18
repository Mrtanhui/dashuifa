import {
  BufferGeometry, DepthTexture, DoubleSide, Float32BufferAttribute, InstancedBufferAttribute,
  InstancedBufferGeometry, Mesh, MeshBasicMaterial, Points, Scene, ShaderMaterial,
  Vector2, Vector3, WebGLRenderTarget,
} from 'three'
import type { Camera, WebGLRenderer } from 'three'
import content from './content.json'

const w=content.water
const jet=w.streams
const gravity=w.gravity
const radial=6,segments=19,drops=17
// One projection for the stone, bronze, water, transient droplets and plate.
// Only redraw the depth buffer on a change of camera, filtering, resize or input.
const depth=`
uniform sampler2D cover;
uniform bool locked;
uniform vec2 pixelSize;
uniform float sec;
void occlusion(){
  if(locked){
    float sceneZ=texture2D(cover,gl_FragCoord.xy/pixelSize).r;
    if(gl_FragCoord.z>sceneZ+.00000015)discard;
  }
}
`
const path=`
uniform float sec;
uniform float g;
attribute vec3 sourcePoint;
attribute vec3 hitPoint;
attribute vec4 pulse;
vec3 parabola(float t){
   vec3 p=mix(sourcePoint,hitPoint,t);
   p.y+=.5*g*pulse.x*pulse.x*t*(1.-t);
   return p;
}
`
const streamVertex=path+`
varying vec4 stream;
varying vec2 sparkle;
void main(){
  float t=position.z;
  vec3 p=parabola(t);
  vec3 dir=hitPoint-sourcePoint;
  dir.y+=g*pulse.x*pulse.x*(.5-t);
  vec3 tangent=normalize(dir);
  vec3 normalA=normalize(cross(tangent,abs(tangent.x)>.985?vec3(0.,0.,1.):vec3(1.,0.,0.)));
  vec3 normalB=cross(tangent,normalA);
  vec3 outward=normalA*position.x+normalB*position.y;
  float travel=t*pulse.x-sec+pulse.z;
  float wobble=sin(travel*31.4)+.37*sin(87.*travel);
  float spread=pulse.y*(.86+.23*wobble+.27*t);
  p+=spread*outward+normalA*(pulse.y*t*.61*sin(18.*travel));
  vec3 eye=normalize(cameraPosition-p);
  stream=vec4(t,travel,dot(outward,eye),max(.0,dot(outward,normalize(vec3(-.42,.7,.4)))));
  sparkle=vec2(travel*42.+pulse.z, pulse.w);
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}
`
const streamFragment=depth+`
varying vec4 stream;
varying vec2 sparkle;
void main(){
  occlusion();
  float glint=sin(sparkle.x+stream.z*2.)*.5+.5;
  float rim=pow(1.-abs(stream.z),2.);
  float strand=.48*glint+.55*stream.w+.36*rim;
  vec3 col=mix(vec3(.24,.50,.53),vec3(.94,1.,1.),smoothstep(.11,.93,strand));
  float tail=1.-.35*smoothstep(.46,.94,stream.x);
  gl_FragColor=vec4(col,tail*(.31+.30*glint+.14*rim)*sparkle.y);
  #include <colorspace_fragment>
}
`
const sprayVertex=path+`
uniform vec2 pixelSize;
varying float shine;
void main(){
  float phase=fract(position.x+sec/pulse.x);
  vec3 p=parabola(phase);
  float drift=phase*phase;
  float r=pulse.y*(.3+drift*4.);
  p+=vec3(cos(position.y),position.z-.53,sin(position.y))*r;
  vec4 mv=viewMatrix*vec4(p,1.);
  gl_Position=projectionMatrix*mv;
  float pixelPerM=pixelSize.y*projectionMatrix[1][1]*.5/max(.1,-mv.z);
  gl_PointSize=clamp(pulse.y*pixelPerM*(1.+position.z),1.,5.);
  shine=(.22+.64*position.z)*smoothstep(.04,.31,phase)*pulse.w;
}
`
const sprayFragment=depth+`
varying float shine;
void main(){
  occlusion();
  vec2 uv=gl_PointCoord*2.-1.;
  float strength=1.-smoothstep(.21,1.,dot(uv,uv));
  gl_FragColor=vec4(.83,.96,1.,strength*shine);
  #include <colorspace_fragment>
}
`
const poolVertex=`
varying vec3 localPos;
void main(){
  localPos=position;
  gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);
}
`
const poolFragment=depth+`
varying vec3 localPos;
void main(){
  occlusion();
  vec2 p=localPos.xz;
  float a=sin(dot(p,vec2(4.7,5.6))+sec*1.72);
  float b=sin(dot(p,vec2(-2.3,9.5))-sec*1.37+a*.55);
  float c=sin(p.x*7.+p.y*14.-sec*2.36+b);
  vec3 n=normalize(vec3(.077*a+.022*c,1.,.059*b+.063*c));
  vec3 v=normalize(cameraPosition-localPos);
  vec3 reflected=reflect(-v,n);
  float fresnel=pow(1.-abs(dot(n,v)),3.);
  float spec=pow(max(0.,dot(reflected,normalize(vec3(-.28,.37,-.83)))),58.);
  float crest=smoothstep(.81,.997,a*b)*.22;
  vec3 col=mix(vec3(.049,.213,.197),vec3(.60,.815,.842),.37*fresnel+.176*(b*.5+.5)+crest);
  gl_FragColor=vec4(col+vec3(.46,.48,.43)*spec,.67+.20*fresnel);
  #include <colorspace_fragment>
}
`
const waveVertex=`
uniform float sec;
attribute vec3 hitPoint;
attribute vec2 tempo;
varying vec2 at;
varying float alpha;
void main(){
  at=position.xy;
  float age=fract(sec*.69+tempo.x);
  alpha=1.-age;
  vec3 p=hitPoint+vec3(at.x,0.,at.y)*tempo.y*(.38+age*1.83);
  gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}
`
const waveFragment=depth+`
varying vec2 at;
varying float alpha;
void main(){
  occlusion();
  float r=length(at);
  float wave=smoothstep(.68,.76,r)*(1.-smoothstep(.76,.91,r));
  float foam=1.-smoothstep(.0,.53,r);
  gl_FragColor=vec4(.77,.942,.95,(wave*.47+foam*.83)*alpha);
  #include <colorspace_fragment>
}
`
const rand=(n:number)=>{const f=Math.sin(492.75*n+1.08)*137.8;return f-Math.floor(f)}
function streamGeometry(){
  const geo=new InstancedBufferGeometry(),coords=[],idx=[]
  for(let j=0;j<=segments;j++)for(let i=0;i<radial;i++){
    const t=i*2*Math.PI/radial
    coords.push(Math.cos(t),Math.sin(t),j/segments)
    if(j===0)continue
    const a=(j-1)*radial+i,b=(j-1)*radial+(i+1)%radial
    idx.push(a,b,a+radial,a+radial,b,b+radial)
  }
  geo.setAttribute('position',new Float32BufferAttribute(coords,3))
  geo.setIndex(idx)
  geo.instanceCount=jet.length
  return geo
}
function makeRows(stream:InstancedBufferGeometry,points:BufferGeometry){
  const a:number[]=[],b:number[]=[],d:number[]=[],p:number[]=[],start:number[]=[],end:number[]=[],pulse:number[]=[]
  for(const [i,v] of jet.entries()){
    const tint=v.id.endsWith('basins')?.86:v.id.endsWith('towers')?.9:1
    const time=[v.seconds,v.radius,rand(i),tint]
    a.push(...v.start);b.push(...v.end);d.push(...time)
    for(let k=0;k<drops;k++){
      p.push((k+rand(i*k))/drops,rand(i*555+k)*Math.PI*2,rand(i+k*545))
      start.push(...v.start);end.push(...v.end);pulse.push(...time)
    }
  }
  for(const [key,dim,s,t] of [['sourcePoint',3,a,start],['hitPoint',3,b,end],['pulse',4,d,pulse]] as const){
    stream.setAttribute(key,new InstancedBufferAttribute(Float32Array.from(s),dim))
    points.setAttribute(key,new Float32BufferAttribute(t,dim))
  }
  points.setAttribute('position',new Float32BufferAttribute(p,3))
}
function rings(){
  const geometry=new InstancedBufferGeometry()
  const impacts=jet.filter(v=>v.splash)
  geometry.setAttribute('position',new Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3))
  geometry.setIndex([0,2,1,2,0,3])
  geometry.setAttribute('hitPoint',new InstancedBufferAttribute(Float32Array.from(impacts.flatMap(v=>v.end)),3))
  geometry.setAttribute('tempo',new InstancedBufferAttribute(Float32Array.from(impacts.flatMap((v,i)=>[rand(i),v.radius*6.7])),2))
  geometry.instanceCount=impacts.length
  return geometry
}
function sheets(objs:Mesh[]){
  // Take the actual triangulation of the top of each pool bed. No rectangle over the banks.
  const coords:number[]=[],v=new Vector3()
  let count=0
  for(const surf of w.surfaces){
    const o=objs.find(o=>o.userData.state==='restored'&&o.userData.evidence_id===surf.id&&!o.userData.inferred_relief)
    if(!o)throw Error('缺少池面依据')
    const g=o.geometry,p=g.attributes.position,idx=g.index!
    const before=coords.length
    for(let i=0;i<idx.count;i+=3){
      const face=[]
      for(let k=0;k<3;k++){
        v.fromBufferAttribute(p,idx.getX(i+k)).applyMatrix4(o.matrixWorld)
        if(Math.abs(v.y-surf.base)<1e-4)face.push(v.x,surf.y,v.z)
      }
      if(face.length===9)coords.push(...face)
    }
    if(coords.length<=before)throw Error('池底与水位不匹配')
    count+=coords.length-before
  }
  if(count%9!==0)throw Error('水面拓扑错误')
  return new BufferGeometry().setAttribute('position',new Float32BufferAttribute(coords,3))
}
export class Water{
  private water=new Scene()
  private occluder=new MeshBasicMaterial({colorWrite:false,side:DoubleSide})
  private target=new WebGLRenderTarget(1,1,{depthTexture:new DepthTexture(1,1)})
  private globals={cover:{value:this.target.depthTexture},locked:{value:false},pixelSize:{value:new Vector2()},sec:{value:0},g:{value:gravity}}
  private dirty=true
  readonly stats
  constructor(objs:Mesh[]){
    const stream=streamGeometry(),points=new BufferGeometry(),ring=rings(),pool=sheets(objs)
    makeRows(stream,points)
    const add=(geometry:BufferGeometry,vertexShader:string,fragmentShader:string,order:number,isPoints=false)=>{
      const mat=new ShaderMaterial({vertexShader,fragmentShader,uniforms:this.globals,transparent:true,
        depthTest:true,depthWrite:false,toneMapped:false})
      const mesh=isPoints?new Points(geometry,mat):new Mesh(geometry,mat)
      mesh.frustumCulled=false
      mesh.renderOrder=order
      this.water.add(mesh)
    }
    add(pool,poolVertex,poolFragment,0)
    add(ring,waveVertex,waveFragment,1)
    add(stream,streamVertex,streamFragment,2)
    add(points,sprayVertex,sprayFragment,3,true)
    const triangles=pool.attributes.position.count/3+(ring.index!.count/3)*ring.instanceCount+(stream.index!.count/3)*jet.length
    this.stats={triangles,streams:jet.length,points:points.attributes.position.count,pool_faces:pool.attributes.position.count/3,counts:w.counts}
  }
  invalidate(){this.dirty=true}
  render(renderer:WebGLRenderer,scene:Scene,camera:Camera,time:number,locked:boolean){
    const size=renderer.getDrawingBufferSize(this.globals.pixelSize.value)
    if(locked){
      if(this.dirty||size.x!==this.target.width||size.y!==this.target.height){
        this.target.setSize(size.x,size.y)
        scene.overrideMaterial=this.occluder
        renderer.setRenderTarget(this.target)
        renderer.render(scene,camera)
        renderer.setRenderTarget(null)
        scene.overrideMaterial=null
        this.dirty=false
      }
    }else renderer.render(scene,camera)
    this.globals.sec.value=time
    this.globals.locked.value=locked
    renderer.autoClear=locked
    renderer.render(this.water,camera)
    renderer.autoClear=true
  }
}
