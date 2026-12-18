import content from './content.json'
export type Axis='width_m'|'height_m'|'depth_m'
export type Dimensions=Record<Axis,number>&{levels:Record<Axis,string>,scenario_m:Record<Axis,number[]>}
export type Card={
  name:string,material:string,plate:number,level:string,main:string,shape:string,present:string,confidence:number,unknown:string,
  assumption:string,sources:string[],ruin_note:string,
  extra:Record<string,{metres:number,level:string,scenario_m:number[],expression:string}>,dims:Dimensions&{scope:string,scale_transfer:string},boxes:Record<string,Dimensions>
}
export type Camera=(typeof content.cameras)[number]
export type Mode='ruins'|'restored'
export const {cameras,ties}=content
export const cards=content.cards as Record<string, Card>
export const sources=content.sources as Record<string,typeof content.sources.src_0001>
export const labels:Record<number,string>={15:'第十五幅',14:'第十四幅',16:'第十六幅'}
export const titles:Record<number,string>={15:'大水法正面',14:'远瀛观正面',16:'观水法正面'}
export const grades:Record<string,string>={A:'现存实物',B:'一手图像',C:'研究文献',D:'推演复原'}
export const get=<T extends HTMLElement=HTMLElement>(id:string)=>document.getElementById(id) as T
declare global {interface Window {__FILES__?:Record<string,string>}}
const revisions:Record<string,string>=content.revisions
export const asset=(name:string)=>window.__FILES__?.[name]??'./'+name+'?v='+revisions[name]
export const pic=(plate:number,kind:string)=>asset('images/'+plate+'-'+kind+'.webp')
export const clean=(s:string)=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
export function link(id:string,text?:string){
  const src=sources[id]
  const u=new URL(src.url)
  if(!['https:','http:'].includes(u.protocol))throw new Error('来源网址协议错误')
  return '<a href="'+clean(u.href)+'" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">'+clean(text??src.title)+'</a>'
}
const drawings:Record<string,string>={
  flow:'M12 2C9 6.5 4 10.5 4 15a8 8 0 0 0 16 0c0-4.5-5-8.5-8-13ZM8 15c0 2.5 2.1 4 4 4',
  book:'M12 6C8 3 4 4 2 4v15c4-1 7-1 10 1 3-2 6-2 10-1V4c-2 0-6-1-10 2v14',
  ruler:'m3 15 12-12 6 6L9 21zM6 12l3 3m0-6 2 2m1-5 3 3',
  cube:'m12 2 9 5v10l-9 5-9-5V7zM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5',
  reset:'M4 11a8 8 0 1 1 1.5 6M4 5v6h6',
  expand:'M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6',
  reduce:'M10 4v6H4m10-6v6h6M4 14h6v6m4 0v-6h6',
  layers:'M2 7l10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
  blend:'M11 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14zm2 0a7 7 0 1 1 0 14 7 7 0 0 1 0-14zm-2 2v10m2-10v10',
  camera:'M4 6h4l2-3h4l2 3h4a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2zM16 13a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  info:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0M12 11v5m0-8v.2',
  bookmark:'M6 3h12v18l-6-4-6 4zM12 7v3m0 3v.1',
  arrow:'M4 12h16m-6-6 6 6-6 6',left:'M20 12H4m6-6-6 6 6 6',
  close:'M5 5l14 14M5 19 19 5',chevron:'m9 6 6 6-6 6',tick:'m4 12 5 5L20 6',
}
export function icon(name:string){
  return '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+drawings[name]+'"/></svg>'
}
