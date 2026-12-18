# 技术选型与商用边界

## 阶段 3 本地建模与审阅

- [fSpy 1.1.0-beta.3](https://github.com/stuffmatic/fSpy/tree/702189ec5acbbd2c8ba492db0e52ecb5fc908f5c)用于开发期相机求解。本地检出固定提交，启动前检查工作树中的求解器源码与提交一致。[调用脚本](../scripts/model/fspy.cjs)直接使用官方 Solver.solve1VP，输出项目、相机与重算试验。源码标明 GPL 第 3 版或更新版本。没有将该程序、其代码或 GUI 打入静态站。分发开发工具时需单独复核许可。
- Blender 4.5.18 LTS 的 bpy 后台生成两态模型，Cycles 以每像素最多 40 次采样渲染六帧。高精度指较密的曲线分段，史料依据与移动版相同。Python 3.12 的计算依赖另见[固定版本](../scripts/model/requirements.txt)。
- 移动模型采用 [meshoptimizer 0.22.0](https://github.com/zeux/meshoptimizer/tree/v0.22)（MIT）对顶点及索引缓冲进行无损压缩，网页由 three.js 附带的 MeshoptDecoder 解码。静态站和离线版保留 three.js、Meshoptimizer 许可文本。白模不使用纹理贴图。三张铜版画与自制同视角渲染图使用 WebP。
- [Khronos glTF-Validator](https://github.com/KhronosGroup/glTF-Validator) 2.0.0-dev.3.10 仅用于本地检查，npm 包标注 Apache-2.0。移动版的 Meshopt 缓冲另作解码复检。Playwright 在 Chromium 和 WebKit 上验证本地审阅页，测试工具与浏览器均不随网页分发。
- 只将核准的三张公有领域图版、项目生成的渲染图和两份移动模型打入网页。地图以读数和来源标注出现，研究图、当代照片及扫描书页没有随网页分发。[浏览器和模型检查](review-checks.md)记录实际预算与未验范围。

## 阶段 0 历史选型记录

核查日为 2026-12-18。优先打通自建几何、证据属性、浏览器点选之间的数据传递。**采用 Python + Blender/bpy → GLB → TypeScript + Vite + three.js**。暂不引入第二个渲染框架、生成式几何或现场重建。采集与发布组件仅作后续选型。本轮没有把任何第三方历史素材放入构建。

## 阶段 0 实测环境

| 环节 | 本机版本及验证 | 决定 |
| --- | --- | --- |
| 编排 | macOS 26.4.1 / Apple Silicon。系统 Python 3.9.6 可跑本轮标准库脚本，另有 Python 3.12.16 | 采集阶段用独立的 3.12 环境，避免给系统 Python 加依赖 |
| 建模 | [Blender 4.5.18 LTS](https://download.blender.org/release/Blender4.5/) 构建 4b433dc91dcc，内嵌 Python 3.11.15。命令行后台导出成功 | 只安装于本机项目的 `.tools/Blender.app`。由 Blender 执行 bpy，无需额外安装 bpy |
| 构建 | Node v24.19.0、npm 11.17.0、Vite 8.1.0、TypeScript 6.0.3。满足 [Vite 的 Node 要求](https://vite.dev/guide/)，严格类型检查和构建通过 | [锁文件](../web/package-lock.json) 固定实际版本 |
| 读取 | three.js 与类型包 0.180.0。GLTFLoader 读回 1 个测试网格、12 个三角形、两个证据属性及测试标志 | Blender 的对象属性位于 glTF **节点**的 extras。在加载端读 Object3D.userData。正式模型含多材质时需向上查找所属构件 |
| 显示 | Playwright 1.61.1，Chromium 149.0.7827.55。1280 × 800 及 390 × 844 两个视口均完成 WebGL 绘制和字段回读 | 无头浏览器只验证功能，安卓微信帧率、弱网和 iOS Safari 实机留到阶段 4 |

安装包经 [Blender 官方镜像清单](https://projects.blender.org/infrastructure/mirror/wiki) 中的镜像续传，比对 [官网 SHA-256](https://download.blender.org/release/Blender4.5/blender-4.5.18.sha256) 并通过 macOS 代码签名校验。arm64 镜像摘要为 `b3d17097e7ae8550183897d4a7455cabb96cfb4dfe9c377d7a9085d23c6cf507`。未更改系统应用目录。

## GitHub 候选逐项核查

[可复查快照](github.json) 保留仓库、星数、采样时间、默认分支、归档状态、GitHub 的 SPDX 判定、完整提交 SHA 和永久链接。数据来自 [仓库 API](https://docs.github.com/en/rest/repos/repos#get-a-repository) 与 [提交 API](https://docs.github.com/en/rest/commits/commits#list-commits)。下表时间为**默认分支头提交的 committer 时间，UTC**，按秒保存在 JSON，表中显示到分钟。不以 push 时间替代。星数用于定位快照，不作为证据等级。

维护判断仅作筛选。距核查日 ≤90 天为“近期”，91–365 天为“较少”，超过一年为“久未更新”。官方已归档优先标注。一次提交也可能仅修改文档，不能由此承诺维护期限。许可列的“可”均以遵守对应条款为前提。MIT、BSD 保留许可和版权声明，Apache-2.0 另核 NOTICE 与修改标记。依赖、权重、输入与展示素材需各自核权。GitHub 无法识别的许可证，单独列出官方依据。

### 运行环境与浏览器

| 仓库 | Stars | 最近提交 UTC | 维护信号 | 许可与商用 | 适配判断 |
| --- | ---: | --- | --- | --- | --- |
| [python/cpython](https://github.com/python/cpython) | 76,825 | [2026-12-18 08:44](https://github.com/python/cpython/commit/49b480d995f261aeed6398f5ff39a114b2bbf148) | 近期 | [PSF 等](https://github.com/python/cpython/blob/main/LICENSE) · 可 | 编排与采集，解释器不随站点分发 |
| [nodejs/node](https://github.com/nodejs/node) | 122,580 | [2026-12-18 08:50](https://github.com/nodejs/node/commit/fae5170e23a8fdf9b9aea98fb002dc06cd1fe7be) | 近期 | [MIT 等](https://github.com/nodejs/node/blob/main/LICENSE) · 可 | 构建与离线回读，内含依赖有各自许可 |
| [vitejs/vite](https://github.com/vitejs/vite) | 84,539 | [2026-12-18 03:34](https://github.com/vitejs/vite/commit/e89f649086e1fe3b5a8fa73185bffafdae01ed41) | 近期 | MIT · 可 | 采用，输出静态文件 |
| [microsoft/TypeScript](https://github.com/microsoft/TypeScript) | 112,082 | [2026-12-17 21:47](https://github.com/microsoft/TypeScript/commit/936387e23bdb49cda89ab1bd81b8e04b2a7eb077) | 近期 | Apache-2.0 · 可 | 采用，检查构件字段类型 |
| [mrdoob/three.js](https://github.com/mrdoob/three.js) | 121,559 | [2026-12-18 06:51](https://github.com/mrdoob/three.js/commit/c559d7737eb25b461ecce172b666dce506cbf04c) | 近期 | MIT · 可 | 采用，直接加载场景和射线点选 |
| [react/react](https://github.com/react/react) | 251,497 | [2026-12-16 23:17](https://github.com/react/react/commit/e1dc39a000fdca480a56ed38ea9fbb25c1729037) | 近期 | MIT · 可 | 备选。原 facebook/react 已重定向，单场景暂不需要 |
| [pmndrs/react-three-fiber](https://github.com/pmndrs/react-three-fiber) | 34,486 | [2026-12-03 18:38](https://github.com/pmndrs/react-three-fiber/commit/d23a8b4b6415ba8df3516a37d379c076c5343e28) | 近期 | MIT · 可 | 备选，若引入 React 再评估 |
| [pmndrs/drei](https://github.com/pmndrs/drei) | 10,294 | [2026-12-03 17:50](https://github.com/pmndrs/drei/commit/cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823) | 近期 | MIT · 可 | 备选，依赖 React Three Fiber |
| [KhronosGroup/glTF](https://github.com/KhronosGroup/glTF) | 7,928 | [2026-12-08 17:42](https://github.com/KhronosGroup/glTF/commit/5fee79829eb718a9a62c5913de82ef0b02f81f05) | 近期 | [分文件许可](https://github.com/KhronosGroup/glTF/blob/main/LICENSE.adoc) | 可实现 GLB 格式。工具 Apache-2.0，规范源文档等另计，不复制规范或示例资产 |
| [zeux/meshoptimizer](https://github.com/zeux/meshoptimizer) | 9,546 | [2026-12-13 06:55](https://github.com/zeux/meshoptimizer/commit/67a14bf4845963b35b67f857234ab3baf62260d9) | 近期 | MIT · 可 | 移动版优先试 Meshopt。压缩前后逐一比对节点和属性 |
| [google/draco](https://github.com/google/draco) | 7,590 | [2026-11-16 19:45](https://github.com/google/draco/commit/d6c1acf366a9c8745e6f1e96d94c2ddcad279e21) | 近期 | Apache-2.0 · 可 | 备选，Blender 检出库。需实测解码开销 |
| [microsoft/playwright](https://github.com/microsoft/playwright) | 102,810 | [2026-12-18 05:46](https://github.com/microsoft/playwright/commit/41a99d723a042d28b14f413bf5c13fea2d487f71) | 近期 | Apache-2.0 · 可 | 采用，离线浏览器自检。浏览器独立安装和授权 |
| [lincolnloop/python-qrcode](https://github.com/lincolnloop/python-qrcode) | 4,968 | [2026-12-18 04:58](https://github.com/lincolnloop/python-qrcode/commit/46f4fb7e8330e6005d53439a02a0e8cb3112df18) | 近期 | [BSD-3-Clause](https://github.com/lincolnloop/python-qrcode/blob/main/pyproject.toml) · 可 | 阶段 6 在本地编码经批准的真实短链 |

### 建模、单体生成与现场重建

| 仓库 | Stars | 最近提交 UTC | 维护信号 | 许可与商用 | 适配判断 |
| --- | ---: | --- | --- | --- | --- |
| [blender/blender](https://github.com/blender/blender) | 23,916 | [2026-12-18 08:30](https://github.com/blender/blender/commit/92e9478d66c06c60c38a9e87e0c370ab02311565) | 近期 | [GPL](https://www.blender.org/about/license/) · 可 | 采用 GitHub 镜像核查活跃度，发行包来自 Blender 官方 |
| [Tencent-Hunyuan/Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) | 15,941 | [2025-10-28 09:58](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/commit/f8db63096c8282cb27354314d896feba5ba6ff8a) | 久未更新 | [社区许可](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE) · 受限 | 排除。地域限制覆盖输出展示 |
| [microsoft/TRELLIS](https://github.com/microsoft/TRELLIS) | 14,605 | [2026-10-27 05:00](https://github.com/microsoft/TRELLIS/commit/193e0502b5cb3eb5997ec457d5340e95d09b158e) | 近期 | MIT 主体 · 默认组合受限 | 排除默认安装，渲染依赖有非商用限制 |
| [JeffreyXiang/diffoctreerast](https://github.com/JeffreyXiang/diffoctreerast) | 66 | [2024-12-05 05:30](https://github.com/JeffreyXiang/diffoctreerast/commit/b09c20b84ec3aace4729e6e18a613112320eca3a) | 久未更新 | [研究许可](https://github.com/JeffreyXiang/diffoctreerast/blob/master/LICENSE) · 商用需另授权 | 排除。TRELLIS 安装路径涉及此组件 |
| [colmap/colmap](https://github.com/colmap/colmap) | 13,475 | [2026-12-17 19:46](https://github.com/colmap/colmap/commit/34d6460a8b889aac918bb67379bcec148da51c88) | 近期 | [BSD-3-Clause](https://github.com/colmap/colmap#license) · 可 | 有授权自摄序列再试，另审所选构建的第三方库 |
| [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) | 24,743 | [2024-10-30 12:39](https://github.com/graphdeco-inria/gaussian-splatting/commit/54c035f7834b564019656c3e3fcc3646292f727d) | 久未更新 | [研究许可](https://github.com/graphdeco-inria/gaussian-splatting/blob/main/LICENSE.md) · 商用需另授权 | 排除原版商业集成 |
| [nerfstudio-project/nerfstudio](https://github.com/nerfstudio-project/nerfstudio) | 12,366 | [2025-07-29 02:28](https://github.com/nerfstudio-project/nerfstudio/commit/50e0e3c70c775e89333256213363badbf074f29d) | 久未更新 | Apache-2.0 · 可 | 可选 Splatfacto，主仓久未更新，验证兼容性后再用 |
| [nerfstudio-project/gsplat](https://github.com/nerfstudio-project/gsplat) | 6,090 | [2026-09-19 07:14](https://github.com/nerfstudio-project/gsplat/commit/512d366b67073d77ca099ede742683c165dfc23b) | 近期 | Apache-2.0 · 可 | Splatfacto 的候选底层。需另备 CUDA，当前未试跑 |

### 采集与文本处理

| 仓库 | Stars | 最近提交 UTC | 维护信号 | 许可与商用 | 适配判断 |
| --- | ---: | --- | --- | --- | --- |
| [encode/httpx](https://github.com/encode/httpx) | 16,037 | [2026-11-26 15:49](https://github.com/encode/httpx/commit/e347fb5e93b91f7cf63a575f595f33db8d90fe20) | 近期 | BSD-3-Clause · 可 | 优先同步请求与共享限速器，减少并发误用 |
| [psf/requests](https://github.com/psf/requests) | 54,877 | [2026-12-03 22:56](https://github.com/psf/requests/commit/76dfda3dbbe33933fa68700320ad889a3b97aa6a) | 近期 | Apache-2.0 · 可 | 备选，保持单一请求层 |
| [microsoft/playwright-python](https://github.com/microsoft/playwright-python) | 15,185 | [2026-12-17 23:10](https://github.com/microsoft/playwright-python/commit/5c918c04b8ddef247f33442850200c1fc545401e) | 近期 | Apache-2.0 · 可 | 仅为必须执行 JS 的可访问页面预留，控制每站子请求 |
| [adbar/trafilatura](https://github.com/adbar/trafilatura) | 7,350 | [2026-12-15 17:49](https://github.com/adbar/trafilatura/commit/a127766501e450eafaccfffdd8561ba577428d0c) | 近期 | Apache-2.0 · 可 | 按本次核实版本抽取正文，旧版另查授权，仅保存自写摘要 |
| [jjjake/internetarchive](https://github.com/jjjake/internetarchive) | 1,941 | [2026-12-03 18:05](https://github.com/jjjake/internetarchive/commit/df3c856136b04d5e3bbe40db6de3b9f5d01b5f15) | 近期 | AGPL-3.0 · 有条件可商用 | 暂不嵌入。首选公开元数据 API，避免分发或修改联网服务涉及的源码义务 |

### 四个方向的补充检索

| 仓库 | Stars | 最近提交 UTC | 维护信号 | 许可与商用 | 适配判断 |
| --- | ---: | --- | --- | --- | --- |
| [Chartreuse310/chbim-prototype](https://github.com/Chartreuse310/chbim-prototype) | 1 | [2026-09-23 13:57](https://github.com/Chartreuse310/chbim-prototype/commit/767d3166b3b0e54c7a6c2bc2012a42b48f3a33f8) | 已归档 | MIT 代码 · [文档另限](https://github.com/Chartreuse310/chbim-prototype/blob/main/LICENSE-docs.md) | 古建参数化复原。只参考构件数据驱动几何，木构比例不用于大水法 |
| [ranjian0/building_tools](https://github.com/ranjian0/building_tools) | 1,560 | [2025-05-16 12:43](https://github.com/ranjian0/building_tools/commit/0216534645b15b3f8aac0bd1d7e6674e2972b9b3) | 久未更新 | MIT · 可 | 程序化建筑。参考分层生成思路，不依赖旧版 Blender 插件 |
| [Smithsonian/dpo-voyager](https://github.com/Smithsonian/dpo-voyager) | 211 | [2026-12-01 12:50](https://github.com/Smithsonian/dpo-voyager/commit/875c886be64429101da48fa5842ae1b66c3df717) | 近期 | Apache-2.0 · 可 | three.js 文物展示。参考标注和导览，馆藏与第三方资产另核 |
| [Wan-Video/Wan2.1](https://github.com/Wan-Video/Wan2.1) | 17,735 | [2026-03-05 09:38](https://github.com/Wan-Video/Wan2.1/commit/9737cba9c1c3c4d04b33fcad41c111989865d315) | 较少 | Apache-2.0 · 可 | 首尾帧视频。FLF2V 作为离线备选，不纳入本机必经流程 |

## 会改变方案的许可和实现细节

- **几何与权利分开管理。** [Blender 许可说明](https://www.blender.org/about/license/)区分源代码、二进制和创作输出。自研核心默认 GPL-2.0-or-later，整体二进制按 GPL-3.0-or-later。分发调用 bpy 的脚本时需用兼容许可，测试脚本已标 GPL-3.0-or-later。自行创作的模型和渲染可用于商业项目，导入的每份素材仍须逐件核权。
- **生成式单体默认关闭。** [Hunyuan3D-2 条款](https://github.com/Tencent-Hunyuan/Hunyuan3D-2/blob/main/LICENSE) §1、§4、§5 的允许地域排除欧盟、英国和韩国，限制涵盖输出的展示和分发，且有规模门槛。不采用该版本生成全球公开站的素材。[TRELLIS 的模型与主要代码](https://github.com/microsoft/TRELLIS#installation)及 [image-large 权重](https://huggingface.co/microsoft/TRELLIS-image-large)标 MIT，但默认安装包含受限的 diffoctreerast。仅在替换、完成全依赖复核且算力可用后再考虑，产物一律 D 级。
- **现场采集必须能说明权利和测量依据。** [Graphdeco 原实现](https://github.com/graphdeco-inria/gaussian-splatting/blob/main/LICENSE.md)仅限非商业研究评估，商业用途须另获授权。备选 [Splatfacto](https://docs.nerf.studio/nerfology/methods/splat.html) 与 [gsplat](https://github.com/nerfstudio-project/gsplat/blob/v1.4.0/LICENSE) 仍要按实际版本核查依赖。即便拍摄获准，拟合表面也不能自动列为 A 级。
- **压缩延后选择。** [GLTFLoader](https://threejs.org/docs/pages/GLTFLoader.html) 有 Meshopt 和 Draco 解码接口。先以未压缩文件对照，后续在同一手机比较首屏字节、解码耗时、峰值内存、帧率及证据 ID 完整性。测试方块不能用于预测真实场景性能。
- **额外四类项目只参考方法。** [CHBIM](https://github.com/Chartreuse310/chbim-prototype) 的文档和编码体系另有权利声明。[Building Tools](https://github.com/ranjian0/building_tools/blob/master/LICENSE) 不提供本遗址尺寸依据。[Voyager 依赖](https://github.com/Smithsonian/dpo-voyager/blob/master/package.json)可核三维查看器技术路线。[Wan2.1 的入口](https://github.com/Wan-Video/Wan2.1/blob/main/generate.py)与 [FLF2V-14B-720P 权重](https://huggingface.co/Wan-AI/Wan2.1-FLF2V-14B-720P)支持首尾帧路径，代码与该权重标 Apache-2.0。未下载权重或实测显存。

## 托管服务与非仓库候选

这组对象以供应商的服务条款、接口和费用为准，Stars 与公开仓库提交时间不适用。均未调用付费 API、上传素材或开通资源。

| 方案 | 已核对的适用条件 | 本项目决定 |
| --- | --- | --- |
| 可灵直连 | [快手公告](https://ir.kuaishou.com/zh-hans/news-releases/news-release-details/quanqiushougedayitongduomotaishipinmoxingkelingo1fabu/)确认 O1 有首尾帧能力。直连文档受访问限制，无法独立核实具体接口及商用条款 | 保留链接，直连暂不选用 |
| Vidu | [Q2 首尾帧接口](https://platform.vidu.com/docs/api-reference/video-models/vidu-q2/start-end-to-video)按顺序传两帧。[使用条款](https://platform.vidu.com/docs/terms-and-policies/terms-of-use)需核输入授权、输出审核与集成范围 | 优先评估的托管适配器，须明确商用范围、费用及传帧授权 |
| Runway | [输入文档](https://docs.dev.runwayml.com/assets/inputs/)列出 Kling 3.0 部分型号接受两帧，[接口](https://docs.dev.runwayml.com/api-details/versions/2024-11-06/)可指定 first 和 last。[商用说明](https://dev.runwayml.com/learn/commercial-use)受服务条款和输入权利约束 | 备选渠道。按具体模型核实，不能推广到全系列 |
| Cloudflare Pages | [单资源上限 25 MiB](https://developers.cloudflare.com/pages/platform/limits/)，[套餐](https://www.cloudflare.com/plans/)及机构协议需匹配流量和商用场景 | 首选评估静态演示。超限的高模与视频分离存储，发布前实测目标网络 |
| Vercel | [服务条款 §4](https://vercel.com/legal/terms)规定 Hobby 仅个人或非商业使用 | 商业交付排除 Hobby，另核可商用套餐和预算 |
| 国内 OSS + CDN | [阿里云静态网站](https://help.aliyun.com/zh/oss/user-guide/static-website-hosting/)使用自定义域名，[内地 Bucket 域名需备案](https://help.aliyun.com/zh/oos/use-cases/run-oos-to-quickly-deploy-a-static-website-to-oss)，[CDN 和 OSS 分开计费](https://help.aliyun.com/zh/cdn/product-overview/billing-of-oss-content-acceleration) | 有合适域名、备案与预算时评估国内分发 |

没有已批视频服务时用本地实时 3D 录屏。发布前重新核对锁定版本、第三方通知、资产清单和签约主体。技术选型结论不授予素材或供应商的使用权。
