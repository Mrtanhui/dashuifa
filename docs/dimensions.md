# 构件尺寸与误差登记

[白模审阅](white-model.html) · [标定方法](methodology.md) · [可筛选 CSV](../data/calibration/dimensions.csv) · [原始读数](../data/calibration/massing.yaml) · [冲突处理](../data/conflicts.md)

本版用 24 组构件卡、71 个控制框共 213 个宽高深参数。A 实物读数 3 个，B 级图像推导 139 个，D 级推演复原 71 个。另列 19 个现状照片比例换算量，及铜管内圈高度和四个半径。形制、构件数量和尺寸分别判级。

**读法**　各项依次列出等级、建模取值和括号中的试算范围，单位为米。小数位保留计算结果，不代表实测精度。B 是可读的图像关系，第 15、14 幅另经 D 级比例转接。A 也有取边误差。范围是情景试算，真实偏差可能超出。

控制框表示零件的设计范围或读图参考。镜像组以一侧为例，个别合宽另注。左右间距、多件合并后的实际外包、退进和简化轮廓不等于单个控制框。[逐网格坐标范围](../data/calibration/mesh-bounds.json)单列 Blender 世界坐标的最小和最大值，仅供工程核对。

## 直接标尺与位置

| 量 | 采用值 | 原文末位半格 | 工作范围 | 依据 |
| --- | ---: | ---: | ---: | --- |
| 观水法中央屏心宽 | 1.14 | ±0.005 | 1.09–1.19 | [src_0043](https://qhfz.edu.cn/info/1090/20647.htm)，[src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 核宽高比 |
| 观水法中央屏心高 | 2.20 | ±0.05 | 2.10–2.30 | [src_0043](https://qhfz.edu.cn/info/1090/20647.htm)，[src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 核宽高比 |
| 观水法中央屏心深 | 0.63 | ±0.005 | 0.57–0.69 | [src_0043](https://qhfz.edu.cn/info/1090/20647.htm)，[src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 核宽高比 |
| 远瀛观至大水法景点间距 | 30.41 | 坐标 ±0.000005° | 19.01–41.81 | [src_0047](https://mapcarta.com/zh/N269720154)，仅作位置参照 |
| 大水法至观水法景点间距 | 31.28 | 坐标 ±0.000005° | 19.88–42.68 | [src_0047](https://mapcarta.com/zh/N269720154)，仅作位置参照 |
| 远瀛观至观水法景点间距 | 61.66 | 坐标 ±0.000005° | 50.26–73.06 | [src_0047](https://mapcarta.com/zh/N269720154)，仅作位置参照 |

## 画幅标尺

| 幅 | 取点对象 | 两端横坐标 · px | 换算长度 | 情景范围 | 等级与来源 |
| --- | --- | ---: | ---: | ---: | --- |
| 15 | 双塔轴线在池面上的间距 | 294、2061 | 41.613 | 31.93–67.97 | D · [src_0047](https://mapcarta.com/zh/N269720154)、[src_0048](https://commons.wikimedia.org/wiki/File:Gartenplan_der_Xiyang_Lou.png) |
| 14 | 庭院两侧外墙转角的横距 | 125、2226 | 39.608 | 30.33–64.81 | D · [src_0047](https://mapcarta.com/zh/N269720154)、[src_0048](https://commons.wikimedia.org/wiki/File:Gartenplan_der_Xiyang_Lou.png) |
| 16 | 屏心中央石件外宽 | 1110、1214 | 1.140 | 1.09–1.19 | A · [src_0043](https://qhfz.edu.cn/info/1090/20647.htm) |

### 从交付网格回读标尺

把每个 GLB 的重合顶点合并后，分别量取中央屏心和复原状态的两组轴线。高精度与移动版读数一致。这里显示五位小数用于复算，尺度的不确定性见上表的试算范围。

| 对应位置 | fSpy 参照 / 米 | GLB 回读 / 米 | 差值 / 米 |
| --- | ---: | ---: | ---: |
| 双塔中心距 | 41.61260 | 41.59228 | -0.02032 |
| 两侧院墙中心距 | 39.60755 | 39.57035 | -0.03720 |
| 中央屏心外宽 | 1.14000 | 1.14000 | +0.00000 |

第 15 幅以左塔投影反求中心后镜像，轻微偏轴的镜头使投影左右不完全对称。第 14 幅定尺端点取 125、2226 px，墙体控制线向内各收 1 px，墙顶还存在外挑。两处建模差值均小于 0.1%，远小于定尺本身的不确定性。第 16 幅两种状态、两种精度的中央石件均回读为 1.14 × 2.20 × 0.63 米。

### 未用于定尺的交叉检查

- [src_0049](https://www.dpm.org.cn/Uploads/File/pdf/2d/f5/a4/2df5a4d604e7ed2a46d6f4a610634675.pdf#page=1) 地样上图的外沿约 359 × 276 px，单端试取 ±3 px。以 [src_0044](https://www.mhymy.com/xgjy/3705.html) 所载内宽、侧廊宽、侧廊深分别换算，主殿外宽对应约 27.9、27.6、26.3 米。三种读法无法确认室内净边和柱心边一致，未用于锁定外宽。只取进深面宽比 0.769 推演背墙。
- [src_0020](https://zyk.bjhd.gov.cn/jbdt/auto4569_51864/201810/t20181002_3118710_hd.shtml) 报告的 1,465 平方米为工程范围。[src_0046](https://www.sohu.com/a/142561597_199807) 的考古清理范围也不等同于台基建筑面积。二者均不参与米制换算。
- [src_0011](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_202510.jpg) 定位误差字段约 21.77 米，大于可用的近距离约束。采用照片的可见形制，未由拍摄点推算石券高度。
- [src_0050](https://www.tup.tsinghua.edu.cn/upload/books/yz/061622-01.pdf#page=7) 的总图和 [src_0048](https://commons.wikimedia.org/wiki/File:Gartenplan_der_Xiyang_Lou.png) 可互核轴线顺序，示意图自带图尺把两端间隔算成约 95.0 米。因此对第 15、14 幅另保留大尺幅情景。

## 第 15 幅 · 大水法

图像来源 [src_0001](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_dashuifa.jpg)。米制比例由地图位置和示意图转接，属 D 级推演复原。

| 构件与控制框 | 宽 · 米 | 高 · 米 | 深 · 米 |
| --- | --- | --- | --- |
| [大水法中央残券](../data/evidence/dashuifa_arch.yaml) · 券框 | B 6.29（4.32–11.67） | B 10.65（7.50–19.26） | D 1.20（0.55–2.96） |
| [大水法中央残券](../data/evidence/dashuifa_arch.yaml) · 台座 | B 7.61（5.28–13.97） | B 2.54（1.61–4.95） | D 1.67（0.77–4.10） |
| [大水法中央残券](../data/evidence/dashuifa_arch.yaml) · 龛后衬 | B 3.13（2.00–6.15） | B 8.83（6.17–16.09） | D 0.47（0.20–1.23） |
| [壁柱残段与两侧涡卷](../data/evidence/dashuifa_wings.yaml) · 合宽 | B 23.84（17.16–42.24） | B 9.53（6.87–16.73） | D 1.26（0.61–2.99） |
| [壁柱残段与两侧涡卷](../data/evidence/dashuifa_wings.yaml) · 壁柱 | B 2.96（1.88–5.85） | B 7.82（5.44–14.33） | D 1.36（0.58–3.59） |
| [壁柱残段与两侧涡卷](../data/evidence/dashuifa_wings.yaml) · 连接段 | B 1.91（1.11–4.01） | B 3.19（2.05–6.25） | D 1.20（0.46–3.37） |
| [壁柱残段与两侧涡卷](../data/evidence/dashuifa_wings.yaml) · 侧翼 | B 5.65（3.85–10.54） | B 4.44（2.96–8.42） | D 1.41（0.64–3.51） |
| [壁柱残段与两侧涡卷](../data/evidence/dashuifa_wings.yaml) · 露明墙脚 | B 7.79（5.41–14.27） | B 2.07（1.26–4.16） | D 2.26（1.05–5.52） |
| [石龛上部与冠饰](../data/evidence/dashuifa_crown.yaml) · 主冠 | B 4.58（3.06–8.68） | B 4.91（3.30–9.25） | D 1.10（0.49–2.78） |
| [石龛上部与冠饰](../data/evidence/dashuifa_crown.yaml) · 冠侧饰 | B 1.61（0.89–3.50） | B 4.17（2.77–7.97） | D 1.42（0.52–4.10） |
| [中券下狮首吐水口](../data/evidence/dashuifa_lion.yaml) · 狮首 | B 1.22（0.60–2.82） | B 1.09（0.51–2.59） | D 0.93（0.31–2.85） |
| [狮首下承水盘](../data/evidence/dashuifa_basins.yaml) · 承水盘组 | B 4.32（2.87–8.22） | B 6.89（4.75–12.70） | D 2.33（1.03–5.92） |
| [中央鹿犬池与池沿](../data/evidence/dashuifa_pool.yaml) · 池缘 | B 22.47（16.39–39.04） | B 0.38（0.09–1.07） | B 14.65（7.07–38.31） |
| [两侧塔池及环形喷水带](../data/evidence/dashuifa_side_pools.yaml) · 池缘 | D 13.76（6.77–31.17） | B 0.41（0.13–1.06） | B 18.07（9.49–43.07） |
| [东西两座塔形喷水装置](../data/evidence/dashuifa_towers.yaml) · 塔身与方基 | B 3.13（2.14–5.68） | B 13.89（10.47–23.12） | D 3.13（1.43–7.57） |
| [东西两座塔形喷水装置](../data/evidence/dashuifa_towers.yaml) · 基座 | B 3.13（2.14–5.68） | B 3.24（2.28–5.75） | D 3.13（1.43–7.57） |
| [两塔外露铜管占位](../data/evidence/dashuifa_outlets.yaml) · 外圈管端 | D 0.110（0.028–0.365） | D 0.49（0.13–1.60） | D 0.110（0.028–0.365） |
| [鹿形喷泉](../data/evidence/dashuifa_deer.yaml) · 动物站位 | B 1.44（0.81–3.07） | B 2.32（1.49–4.45） | D 2.28（0.85–6.47） |
| [鹿形喷泉](../data/evidence/dashuifa_deer.yaml) · 鹿座 | B 3.18（2.10–6.05） | B 0.67（0.25–1.68） | D 2.29（1.01–5.81） |
| [猎犬群喷泉](../data/evidence/dashuifa_hounds.yaml) · 动物站位 | B 1.90（1.17–3.79） | B 1.10（0.59–2.37） | D 0.59（0.24–1.57） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 层树 | B 3.49（2.41–6.25） | B 18.65（13.84–31.29） | D 3.49（1.61–8.33） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 树丛 | B 6.13（4.27–11.11） | B 9.28（6.77–16.03） | D 4.96（2.31–11.99） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 横向甬路 | B 24.29（18.03–40.89） | D 0.039（0.018–0.096） | B 2.47（0.86–7.59） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 中轴甬路 | B 1.42（0.89–2.73） | D 0.039（0.018–0.096） | B 11.33（6.09–26.05） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 背景墙 | B 58.99（42.47–105.09） | B 4.85（3.30–9.00） | D 0.71（0.34–1.68） |
| [池畔植栽与远景围合](../data/evidence/dashuifa_garden.yaml) · 盆栽 | B 1.94（1.20–3.86） | B 3.49（2.41–6.32） | D 1.78（0.73–4.73） |

## 第 14 幅 · 远瀛观

图像来源 [src_0002](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_yuanyingguan.jpg)。米制比例由地图位置和示意图转接，属 D 级推演复原。

| 构件与控制框 | 宽 · 米 | 高 · 米 | 深 · 米 |
| --- | --- | --- | --- |
| [远瀛观夯土台基及围护](../data/evidence/yuanyingguan_base.yaml) · 全台基 | B 39.57（29.71–66.05） | D 4.50（2.07–11.07） | D 41.22（19.26–99.55） |
| [远瀛观夯土台基及围护](../data/evidence/yuanyingguan_base.yaml) · 殿台 | B 30.31（22.07–52.82） | B 0.80（0.36–1.87） | D 23.94（11.18–57.81） |
| [远瀛观夯土台基及围护](../data/evidence/yuanyingguan_base.yaml) · 中轴铺地 | B 13.90（10.28–23.47） | D 0.025（0.011–0.060） | B 14.12（7.37–34.98） |
| [远瀛观夯土台基及围护](../data/evidence/yuanyingguan_base.yaml) · 庭前取景参考 | B 13.87（10.20–23.51） | B 1.50（0.99–2.78） | B 5.18（2.70–12.62） |
| [远瀛观夯土台基及围护](../data/evidence/yuanyingguan_base.yaml) · 庭院外墙 | B 39.57（29.71–66.05） | B 2.07（1.42–3.75） | D 0.47（0.24–1.06） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 合宽与总高 | B 30.31（22.07–52.82） | B 16.37（11.81–28.78） | D 23.30（10.88–56.26） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 中部殿身 | B 14.43（10.27–25.83） | B 7.02（4.87–12.89） | D 19.28（9.01–46.56） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 檐部 | B 13.01（9.23–23.36） | B 2.20（1.35–4.47） | D 19.28（9.01–46.56） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 正脊 | B 10.43（7.35–18.84） | B 3.85（2.55–7.34） | D 8.34（3.92–20.10） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 中央顶饰 | B 2.38（1.44–4.88） | B 2.88（1.81–5.77） | D 2.14（0.87–5.85） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 侧翼 | B 7.34（5.16–13.21） | B 7.31（5.15–13.17） | D 23.30（10.88–56.26） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 侧亭 | B 3.36（2.22–6.41） | B 2.69（1.73–5.25） | D 3.36（1.48–8.54） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 亭顶 | B 4.10（2.76–7.70） | B 2.79（1.80–5.42） | D 4.10（1.84–10.26） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 窗面 | B 2.45（1.57–4.79） | B 4.11（2.79–7.64） | D 0.98（0.42–2.55） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 门面 | B 2.35（1.46–4.72） | B 4.47（3.00–8.42） | D 0.82（0.34–2.20） |
| [远瀛观主体立面与屋顶](../data/evidence/yuanyingguan_facade.yaml) · 翼顶 | B 6.51（4.55–11.78） | B 1.55（0.90–3.22） | D 23.30（10.88–56.26） |
| [远瀛观正面券门与圆饰](../data/evidence/yuanyingguan_entry.yaml) · 门楼 | B 7.32（5.08–13.40） | B 11.52（8.15–20.75） | D 0.88（0.41–2.14） |
| [远瀛观正面券门与圆饰](../data/evidence/yuanyingguan_entry.yaml) · 券框 | B 3.32（2.16–6.42） | B 5.05（3.43–9.45） | D 0.53（0.23–1.37） |
| [远瀛观正面券门与圆饰](../data/evidence/yuanyingguan_entry.yaml) · 圆饰 | B 3.50（2.29–6.73） | B 3.47（2.27–6.68） | D 0.49（0.21–1.26） |
| [远瀛观雕花石柱](../data/evidence/yuanyingguan_columns.yaml) · 立柱 | B 1.23（0.64–2.77） | B 6.43（4.44–11.86） | D 1.23（0.43–3.70） |
| [远瀛观雕花石柱](../data/evidence/yuanyingguan_columns.yaml) · 基座 | B 2.28（1.42–4.54） | B 1.41（0.78–3.03） | D 1.80（0.75–4.78） |
| [远瀛观平台前缘栏杆](../data/evidence/yuanyingguan_rail.yaml) · 中央段 | B 14.46（10.65–24.51） | B 1.56（1.04–2.88） | D 0.49（0.24–1.11） |
| [远瀛观平台前缘栏杆](../data/evidence/yuanyingguan_rail.yaml) · 侧栏 | B 10.67（7.87–18.08） | B 1.09（0.66–2.15） | D 0.31（0.15–0.70） |
| [远瀛观前庭树列](../data/evidence/yuanyingguan_garden.yaml) · 层树 | B 2.85（1.94–5.23） | B 5.27（3.83–9.11） | D 2.85（1.29–6.97） |

## 第 16 幅 · 观水法

图像来源 [src_0003](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_guanshuifa.jpg)。中央石件直接定尺。其他部位仍受透视、造型和深度假设影响。

| 构件与控制框 | 宽 · 米 | 高 · 米 | 深 · 米 |
| --- | --- | --- | --- |
| [观水法石屏与浮雕](../data/evidence/guanshuifa_screen.yaml) · 中央屏心 | A 1.14（1.09–1.19） | A 2.20（2.10–2.30） | A 0.63（0.57–0.69） |
| [观水法石屏与浮雕](../data/evidence/guanshuifa_screen.yaml) · 侧屏 | B 0.84（0.66–1.07） | B 2.36（2.01–2.77） | D 0.54（0.28–0.91） |
| [观水法石屏与浮雕](../data/evidence/guanshuifa_screen.yaml) · 背景墙 | B 8.37（7.40–9.53） | B 3.64（3.16–4.21） | D 0.46（0.27–0.70） |
| [观水法石屏与浮雕](../data/evidence/guanshuifa_screen.yaml) · 基座 | B 8.53（7.54–9.70） | B 1.41（1.20–1.66） | D 0.82（0.48–1.24） |
| [观水法石屏与浮雕](../data/evidence/guanshuifa_screen.yaml) · 端部 | B 0.58（0.43–0.78） | B 3.89（3.38–4.57） | D 0.56（0.28–1.00） |
| [屏上装饰与两侧尖塔形构件](../data/evidence/guanshuifa_top.yaml) · 压檐 | B 8.63（7.63–9.82） | B 0.56（0.40–0.75） | D 0.72（0.42–1.09） |
| [屏上装饰与两侧尖塔形构件](../data/evidence/guanshuifa_top.yaml) · 外端顶饰 | B 0.31（0.18–0.47） | B 0.88（0.69–1.11） | D 0.31（0.12–0.63） |
| [屏上装饰与两侧尖塔形构件](../data/evidence/guanshuifa_top.yaml) · 中段顶饰 | B 0.33（0.19–0.49） | B 0.93（0.74–1.17） | D 0.33（0.13–0.65） |
| [屏上装饰与两侧尖塔形构件](../data/evidence/guanshuifa_top.yaml) · 内侧顶饰 | B 0.33（0.20–0.49） | B 0.85（0.67–1.08） | D 0.33（0.13–0.66） |
| [屏上装饰与两侧尖塔形构件](../data/evidence/guanshuifa_top.yaml) · 方尖塔 | B 0.87（0.67–1.09） | B 2.36（2.00–2.77） | D 0.87（0.45–1.46） |
| [观水法平台及折线台阶](../data/evidence/guanshuifa_steps.yaml) · 台阶 | B 5.55（4.82–6.54） | B 0.64（0.50–0.83） | D 1.38（0.46–3.39） |
| [观水法平台及折线台阶](../data/evidence/guanshuifa_steps.yaml) · 台面 | B 8.64（7.68–9.86） | B 0.64（0.50–0.83） | D 2.29（0.69–6.10） |
| [观水法平台及折线台阶](../data/evidence/guanshuifa_steps.yaml) · 座台两翼石栏 | B 1.57（1.31–1.89） | B 0.56（0.41–0.75） | D 0.18（0.10–0.30） |
| [观水法中央宝座](../data/evidence/guanshuifa_throne.yaml) · 宝座 | B 2.06（1.75–2.45） | B 2.50（2.16–2.95） | D 1.21（0.69–1.93） |
| [观水法中央宝座](../data/evidence/guanshuifa_throne.yaml) · 上盖 | B 1.39（1.16–1.69） | B 1.09（0.89–1.35） | D 1.06（0.59–1.72） |
| [观水法两侧西洋门](../data/evidence/guanshuifa_gates.yaml) · 侧门 | B 3.15（2.70–3.64） | B 3.76（3.24–4.32） | D 0.72（0.41–1.12） |
| [观水法两侧西洋门](../data/evidence/guanshuifa_gates.yaml) · 侧阶 | B 1.85（1.56–2.24） | D 0.51（0.29–0.78） | B 2.59（1.16–5.07） |
| [观水法两侧层树与围合](../data/evidence/guanshuifa_garden.yaml) · 层树 | B 1.53（1.24–1.94） | B 5.45（4.61–6.67） | D 1.53（0.83–2.59） |
| [观水法两侧层树与围合](../data/evidence/guanshuifa_garden.yaml) · 绿篱 | B 1.76（1.47–2.10） | B 1.69（1.40–2.01） | D 1.82（1.01–2.88） |
| [观水法两侧层树与围合](../data/evidence/guanshuifa_garden.yaml) · 背景墙 | B 30.61（26.23–35.52） | B 2.86（2.35–3.45） | D 0.34（0.19–0.52） |
| [观水法两侧层树与围合](../data/evidence/guanshuifa_garden.yaml) · 中轴甬路 | B 1.32（1.07–1.70） | D 0.011（0.006–0.018） | B 5.34（3.23–8.25） |

## 现状照片的参照物与换算

下表只供残迹状态使用。各照片中可直接辨认的外表面属 A 级依据。比值换算还需假定绘画标尺、共面或视线关系，米数按 D 级推演复原。数值与复原图不吻合的原因未定，不能推断损失或位移量。

[照片手录点](../data/calibration/photo-references.json) · [逐张取边情景](../data/calibration/photo-checks.json) · [取舍依据](../data/conflicts.md#remnants)

| 现状外部量 | 采用值 · 米 | 工作范围 · 米 | 证据与换算 |
| --- | ---: | ---: | --- |
| [残券可见通高](../data/evidence/dashuifa_arch.yaml) | 8.32 | 3.74–21.60 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 291 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [残券顶卷横宽](../data/evidence/dashuifa_arch.yaml) | 4.69 | 2.02–12.81 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 164 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [残券两立柱外宽](../data/evidence/dashuifa_arch.yaml) | 5.89 | 2.59–15.79 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 206 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [券肩高](../data/evidence/dashuifa_arch.yaml) | 6.46 | 2.84–16.99 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 226 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [券内净空宽](../data/evidence/dashuifa_arch.yaml) | 2.17 | 0.84–7.00 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 76 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [下缘基石高](../data/evidence/dashuifa_arch.yaml) | 0.66 | 0.09–2.83 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 23 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [左侧壁柱残高](../data/evidence/dashuifa_wings.yaml) | 3.86 | 1.25–10.23 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 135 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [右侧壁柱残高](../data/evidence/dashuifa_wings.yaml) | 6.77 | 2.84–17.24 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 237 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [低联系段顶高](../data/evidence/dashuifa_wings.yaml) | 3.03 | 1.19–8.49 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 106 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [翼端涡卷顶高](../data/evidence/dashuifa_wings.yaml) | 3.97 | 1.69–11.32 | [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 的 139 / 834 × 第 15 幅两翼合宽。两次取边包络随图尺变化，非共面另作 ±1/3 试算。 |
| [内侧屏中心距中轴](../data/evidence/guanshuifa_screen.yaml) | 2.26 | 1.25–3.43 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 467 / 118 × 中央屏心实宽 ÷ 2。两次取边包络另作非共面 ±1/3 试算。 |
| [外侧屏中心距中轴](../data/evidence/guanshuifa_screen.yaml) | 4.59 | 2.52–6.92 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 951 / 118 × 中央屏心实宽 ÷ 2。两次取边包络另作非共面 ±1/3 试算。 |
| [端柱中心距中轴](../data/evidence/guanshuifa_screen.yaml) | 6.19 | 3.39–9.30 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 1282 / 118 × 中央屏心实宽 ÷ 2。两次取边包络另作非共面 ±1/3 试算。 |
| [中央屏心下沿至平台面](../data/evidence/guanshuifa_screen.yaml) | 1.60 | 0.84–2.43 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 166 / 228 × 中央屏心实高。两次取边包络另作非共面 ±1/3 试算。 |
| [端柱顶至平台面](../data/evidence/guanshuifa_screen.yaml) | 4.93 | 2.84–7.23 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 511 / 228 × 中央屏心实高。两次取边包络另作非共面 ±1/3 试算。 |
| [邻屏宽](../data/evidence/guanshuifa_screen.yaml) | 0.92 | 0.42–1.49 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 95 / 118 × 中央屏心实宽。两次取边包络另作非共面 ±1/3 试算。 |
| [邻屏高](../data/evidence/guanshuifa_screen.yaml) | 2.28 | 1.22–3.40 | [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 的 236 / 228 × 中央屏心实高。两次取边包络另作非共面 ±1/3 试算。 |
| [端柱正面合宽](../data/evidence/guanshuifa_screen.yaml) | 1.11 | 0.59–1.84 | [src_0014](https://commons.wikimedia.org/wiki/File:Ruins_of_Guan_Shuifa_20130323.jpg) 的 66 / 68 × 中央屏心实宽。单张斜视照片，非共面另作 ±1/3 试算。 |
| [左尖塔至邻近端柱横距](../data/evidence/guanshuifa_top.yaml) | 1.27 | 0.69–2.10 | [src_0014](https://commons.wikimedia.org/wiki/File:Ruins_of_Guan_Shuifa_20130323.jpg) 的 76 / 68 × 中央屏心实宽。单张斜视照片，非共面另作 ±1/3 试算。 |

大水法以 [src_0012](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_(20240708).jpg) 为主、[src_0011](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_202510.jpg) 校核。观水法以 [src_0015](https://commons.wikimedia.org/wiki/File:%E5%9C%86%E6%98%8E%E5%9B%AD%E8%A7%82%E6%B0%B4%E6%B3%95%E9%81%97%E5%9D%80%E5%9B%BE.jpg) 为主、[src_0014](https://commons.wikimedia.org/wiki/File:Ruins_of_Guan_Shuifa_20130323.jpg) 校核。两端柱宽与尖塔位置仅在后一张照片完整可读。

## 双塔管端补充量

每塔 44 根暂按 C 级园方文字。内 8、外 36 为 D 级分配。表中方位用于定位两圈实心体块，不含内径、水流或地下结构。

| 外部量 | 采用值 · 米 | 工作范围 · 米 | 级别 | 比例关系 |
| --- | ---: | ---: | --- | --- |
| 内圈外露高 | 0.838 | 0.144–3.666 | D 推演复原 | tip.height_m × high |
| 内圈东西半径 | 3.923 | 1.286–11.845 | D 推演复原 | pool.width_m × inner_radius |
| 内圈南北半径 | 5.151 | 1.802–16.368 | D 推演复原 | pool.depth_m × inner_radius |
| 外圈东西半径 | 5.368 | 1.759–16.209 | D 推演复原 | pool.width_m × outer_radius |
| 外圈南北半径 | 7.049 | 2.466–22.398 | D 推演复原 | pool.depth_m × outer_radius |

相对位置、旋转角、树冠层线和犬群落位均随卡片登记。成组排列的精确位置与残损断口多为 D 级，未赋予虚构的测量标准差。详细规则见[方法说明](methodology.md)。
