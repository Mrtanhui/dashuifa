import {
  Color, DirectionalLight, EdgesGeometry, HemisphereLight, LineBasicMaterial,
  LineSegments, Mesh, MeshStandardMaterial, OrthographicCamera, Scene, WebGLRenderer,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const status = document.querySelector('#status')!
const canvas = document.querySelector('canvas')!

async function checkProbe() {
  const scene = new Scene()
  const { scene: model } = await new GLTFLoader().loadAsync('/__probe__/probe.glb')
  scene.add(model)
  const cube = scene.getObjectByName('TEST_ONLY')
  if (!(cube instanceof Mesh)) throw new Error('测试网格缺失')
  const { evidence_id, evidence_level, test_only } = cube.userData
  if (test_only !== true || evidence_id !== '__probe__' || evidence_level !== 'D') {
    throw new Error('GLB 自定义属性不匹配')
  }
  const renderer = new WebGLRenderer({ canvas, antialias: true })
  renderer.setSize(800, 800, false)
  scene.background = new Color(0xe8e8da)
  cube.material = new MeshStandardMaterial({ color: 0x477d6f, roughness: 1 })
  cube.add(new LineSegments(new EdgesGeometry(cube.geometry), new LineBasicMaterial({ color: 0xf7efd9 })))
  const key = new DirectionalLight(0xfff5dd, 3)
  key.position.set(-3, 5, 2)
  scene.add(key, new HemisphereLight(0xffffff, 0xa1b6b5, 1.15))
  const camera = new OrthographicCamera(-2.3, 2.3, 2.3, -2.3, 0.1, 30)
  camera.position.set(4, 3, 5)
  camera.lookAt(0, 0, 0)
  renderer.render(scene, camera)
  if (renderer.info.render.triangles !== 12) throw new Error('测试网格渲染异常')
  document.querySelector('#key')!.textContent = evidence_id
  document.querySelector('#level')!.textContent = evidence_level + ' · 推演复原'
  status.textContent = '自检通过 · 属性已读回'
  document.body.dataset.result = 'pass'
}

checkProbe().catch(error => {
  status.textContent = '自检失败 · ' + error.message
  document.body.dataset.result = 'fail'
})
