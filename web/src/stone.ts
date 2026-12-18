import type { MeshStandardMaterial } from 'three'
import content from './content.json'

// No UV atlas. Keep the pattern in metres as the camera or screen size changes.
const noise = `
varying vec3 vStonePosition;
float stoneHash(vec3 p){
  vec3 h=fract(p*vec3(.1031,.1030,.0973));
  h+=dot(h,h.yxz+33.33);
  return fract((h.x+h.y)*h.z);
}
float stoneNoise(vec3 p){
  vec3 a=floor(p), t=fract(p); t=t*t*(3.-2.*t);
  vec3 u=vec3(1.,0.,0.),v=u.yxz,w=u.yzx;
  return mix(
    mix(mix(stoneHash(a),stoneHash(a+u),t.x),
        mix(stoneHash(a+v),stoneHash(a+v+u),t.x),t.y),
    mix(mix(stoneHash(a+w),stoneHash(a+w+u),t.x),
        mix(stoneHash(a+w+v),stoneHash(a+w+v+u),t.x),t.y),t.z);
}
`
const grain=content.finish.grain
export function finish(m:MeshStandardMaterial){
  if(m.userData.localFinish)return m
  m.userData.localFinish=true
  const ground=m.name.endsWith('ground')
  const stone=m.name.endsWith('carved')||m.name.endsWith('other')
  // The camera has no environment map. Retain a legible diffuse component on bronze.
  m.metalness=Math.min(m.metalness,.34)
  m.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 vStonePosition;\n'+shader.vertexShader.replace(
      '#include <begin_vertex>','#include <begin_vertex>\n vStonePosition=(modelMatrix*vec4(position,1.)).xyz;')
    shader.fragmentShader=noise+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec3 grainP=vStonePosition*vec3(.51,1.24,.77)*${grain.veins};
      float warp=stoneNoise(grainP);
      float cloud=stoneNoise(grainP*2.+warp*.62);
      float seam=abs(.56*cloud+.44*warp-.446);
      float screenM=length(fwidth(vStonePosition));
      float hairline=(1.-smoothstep(0.,.019+screenM*.22,seam))*(1.-smoothstep(.01,.16,screenM));
      float sand=(stoneNoise(vStonePosition*${grain.pores}.0)-.5)*(1.-smoothstep(.007,.05,screenM));
      ${ground?`if(diffuseColor.g>diffuseColor.r){
        float leaf=stoneNoise(vStonePosition*${grain.foliage});
        float fleck=clamp(.67*leaf+.17*warp+.16*cloud+.13*sand,0.,1.);
        diffuseColor.rgb*=mix(vec3(.4,.5,.49),vec3(1.95,1.65,1.13),smoothstep(.275,.74,fleck));
      }else`:''}{
        diffuseColor.rgb*=vec3(.91,.90,.87)+.168*(warp-.36)+.14*(cloud-.48)
          +${grain.tint}*sand-hairline*vec3(.17,.175,.172);
      }
      diffuseColor.rgb*=.82+.18*smoothstep(.0,.63,vStonePosition.y);
    `)
    if(stone)shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      roughnessFactor=clamp(roughnessFactor+.17*(cloud-.5)+.26*sand,.32,.92);
    `)
  }
  m.customProgramCacheKey=()=>stone?'veined':ground?'planted':'matte'
  return m
}
