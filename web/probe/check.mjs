import assert from 'node:assert/strict'
import { readFile, mkdir } from 'node:fs/promises'
import { resolve, sep, extname } from 'node:path'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

const dist = resolve('../.build/probe-dist')
const bytes = await readFile(resolve(dist, '__probe__/probe.glb'))
const data = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length), '')
const meshes = []
data.scene.traverse(obj => { if (obj.isMesh) meshes.push(obj) })
assert.equal(meshes.length, 1)
const cube = meshes[0]
assert.equal(cube.name, 'TEST_ONLY')
assert.equal(cube.userData.evidence_id, '__probe__')
assert.equal(cube.userData.evidence_level, 'D')
assert.equal(cube.userData.test_only, true)
assert.equal(cube.geometry.index.count, 36)
console.log('three.js GLTFLoader OK · 1 test mesh · 12 triangles · extras preserved')

if (process.argv.includes('--browser')) {
  const { chromium } = await import('playwright')
  const browser = await chromium.launch({args:['--enable-unsafe-swiftshader']})
  const mime = {'.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.glb':'model/gltf-binary'}
  try {
    await mkdir('../.build', {recursive:true})
    for (const [width, height] of [[1280,800],[390,844]]) {
      const page = await browser.newPage({viewport:{width,height}})
      const errors = []
      page.on('pageerror', error => errors.push(String(error)))
      await page.route('**/*', async route => {
        // All resources come from the local build. No server, no remote requests.
        const u = new URL(route.request().url())
        const file = resolve(dist, '.' + (u.pathname === '/' ? '/index.html' : u.pathname))
        if (u.origin !== 'https://probe.invalid' || !file.startsWith(dist + sep) || !mime[extname(file)]) {
          errors.push('Unexpected resource ' + u.href)
          return route.abort()
        }
        await route.fulfill({path:file,contentType:mime[extname(file)]})
      })
      await page.goto('https://probe.invalid/')
      await page.locator('body[data-result]').waitFor({timeout:15000})
      await page.screenshot({path:'../.build/probe-' + width + '.png',fullPage:true})
      assert.deepEqual(errors, [])
      assert.equal(await page.locator('body').getAttribute('data-result'), 'pass', await page.locator('#status').innerText())
      assert.equal(await page.locator('#key').innerText(), '__probe__')
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true)
      console.log('Chromium',browser.version(),width + 'x' + height,'WebGL and layout OK')
      await page.close()
    }
  } finally {
    await browser.close()
  }
}
