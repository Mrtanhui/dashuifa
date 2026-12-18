# 大水法重生

**[打开当前模型](docs/model.html)**　[通过版白模](docs/white-model.html)　[第 15 幅 50% 叠图](docs/compare/15-overlay.png)　[三幅并排比较](docs/compare/README.md)　[第 15 幅轮廓复核](docs/compare/15-edges.jpg)　[尺寸与误差](docs/dimensions.md)　[技术复核](docs/review-checks.md)

[Cloudflare Pages](https://dashuifa.pages.dev/) · [GitHub Pages](https://mrtanhui.github.io/dashuifa/) · [构图复审](docs/review-composition.md) · [四次细化与九图](docs/review-refinements.md) · [两轮调整](docs/composition-iterations.md) · [来源和许可](docs/sources_report.md)

取乾隆朝西洋楼铜版画第 15、14、16 幅为三个独立机位。可见外表面白模通过构图复审后，依次完成雕刻、石材、水景与其余构件。63 个关键点、253 个轮廓采样点及三档网页叠图可复核。项目展示复原假设，不可作为工程实测。

<img src="docs/qr.png" width="156" alt="Cloudflare Pages 入口">　<img src="docs/qr-github.png" width="156" alt="GitHub Pages 入口">

从左到右为 Cloudflare Pages、GitHub Pages。手机可在微信内长按识别。另见[微信试用步骤与反馈模板](docs/wechat-test.md)。

![大水法、远瀛观和观水法的模型、半透明叠图与原画](docs/screens/04-complete/index.jpg)

## 审阅构图

网页的复原版加入了中央石券与双塔的外观纹饰。第 15 幅可读到的框线、卷饰和重叠压边用于确定纹样所在区域，精确曲率、花瓣数量、浮雕厚度按 D 级处理，见[比例与依据](data/calibration/surface.yaml)。石纹、配色和水流均为 D 级推演复原。第 15 幅可点水滴开关检查喷泉。开启系统「减少动态效果」时水流定格，开启「只看 A/B」后回到无推演配色的结构图。静态对照图保留水流关闭状态，实际网页水景请见审阅截图。其余外表面包括狮首与七层水盘、鹿犬、远瀛观外檐和前庭、观水法石屏、门券与座台。

下载到本机后，直接在浏览器打开当前版本 `docs/model.html` 或审阅留档 `docs/white-model.html`，不需要安装或启动服务器。审阅用的移动模型、版画和渲染已内嵌。来源链接需要联网。离线单页的两态模型经 gzip 无损压缩，浏览器需要支持 DecompressionStream 才能在本地转动模型。在线版按需加载，首次进入只读取当前机位的大图。

1. 默认是机位 1，大水法正面。按“叠加 50%”或拖动“铜版画透明度”。先看双塔、中央券顶、两侧层树与池前缘。滑块 0% 显示模型，100% 显示版画。
2. 选择“现状残迹”检查留下的部分。切回“复原模型”后可拖动旋转、滚轮或双指缩放，点选体块查看来源。转动后操作透明度滑块会重新锁定原画机位。用放大审阅中的加减键能同步放大两层，并可拖动看局部。
3. 依次选择第 14 幅远瀛观、第 16 幅观水法，或用“全轴线”查看三者相对位置。允许 WebGL 2 时能实时转动，无法启动三维时仍可看固定机位对照并浏览构件目录。
4. “标定与尺度”可查 fSpy 机位、八点偏差和定尺条件。第 15 幅还可展开 40 处轮廓偏差，查看双塔、侧池、树干和步道。“只看 A/B”按网格形制筛选。某件实物外形可辨，厚度、间距或绝对比例仍可能取 D 级推演值。

也可以从 [第 15 幅](docs/model.html#15-50)、[第 14 幅](docs/model.html#14-50)、[第 16 幅](docs/model.html#16-50)直接进入 50% 叠图。文件地址末尾使用 `#15-ruins` 可查看同机位残迹。

## 交付物

| 项目 | 入口 |
| --- | --- |
| 移动模型 | [复原](data/models/mobile/restored.glb) · [残迹](data/models/mobile/ruins.glb) · 需支持 EXT_meshopt_compression |
| 高精度模型 | [复原 GLB](data/models/high/restored.glb) · [残迹 GLB](data/models/high/ruins.glb) · Blender 工程按文末说明本地生成 |
| 相机和现场比例 | [场景](data/scene.json) · [第 15 幅 fSpy](data/calibration/plate-15.fspy) · [第 14 幅](data/calibration/plate-14.fspy) · [第 16 幅](data/calibration/plate-16.fspy) · [读图点](data/calibration/picks.json) |
| 尺寸和复核 | [逐项 CSV](data/calibration/dimensions.csv) · [体块参数](data/calibration/massing.yaml) · [照片读数](data/calibration/photo-references.json) · [投影误差](data/calibration/registration.json) · [结果和文件摘要](data/calibration/validation.json) |
| 资料 | [可商用 B 级图录](docs/gallery.html) · [51 条资料](docs/sources_report.md) · [来源 JSONL](data/sources.jsonl) · [25 组构件卡](docs/coverage.md) · [冲突台账](data/conflicts.md) |
| 项目 | [方法与范围](docs/methodology.md) · [计划](docs/plan.md) · [进展](docs/progress.md) · [待定项](docs/open_questions.md) · [选型](docs/stack.md) |

24 组卡片生成网格，卷尾兽暂缓。形制等级与尺寸等级分开。观水法中央屏心采用公开实物读数。大水法和远瀛观缺可靠的现场建筑边长，使用 OpenStreetMap 景点间距经示意图转接，米制换算属 D 级。三幅利用 fSpy 官方求解器校准投影。复原状态保留画中比例，残迹状态参考现状照片。两态的差异包含绘画、遮挡和复位误差。铜管暂按每塔 44 个实心标记，88 根异说和分圈假设在网页可查。

## 在本机复现

下列命令在 `dashuifa/` 根目录执行，不会上传或部署。当前机器已具备所需依赖和获准的本地原图。

```sh
python3 scripts/run.py --browser
```

重建会从读数生成标尺与 fSpy 工程，重新计算 YAML 卡片的 model、尺寸及相关引用，读取卡片建模，覆盖派生的工程、模型、六帧渲染、对照图、网页和报告。修改读图点或比例时先改 [标定输入](data/calibration/)，保留原始证据与异议。日志在 `.build/blender-*.log`，成功后可直接打开离线页。静态站在 `web/dist/`，仅将该目录作为本地预览根目录。

```sh
# 复用上次通过检查的工程和渲染，检查输入摘要并重新完成投影、页面和报告
python3 scripts/run.py --check --browser

# 在本地浏览静态站，按 Ctrl+C 停止
python3 -m http.server 4173 --bind 127.0.0.1 --directory web/dist
```

在浏览器访问 `http://127.0.0.1:4173/`。省略 `--browser` 会跳过交互回归，合成图像仍使用断网 Chromium。复用模式在建模输入改变时会要求执行完整重建，避免用旧渲染配新参数。

### 同一 Wi-Fi 预览

预览主机运行 `node scripts/lan-preview.mjs`，手机连接同一个可信局域网。服务只读取 `web/dist` 的发布清单，终端会显示访问地址。可在命令后依次指定本机私有 IPv4 和端口。同一网络的其他设备也可以打开此静态页面，用完按 Ctrl+C 停止。启用设备隔离的访客网络可能无法互访。

线上二维码已存为 [Cloudflare](docs/qr.png) 与 [GitHub](docs/qr-github.png)。如要在新网络生成本机专用二维码，运行以下命令。输入上面服务打印的网址，包含协议与端口。脚本通过解码检查实际链接，局域网二维码仅存本地。

```sh
npm install --prefix .tools/deploy --ignore-scripts --no-audit --no-fund qrcode@1.5.4 jsqr@1.4.0 pngjs@7
read -r LAN_URL
node scripts/qr.cjs "$LAN_URL"
node web/qr-sheet.mjs
```

### 复核构图

完成下方 Python 与网页依赖安装后，运行 `.venv/bin/python3 scripts/review_composition.py 04-complete` 可直接从仓库中的网格、屏心尺寸和截图独立复核。复核已封存的白模时将参数换成 `white`。脚本会更新相应版本的 independent.json。若已完成本地建模，还可用 `node web/composition.mjs 04-complete` 刷新逐点投影明细。照片取点和几何拟合使用相同图源，结果限于图像构图。

运行 `python3 scripts/review_refinements.py` 可核对四批上线存档与全部 36 张细化截图的摘要，并重新生成细化报告。直接访问已部署页面的触屏复测使用 `node web/remote-mobile.mjs cf webkit` 或 `node web/remote-mobile.mjs gh chromium`，需先有同一版本的本地构建与测试记录。

## 在其他环境准备依赖

已验证 macOS、Python 3.12、Node 24 和 npm 11、Ruby、Git、[Blender 4.5 LTS](https://download.blender.org/release/Blender4.5/)。需要可用的中文字体。Blender 后台运行仍需可用图形服务。可用 `BLENDER_BIN` 指定程序，用 `DASHUIFA_PYTHON` 指定计算用解释器，用 `FSPY_SOURCE` 指定 fSpy 源码绝对路径。首次准备可能需要联网。

```sh
python3.12 -m venv .venv
.venv/bin/python3 -m pip install -r scripts/model/requirements.txt
(cd web && npm ci --ignore-scripts --legacy-peer-deps --no-audit --no-fund && npx playwright install chromium)
git clone https://github.com/stuffmatic/fSpy.git .tools/fSpy
git -C .tools/fSpy checkout --detach 702189ec5acbbd2c8ba492db0e52ecb5fc908f5c
```

如需复核 WebKit，在根目录执行以下命令。指定目录就绪后，`--browser` 会自动多测一次。测试拦截全部 HTTP(S) 请求，核查本地文件能否独立显示。Playwright 的桌面和触屏视口不代替真机验收。

```sh
(cd web && PLAYWRIGHT_BROWSERS_PATH="$PWD/../.tools/pw-webkit" ./node_modules/.bin/playwright install webkit)
```

原件目录 `data/raw/` 默认不提交。缺少原件时先按[采集说明](scraper/README.md)核对，再执行 `.venv/bin/python3 scraper/archive.py`，仅恢复逐项授权的清单，需 curl 和 macOS sips。若许可、修订号或摘要变化，须重新查证。没有原始文件也能直接阅读已生成的离线模型和审阅白模。

### 独立复核

```sh
.venv/bin/python3 scripts/check_research.py
.venv/bin/python3 -m unittest discover -s scraper
(cd web && node check-gallery.mjs)
python3 scripts/phase0.py --browser
python3 scripts/test_run.py -v
```

资料检查核对文件 SHA-256、感知哈希、许可、异版及每十条报告。阶段 0 测试方块只在 `web/probe/` 与 `.build/` 的测试路径中运行。它不会替换正式网页。技术仓库核查另见[快照](docs/github.json)、[仓库列表](scripts/repositories.txt)和[快照脚本](scripts/github_snapshot.py)。

## 来源、致谢与联系

感谢清宫铜版画与历史照片的收藏和数字化机构、Wikimedia Commons 贡献者、圆明园遗址公园与相关研究者。网页采用三张已核准的公有领域版画、项目生成的几何和渲染图。研究用原图、当代照片不随网页分发。地图数据来自 [© OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，ODbL 1.0。Chumwa 绘制的[平面示意图](https://commons.wikimedia.org/wiki/File:Gartenplan_der_Xiyang_Lou.png)按 CC BY-SA 2.5 登记，仅用于研究取点。各文件适用的版本与署名见[资料报告](docs/sources_report.md)。感谢 fSpy、Blender、three.js、meshoptimizer、Vite、TypeScript 和 Playwright 社区。

维护与勘误请访问 [Mrtanhui/dashuifa](https://github.com/Mrtanhui/dashuifa)。公开版采集器使用 `Dashuifa-Rebirth/1.0 (+https://github.com/Mrtanhui/dashuifa)`。运行者可用 `DASHUIFA_CONTACT_EMAIL` 补充获准公开的联系邮箱。

## 文件分发

对外只提供经检查的代码、证据目录、对应许可允许的衍生图与导出模型。原始资料不整包分发。每个源文件的获取地址、原始文件名、许可和校验值见 [资料目录](data/sources.jsonl) 与 [授权清单](scraper/approved.json)。仅取 `usable_in_product=true` 且具有明确再使用条件的指定版本，按目录中的 `local_path` 放回。遇到站点禁止访问时停止。不得用其他版本覆盖后绕过哈希校验。

单个超过 50 MB 的文件、Blender 工程、备份和中间缓存均不入库。按上文准备依赖和已许可原件后运行 `python3 scripts/run.py --browser` 即可再生成 `data/models/high/{restored,ruins}.blend`，两份工程包含机位和完整网格。线上预览只加载移动级模型。
