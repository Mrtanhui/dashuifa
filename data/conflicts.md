# 证据冲突与处理

下列编号指向[资料报告](../docs/sources_report.md)和[完整元数据](sources.jsonl)。判断针对本轮材料，待有新图档时复核。暂不采用的精确值均不进入建模参数。

<a id="plates"></a>
## 版画作者、制图与刊印时间

[故宫旧图录](https://www.dpm.org.cn/Uploads/File/pdf/32/4e/35/324e35d2f4fb81c795bd2c3c0f48bf67.pdf#page=1)将图稿追溯到郎世宁。[陈辉讲座 src_0031](https://www.dpm.org.cn/learing_detail/379500.html)据造办处活计档，分开了伊兰泰起稿、工匠绘制与刻印，郎世宁留有底稿仅为可能。[MIT src_0034](https://visualizingcultures.mit.edu/garden_perfect_brightness_02/ymy2_essay.pdf#page=11)述委托于 1783 年，故宫讲座述 1781 年启动。两者所指节点未必相同。图录采用多方相符的 1786 年成套刊印信息，统一署清宫廷画师与造办处工匠，不把画师当成所有工序的唯一作者。日期不能充当各单体的建成时间。

<a id="photo"></a>
## 早期影像的年代及异版

- [src_0008 编者图注](https://m.bjnews.com.cn/detail/1777287835169362.html)和[摄影史图 5.11](https://www.cpanet.org.cn/uploads/soft/141209/xtt1.pdf#page=51)将大水法题为 1873 年，[Thiriez 图录 27](https://api.pageplace.de/preview/DT0400.9781136800184_A23880632/preview-9781136800184_A23880632.pdf#page=13)约 1873 年。[清华版试读图 5](https://www.tup.tsinghua.edu.cn/upload/books/yz/061622-01.pdf#page=8)另题 1870。按多数可定位题注暂称约 1873 年，保留同底片与否的疑问。谢满禄 src_0010 的近似机位另有拍摄者和题年，独立保留。
- [查尔德侧门 src_0004](https://commons.wikimedia.org/wiki/File:Side_door_of_the_guanshuifa_in_Yuanmingyuan.jpg)题 1875–1877，[另一版本](https://commons.wikimedia.org/wiki/File:Thomas_Child_Princes_Porch.jpg)仅题 1870 年代。枝条、石阶、题字一致，pHash 汉明距离 10，合并。目录 206 号所引 1876 年在范围内，未据此锁死曝光日。北大书摘所列 1877–1878 年同类题材未核同底片，不增计。
- src_0005 有门上圆饰，src_0006 的取景及上缘状态不同。保留各自可见范围，不推定某年发生特定损毁。

<a id="pools"></a>
## 池形与留存范围

[src_0021 园方介绍](https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231505.html)与 [src_0039 报道文字](https://www.beijing.gov.cn/renwen/sy/whkb/202007/t20200723_1956970.html)称椭圆菊花式。[第 40 期研究索引](https://www.yuanmingyuanpark.cn/ymyyj/yj040/201612/t20161230_1330939.html)另见半海棠形说法，原页未取回，或分指不同池。src_0001 只支持曲线池缘。按园方文字确定喷泉群与池区关系，白模以前缘曲线和两侧池投影布置体块。隐蔽后缘、镜像、瓣数和残段断口均属 D 级推演复原。src_0031 提及只剩拱门，src_0021 同时提到石龛及前三池，两者可能分别指立面和全区。按 src_0011、0012、0016 的实际可见残存分件记录，不把残基补绘成完整池体。

第 15 幅两边裁切了塔池外缘。初版将控制框的图幅边界当作可读宽度，复核后撤回该判级。现按内侧与塔轴的间距推演半跨，**侧池全宽列 D**。正面轮廓对应的池体并不唯一，按左池九处读数选取一种闭合曲线，右池镜像。前沿个别转折仍相差约 0.612% 幅宽（14.44 px）。另见[局部对照图](../docs/compare/15-edges.jpg)、[轮廓试算与误差](../docs/compare/README.md)及[塔池证据卡](evidence/dashuifa_side_pools.yaml)。

<a id="jets"></a>
## 喷水塔数量与铜管计数

src_0001、0021、0034 及 0039 的文字共同支持画面左右各一座主体塔。另存[第 19 期四塔说检索线索](https://www.yuanmingyuanpark.cn/ymyyj/yj019/201012/t20101226_229498.html)，未核其统计对象与范围，暂以铜版画可直接辨认的一对为陈列依据。十三级是 src_0021、0032 的文字信息，按 C 级。本版取 [园方 src_0021](https://www.yuanmingyuanpark.cn/cgll/zyjd/ccy/201101/t20110105_231505.html) 的 **44 根**，按单塔周边理解，每侧各放 44 个外部实心标记。这个“按单塔计”的读法仍待核实。园方段落专指大水法方塔和周边喷水设施，语境比[市园林绿化局 src_0032](https://yllhj.beijing.gov.cn/ztxx/lhysh/sh/202209/t20220915_2816119.shtml)所写 **88 根**更明确。后者同文混入海晏堂生肖报时，需谨慎使用。双塔相加恰为 88，不能据此断定另一条记载是在合计。版画不能逐管数清。

颜家珍《中国园林的瑰宝——圆明园》第 63 页（src_0043）也并列两说。[清华附中作者简介](https://qhfz.edu.cn/info/1090/20647.htm)仅核作者与题名。src_0044 表述与园方接近，未作独立一票。[src_0045](https://www.icm.gov.mo/rc/viewer/pdfViewerParts/10043/3536#page=4)检索摘文另有 8 和 28 的分圈说法，合计不符。白模仅借用内圈 8 的配置假说，外圈 36 是由所选总数相减而得。**数量取 C 级文字，排列、间距、外形、两圈高差均记 D 级推演复原**。详见[管端卡](evidence/dashuifa_outlets.yaml)。实物内径、内芯和输水结构均在范围外。

<a id="animals"></a>
## 鹿犬、生肖、卷尾兽及石鱼

[src_0032](https://yllhj.beijing.gov.cn/ztxx/lhysh/sh/202209/t20220915_2816119.shtml)混用了“大水法”与生肖报时场景。依据 src_0025、0031 对海晏堂的明确定位以及 src_0001、0021、0034 的大水法图文，鹿犬归大水法，生肖兽首不纳入。园方另提东西卷尾铜兽，[研究索引](https://www.yuanmingyuanpark.cn/ymyyj/yj040/201612/t20161230_1330939.html)用翻尾海猪一词，暂不定物种。

[src_0019](https://wwj.beijing.gov.cn/bjww/362679/362688/671819/index.html)证实有回归石鱼。[src_0033](https://news.ifeng.com/c/8TsLjeYqDnu)报道它们出现在亚当拍摄的大水法照片中。另有[网络资料](https://pg.js.cn/guide/the-winter-palace/xi-yang-lou/Dashuifa-Site.html)与报道的长、高数值不同。既未核验原始测量，又无乾隆期原位证据，不采尺寸、不把该对石鱼放入固定位置。不能由相似轮廓把石鱼、卷尾铜兽和谐奇趣的喷水装饰并为一种。

<a id="plans"></a>
## 图纸对象与测量范围

src_0022 载远瀛观平立面研究，src_0026 描述 1961 年金勋复原图。二者不替代乾隆期竣工实测。src_0042 的谐奇趣平面由图注定在 1860 年之后，src_0040 另述样式雷 985 号，尚不能断定同图不同年。src_0025 指出国图同名海晏堂图涉及西苑。都不拿来填大水法尺寸，工程占地、照片像素与版画纸张尺寸也不得替代实物尺寸。

<a id="scale"></a>
## 图尺、地图点位与建筑尺寸

[OpenStreetMap 三个景点 src_0047](https://mapcarta.com/zh/N269720154)的首尾相距约 61.66 米。[Chumwa 示意图 src_0048](https://commons.wikimedia.org/wiki/File:Gartenplan_der_Xiyang_Lou.png)按所绘图尺计算约 95.00 米。取前者作长基线，因为地图节点能直接复算现址相对位置，从两端推回的中池点距与地图对应段相差约 0.68 米。示意图的轴距差异很大，保留较大图尺作为敏感性情景。图符与建筑中心可能不同，作图比也可能局部变动，不强制修改铜版画比例来凑齐两套读数。第 15、14 幅的米制转接均属 D 级。

[远瀛观地样 src_0049](https://www.dpm.org.cn/Uploads/File/pdf/2d/f5/a4/2df5a4d604e7ed2a46d6f4a610634675.pdf#page=1)上下两种室内分隔与考古揭露的外部道路信息适用范围不同。采用两翼前凸的外观和上图外轮廓比例。三项室内净距交叉核算见[尺寸表](../docs/dimensions.md)，未将净距直接转成庭院边长。未经证实不把工程或考古清理面积折算为建筑尺寸。

<a id="views"></a>
## 相向的画幅与树列

[第 15 幅](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_dashuifa.jpg)与[第 16 幅](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_guanshuifa.jpg)朝向相反。两图中的层树间距、相对高度与遮挡不完全相容。各图在固定镜头中取其所画范围，全轴线中分别占位，未认定它们是同一组实物或历史总株数。立面与画外邻景的接合均待复核。

<a id="remnants"></a>
## 现状参照物与版画有何不同

- [2025 年照片](https://commons.wikimedia.org/wiki/File:Yuanmingyuan_Ruins_of_Dashuifa_202510.jpg)和 2024 年照片 src_0012 中，以两侧卷翼外端为参照，残券高宽比分别约 0.355、0.349。第 15 幅的券顶到下方可见基线约占两翼框宽 0.50。对现状采用实物照片比例，对复原采用画幅关系。两者共享中轴和位置。现状高度随版画转接的翼宽而变，属 D 级。埋深、破损、画法和观察平面均可能改变比例，这个差不能当作石件损失量。
- [2019 年照片 src_0015](../docs/thumbs/src_0015.jpg)中，内侧两屏的中心横距约是中央石件全宽的 467/118。正面投影折半约 2.26 米。[2013 年斜视图 src_0014](../docs/thumbs/src_0014.jpg)约 2.18 米。第 16 幅则为 148/104 × 1.14 ≈ 1.62 米。实物回归与复位有 src_0019、0033 依据，但图中石框取边、非共面和艺术透视都可能造成差异。两态采用各自的外观证据，未认定曾经移动了哪块石件或移动多远。
- 现状屏心下边离平台面约 1.60 米。版画屏段下边到画中地面也约 1.60 米。二者基准面不同。现状屏座以台阶顶为起点，复原以原画地面为起点。详见[照片取点](calibration/photo-references.json)和[条件试算](calibration/photo-checks.json)。

## 三幅画的投影与实物优先级

本轮固定观水法屏心宽 1.14、高 2.20、厚 0.63 米。原画中央外框约宽 104 像素，高约 214 像素，按同面宽高比粗算会得到约 2.35 米。框边、底座遮挡和版画透视会影响读数。保留第 64 页公布的实物高度 2.20 米，原画外框不充当屏心净高。两轮只调整 D 级构造比例与非实测轮廓，未改 A 级尺寸或相机投影。见[复审](../docs/review-composition.md)。

[普林斯顿大学艺术博物馆藏 2022-27 a–c](https://artmuseum.princeton.edu/art/collections/objects/138657)所列厘米数为画幅和装裱尺寸。回归石鱼也缺能在第 15 幅定位的同名控制线。均未据此改变两塔轴距、中央券高或池宽。
