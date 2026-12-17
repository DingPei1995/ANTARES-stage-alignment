# QuickAlignment 用户指南

ANTARES 线站（SOLEIL）· 在样品托上找到样品、转动时保持样品在光斑上、为布里渊区高对称点选择转角

## 目录

1. [QuickAlignment 的用途](#quickalignment-的用途)
2. [启动程序](#启动程序)
3. [坐标与电机](#坐标与电机)
4. [Samples 页：绘制样品托](#samples-页绘制样品托)
5. [Stage & Optics 页：移动到样品](#stage--optics-页移动到样品)
6. [Rotate sample 页：转动而不丢失样品](#rotate-sample-页转动而不丢失样品)
7. [Correct SN：把该点放回分析器焦点](#correct-sn把该点放回分析器焦点)
8. [Quick sample rotation：无需准备直接转动样品](#quick-sample-rotation无需准备直接转动样品)
9. [精度：线站上的实测](#精度线站上的实测)
10. [为布里渊区高对称点寻找转角](#为布里渊区高对称点寻找转角)
11. [Session、样品托与配置](#session样品托与配置)
12. [一次典型的机时流程](#一次典型的机时流程)
13. [提示信息与处理方法](#提示信息与处理方法)

---

## QuickAlignment 的用途

ANTARES 的光斑在微米量级或更小，而样品托有 18 × 15.5 mm。QuickAlignment 把样品托和样品的几何信息换算成
**电机位置**：

- 每个样品或 device 在初始取向（SRn = 120°，SRz = 0°）下的 ST、SZ、SN；
- 把样品放到光斑上、并位于分析器焦点处所需的 ST / SN / SZ 和聚焦元件位置；
- 转动（SRn、SRz）之后，让同一点回到光斑上的位置，以及保持其聚焦的聚焦元件位置；
- 对没有做任何准备（没有照片）就在光斑上找到的样品，仅凭聚焦元件位置给出转动后的位置（*Quick sample rotation* 页）；
- 对二维六角晶体（graphene、WSe2 等），把 Γ、K 或 M 点移到狭缝中心所需的 SRn / SRz，以及达不到时的解决办法。

程序不会移动任何电机，它只给出数值，由你在线站控制系统里输入。

**本指南的例子。** 所有截图都来自同一个真实例子：一块 **gating plate**，上面是衬底 **SampleA**（Si，H = 0.525 mm）和它上面的 device **D1**，2026 年 10 月用 **capillary** 测量（使用该次机时的配置 2026-10-24 23:55）。衬底在手机拍的托照片上标出，D1 在显微镜照片上定位；在初始取向下把 D1 移到光斑上，找到后修正其位置，然后把托转到 SRn = 92°、SRz = −24°，在线站上于预测位置再次找到了 D1。*Quick sample rotation* 页用 2026-11-14 标定报告中的 graphene 样品 **Cav** 作例子。

## 启动程序

首次安装：`pip install PyQt5 numpy matplotlib`。然后双击 **`QuickAlignment.py`**（Windows 下可用
`QuickAlignment.pyw`，不弹出控制台），或运行 `python QuickAlignment/QuickAlignment.py [session.json]`。

每次启动时程序会询问装的是哪种 **样品托**、用的是哪种 **聚焦元件**：

![启动时选择样品托和聚焦元件](images/guide/setup_dialog.png)

- **Standard Ta plate（标准 Ta 托）**：18 × 15.5 mm 底板，中间 11 mm 宽的凸台，高 5.0 mm。
- **Gating plate（门电压托）**：同上，下方有接触块（3 个金电极、4 颗螺丝）；样品只能放在接触块上方 11 × 10.5 mm 的区域。
- **Custom plate（自定义托）**：底板加自定义的块（长、宽、中心 y、从底板背面量起的高度；高度至少 4.5 mm，更低时样品架会碰到 OSA）。
- **聚焦元件**：*zone plate + OSA*（只能用 95 eV）或 *capillary*（30–180 eV）。程序会载入线站人员为该元件做的最新配置（显示在工具栏中）。

## 坐标与电机

| 名称 | 含义 | 范围 |
|---|---|---|
| x, y | 样品托上的位置（mm），正视图、tab 朝上，原点 = 底板中心 | – |
| H | 样品高出托面的高度（mm） | – |
| ST | 沿分析器焦平面；ST < 0 时样品向左上移动（俯视） | −9 … 9 mm |
| SN | 垂直于分析器焦平面；SN = 65 为传样位置 | −12 … 65 mm；低于 SN_f 时可能先发生碰撞（见 *防碰撞*） |
| SZ | 竖直方向 | 35 … 45 mm |
| SRn | 绕样品法线的方位角；SRn = 120°：托竖直、tab 朝上 | 可用 60 … 180° |
| SRz | 绕竖直轴转动；SRz = 0：托平行于分析器焦平面 | 可用 −25 … +10° |
| PIX, PIY | 压电台，0 … 300 µm，中心 150 µm | – |

在初始取向下，托上一点 (x, y) 在 **ST = ST0 − x，SZ = SZ0 − y** 时位于光斑上；高度为 H 的样品在
**SN = SN_f + H** 时位于分析器焦点（ST0、SZ0、SN_f 来自配置文件）。电机输入框不接受超出行程的数值。

**样品托在托座里有倾斜。** 样品托在托座里可能是斜的（*Configuration…* 中的 *Plate tilt along u / v*，单位为度；
u、v 即样品托上的 x、y）：样品托表面沿 +x / +y 每 mm 朝分析器升高 sin(倾角)，倾斜和样品托一样随 SRn 与压电台转动。
倾斜是样品台的属性，与聚焦元件无关：最新测得的倾斜用于所有配置，capillary 和 zone plate 都用，较早的配置也用
（*Configuration…* 中注明倾斜取自哪份配置）。2026-11-27 测得沿 x −0.26°、沿 y +1.60°：样品托上高 3 mm（+y）的样品，其聚焦 SN
比中心处的样品大 0.084 mm。QuickAlignment 在所有地方都考虑了这一点：由高度 H 求 SN 时按样品的 x、y 计算（初始位置、
*Set SN by eye*、Stage & Optics 中的 SN 提示），转动后的位置按倾斜的样品托计算，布里渊区工具以倾斜样品托的法线为
初始表面法线。0 表示样品托是平的。倾斜只对应样品托的一次安装：样品托取出再装回后，由线站人员重新测量。

## Samples 页：绘制样品托

![Samples 页](images/guide/samples_tab.png)

图中是例子用 *From photo…*（下一节）识别后的样品托：衬底 SampleA 及其 device D1（已选中，蓝色标记）。红色十字是托中心（x = y = 0），灰色框是样品区（gating plate：接触块上方 11 × 10.5 mm）。

- **画样品**：在托的空白处拖动鼠标。拖动样品可 **移动**，拖动边或角可 **改变大小**（鼠标位置取整到 0.1 mm）。也可以按 *Add sample* 后直接输入数值。
- **表格**：名称、x、y、长 L、宽 W、高 H 都可以精确输入（输入值不取整）。*Default H* 是新样品的默认高度（0.525 mm：标准 Si 片）。*Type* 显示 *sample*，或 *substrate (n)*（n 为其 device 数）。
- **衬底上的 device**：选中衬底，按 *Add device*，选择两条参考边（*X ref* left/right、*Y ref* bottom/top）以及到 device 中心的距离 dx、dy，也可以拖动蓝色标记。表格及其下方一行还给出 device 在托上的位置 x、y。device 随衬底一起移动。带 device 的衬底在目标列表里只列出它的 device（例如 *SampleA/D1*）。
- **Device from photo…**：从一张显微镜照片给选中的衬底添加 device，不必重新识别样品。与第 2 页相同：先在两边沿同一方向画线（例如沿衬底的一条边）确定方向，再用已画衬底的角和衬底上已有的 device 作为点对（点击会吸附到它们上）按最小二乘确定缩放和平移，照片不会被扭曲（也可以用本次运行中用过的托照片来匹配）；点出的 device 被添加，已有的不变。
- **Status**：`ok`，或问题说明（完全不在样品区上、重叠、device 不在衬底上）。图上红色的项目有问题。比 riser 大的衬底伸出 riser 边缘（硅片常常如此）不算问题：显示 `ok; extends past the sample area edge`，不标红。
- 滚轮 = 缩放，中键拖动 = 平移，右键 = 显示整个托，Del = 删除选中项（*Delete selected*）。最下面一行显示鼠标处的托坐标。

### 从照片识别样品

除了手画，也可以拍一张样品托照片（样品面，手机照片即可），让程序找出样品。按 **From photo…**，程序先问照片是 **俯视图**（从正上方拍）还是 **斜拍**，再打开对应的窗口：

![照片是俯视图吗？](images/guide/photo_question.png)

- **Top view（俯视图）**：用 riser 的四个角配准照片（下面的步骤）。照片没有拍全 riser 时，见[俯视图只拍到部分 riser](#俯视图只拍到部分-riser)。
- **At an angle（斜拍）**：先点 riser 四个角，再点至少两个 plate 上其他的角；见[斜拍照片](#斜拍照片)。

![从照片识别样品](images/guide/photo_dialog.png)

1. *Open photo…*（或在 *recent photos…* 中选择本次运行中用过的、或随打开的 session 保存的照片，连同已点的点，见 [Session、样品托与配置](#session样品托与配置)）。右图的托模型上标出了样品区的四个角 **1–4**，下一个要点的点显示为 **红色**。在照片上点击这个点，然后点下一个红色的点（1 左上、2 右上（tab 一侧）、3 右下、4 左下；gating plate：3 和 4 是样品区与接触块相交处）。滚轮 = 缩放（可以放大到足够精确地选点），中键拖动 = 平移，右键 = 显示整张照片；之后可以拖动标记微调。*Undo last point*（Ctrl+Z）撤销最后一个点，*Clear all points* 重新开始。
2. 照片被映射到托模型上（右图，蓝色轮廓）。检查轮廓是否和照片中的托重合。光标在右图和照片上都会显示托坐标（x、y，mm）。
3. **在右图中给每个样品画框**（*Draw box on plate model*，默认打开）：从样品的一个角拖到对角，照片就叠在托模型下面（*photo opacity* 调节透明度）。框按 0.05 mm 取整。点击选中框（Ctrl + 点击：多选）；**Delete selected**（或 Del）删除，**Merge selected** 合并画在同一样品不同部分上的框，*Remove all boxes* 重新开始。例子中在衬底上画了一个框（绿色）；名称直接在表格里输入（S1 → SampleA）；*Devices* 列是在第 2 页标出的 device 数。
4. 再对照照片检查一遍：列表中的框都会被添加。
5. 输入 **高度 H**（从上方看不出来；默认为 *Default H*），可以在表格中逐个修改，或用 *Set H of all*。
6. 需要的话在第二张照片上定位 device（见下面的第 2 页），然后按 **Add to plate**。勾选 *Remove the samples already on the plate* 会替换托上已有的样品。

框使用托坐标；之后可以像手画的样品一样移动、改大小、添加 device。精度取决于四个角点得准不准（约 0.1–0.3 mm），剩下的误差由 Stage & Optics 页的 *Fine tunings by ZPS/CPS* 修正。全部在本机计算，不联网。

**怎样点准角点。** 角点是 **凸台**（riser 顶面 = 样品区）的角，不是下面更宽的底板的角。角磨损或变圆时，点在两条直边延长线的交点上。在右图中检查蓝色轮廓是否一圈都沿着凸台边缘和底板：只要有一个角点偏了，整个托都会变形。

#### 用 riser 周围的方框自动找角

俯视时，*Open photo…* 打开照片后会弹出一个窗口，帮你找四个角：

![找 riser 的角](images/guide/photo_find_riser.png)

1. **把照片转到托直立**（tab 朝上，边沿着虚线）：**在照片上拖动**，像转动旋钮一样；按住 Shift 以 15° 为步长。角度也可以在上方直接输入。
2. 按 **Draw box**，然后 **贴着 riser（样品区）拖一个方框**：每边在 riser 边外几个像素。程序在框线内侧附近找沿整条边都是直的最强的边，所以银胶、样品、导线不会误导它；框外的托轮廓和更靠里的样品边会被排除。
3. 松开鼠标后程序找到四个角（在测试过的照片上精度不到一个像素），用绿色画出并按点击顺序编号；此后在照片上拖动又是旋转，按钮变成 **Redraw box**。对照 riser 的边检查角点（滚轮放大）。
   - **Use these corners**：窗口关闭，角点放到照片上，托模型的映射和手点的一样。可以在那里拖动角点修正，或按 **Discard found corners** 改为手动点四个角。*Find corners from a box…* 可以重新打开这个窗口。
   - **Redraw box**（再拖一个新方框），或重新旋转照片：方框和找到的角都会清除。
   - **Cancel**：关闭窗口，不放角点；按下面第 1 步手动点角。

如果框里找不到 riser，窗口会提示：确认托已经转正，再贴近 riser 重新画框。

**衬底（例如硅片）盖住 riser 的边** 时，被盖住的那段边看不见。盖住 **不到一半** 时没有影响：这条边在大部分长度上仍然是直的。盖住 **超过一半** 时，程序分不出 riser 边和衬底边，也不会察觉：衬底边离 riser 边 0.5 mm 以内时（刚伸出 riser 边，或刚在 riser 内侧），可能把衬底边当成 riser 边；衬底伸出 riser 很多时，可能找到一条错误的线。请检查这条边：在照片窗口里拖动角点，或按 *Cancel* 手动点角。整条边都被盖住时，它两端的角根本看不见：改用对边的两个角和两条侧边（[见下](#俯视图只拍到部分-riser)）。

再看两个例子，都是其他托的手机照片：一张是略微倾斜拍摄的 gating plate（riser 表面的斑点和银胶不会误导找边），一张是装在样品台上、从正面拍、前景失焦的标准托：

![倾斜拍摄的 gating plate：找到的四个角](images/guide/photo_find_riser_tilted.png)

![装在样品台上的标准托：找到的四个角](images/guide/photo_find_riser_mounted.png)

**照片没有拍全 riser** 时也一样：在 riser 超出照片的地方，把方框画到照片外面。每条边只在照片内的部分查找，程序自己判断属于哪种情况：
- **方框每条边都有一部分在照片上**（截掉了一个角）：四个角都给出，照片外的那个角是它两条边延长后的交点。截掉得越多，这两条边在照片上越短，这个角越不准，请检查；
- **方框有一条边完全在照片外**：照片上只有两个角。程序找出这两个角和两条侧边（点 **a**、**b**），照片窗口直接进入两角模式（[见下](#俯视图只拍到部分-riser)），不需要用户选择；
- 两条边以上完全在照片外：照片上不到两个角，无法处理。

![照片截断的 riser：找到的两个角和侧边](images/guide/photo_find_riser_cut.png)

#### 俯视图只拍到部分 riser

照片是从正上方拍的，但没有拍全 riser（近拍、低倍显微镜）时，按 **Riser not all on the photo?…**，在 riser 示意图上点照片里有的 **两个相邻角**（同一条边的两端；选对角会被拒绝）。回到窗口后，在照片上按 **1、2** 的顺序点这两个角：放第 2 个点时，有一条虚线从点 1 跟着光标走，可以先把它对准这条边。

![俯视图，两个 riser 角](images/guide/photo_two_corners.png)

之后程序在照片上画出从这两个角出发的两条 **侧边**（橙色虚线），每条边上有一个点 **a**、**b**，放在两个角预测的边上；蓝色轮廓显示整个 riser。如果轮廓或侧边没有贴住照片上的 riser，把 **a** 或 **b** 拖到真实的边上（边上任意位置都可以：只有垂直于边的距离起作用），或者拖动角点。照片只做旋转、缩放和平移（不变形），使角点和边上的点尽可能吻合（最小二乘）；提示行给出吻合程度（µm rms，超过 50 µm 显示 *Large: check the points*）。拖过的点留在原处，没拖过的跟着角点走。**Back to 4 corners** 回到通常的四个角。

只适用于真正从上方拍的照片（支架上的相机或显微镜）：几度的倾斜不会被校正，在 riser 远端会造成最多约 0.1 mm 的位置误差。

#### 斜拍照片

四个角能把 riser 顶面准确映射，无论拍摄角度如何；但在斜拍照片上，其他高度的东西（较厚的样品、底板）会出现偏移（约 h·tan θ，例如 40° 时 0.5 mm 高偏 0.4 mm）。这种照片选 **At an angle**：点完 riser 四个角后，再标出 **至少两个其他高度上的 plate 角**，每个 **先在照片上点，再在托模型上点**（右图）。模型上只能选已知的 plate 角：底板、tab、倒角端点、tab 肩部、接触块；它们是 **灰色小圆圈**（提示框显示名称和高度），点击会选中最近的、还没用过的角。点对在两边都编号 5、6……（品红色）；在模型上点之前，再点一次照片会移动该点。*Undo last point* 先删除最后一对在模型上的点，再删除它在照片上的点；*Clear corner pairs* 删除所有点对（riser 四个角保留）。

![斜拍照片](images/guide/photo_angle.png)

有两对或更多时，程序用所有点拟合相机模型，在每个高度上校正透视（底板轮廓画在它自己的高度上），提示行给出吻合程度（rms 和最差一对，像素）。在那之前只配准 riser 顶面。点对越多，点击误差平均得越好。样品高度 **H** 仍需输入：一张照片测不出它，H 的误差会使位置偏移约 ΔH·tan θ。

#### 第 2 页：在第二张照片上定位 device

样品托照片能看出衬底在哪里，但通常看不清 device；近距离照片（显微镜、相机）能看到 device，却往往拍不到衬底边缘，而且它的面内角度常常和托照片不同。两张照片分两步对应：先在两边沿同一方向画线确定方向，再在两边标出相同的点确定缩放和位置：

![在第二张照片上定位 device](images/guide/photo_devices.png)

1. 选择 **substrate**（或在第 1 页选中它的框）。左图是它周围的托照片，已经是托坐标。按 **Open device photo…** 打开 device 照片（右图）。
2. *Step 1 draw the same direction on both*：在每张照片上，沿两边都能看到的一个直的特征（衬底的边、长的图形线，或经过两个特征的轴线）点两个点 **A**、**B**，先在左图，再在 device 照片上。**只用到方向**：A、B 在两张照片上不必是同一位置（比 device 照片还长的边也可以），但两边 A → B 的指向应当一致（指向相反也可以：照片会多转 180°）。两点相距越远，角度越准。方向线（品红色虚线）给出 device 照片在托上的角度；可以拖动这两个点调整，在某一边第三次点击会在那一边重新画线。两边都画好后自动切换到 Step 2。
3. *Step 2 mark the same point on both*：先在左图点一个在 device 照片上也能看到的特征（银胶点、图形的角、划痕），再在右图点同一个特征；标记带编号，可拖动。至少需要 2 对点。device 照片只做**旋转（由方向确定）、缩放和平移**，不会被扭曲：缩放和平移取使所有点对的总偏差最小的值（最小二乘）。托照片分辨率较低，每次点击都会有些偏差：点对越多，这些误差被平均得越好，而不是像穿过每个点的拟合那样把照片扭曲。视图上方一行显示角度、比例（µm/像素）、点的偏差（µm rms）以及偏差最大的点：偏差大说明有点点错了。点对达到 3 对及以上时，如果仅由这些点得到的角度与所画方向相差超过 2°，也会给出警告（两边的方向线可能不是沿同一个特征画的）。device 照片上会画出衬底轮廓（橙色）供检查。
4. *Step 3 mark devices*：在 device 照片（或左图）上点击每个 device。表格给出它在托上的位置、所在衬底，以及到衬底左边、下边的 dx、dy；可以在表格中改名、删除错误的点。device 没有高度：它在衬底表面上。
5. 可以再打开另一张 device 照片（另一个衬底或另一部分），已经标出的 device 位置保持不变，方向和点重新开始。*Undo last point*（Ctrl+Z）删除最后点的一个点（没有点对时删除方向线上的点）；*Clear all points* 删除方向线和所有点对。*Add to plate* 把每个 device 加到它所在的样品上（不在任何样品上的 device 不会被添加）。

例子中的 device 照片是 SampleA 中心的显微镜照片。两张照片上都能看到两个特征：中心上方的银胶点（显微镜下是一块黑斑）和电极图形中心的圆孔（紫色圆盘）。方向沿沟道轴线从银胶点（A）画到圆孔（B），同样这两个特征作为点对 **1** 和 **2**。然后在两者之间沟道上的 flake 处点出 D1：x = 1.712，y = 3.090 mm。只有两对点时偏差总是 0 µm；若能看到第三个特征，再加一对点可以检验对应是否正确，并平均点击误差。

精度为托照片的精度（角点，0.1–0.3 mm）加上点对应的误差。

#### Set SN by eye（H 未知时，粗测）

样品高度 H 常常未知或没有测量。表格下方的 *Set SN by eye*：在 SRn = 120°、SRz = 0° 时把样品上表面移到 **相机参考线**（分析器焦平面）上，选择该样品，输入 **此时读到的 SN**，按 **Set SN by eye**。程序由该 SN 和配置中的 SN_f 算出 H（目测，约 ±0.05 mm）；下方一行列出已设置的样品。之后 *Bring target onto the beam* 对该样品的目标保持这个 SN（在 SRn = 120°、SRz = 0° 时准确），初始位置列表中标为 *(by eye)*。在表格中手动输入 H 会取消该设置。这只是粗测：找到样品并用 ZPS / CPS 对焦后，用 Stage & Optics 页的 *Fine tunings by ZPS/CPS* 精确修正 H。

**用哪个 SN。** 若 H 精确已知（例如厚度已知的硅片），SN 可以直接由 H 得出，不必目测：对所选样品，SN 输入框下方一行用红色写出 *If H = … mm of S1 is exact, its SN is … mm (from H and SN_f; used for the start positions). If H is not exact, correct it with Set SN by eye.*（即：若该样品高度精确，SN 应为 …；若不精确，请用 Set SN by eye 修正。SN = SN_f + 托顶面 − 5.0 + H。）初始位置使用 **由 H 推出的 SN**（标为 *(from H)*；在 Stage & Optics 页确认 H 精确后标为 *(exact H)*，该行变为绿色），**除非用 Set SN by eye 设置过 SN**：此时使用目测的 SN（标为 *(by eye)*，该行为绿色：*the SN set by eye … is used*）。

样品画完后，按 **Samples placed → Stage**。若某个样品已用 *Set SN by eye* 设置过，或 SN 框里输入了还没设置的值，程序会先询问：样品上表面到达参考线时的 SN 是否就是这个值？选 *No*（已设置的）或 *Cancel*（未设置的）可留在本页修改。

## Stage & Optics 页：移动到样品

![Stage & Optics 页](images/guide/stage_tab.png)

绿色框列出每个样品和 device 在 **初始取向**（SRn = 120°，SRz = 0°，PIX = PIY = 150 µm）下，使其中心位于光斑上且在分析器焦点处的 **ST / SZ / SN**。例子中 D1 列为 ST = −2.662、SZ = 37.540、SN = 0.000（*plate centre* 是底板中心，作参考）。

1. 输入当前电机位置（绝对值，与控制系统一致）。PIX、PIY 是压电台（上面的初始位置对应压电台居中）。
2. 选择 **Target**，按 **Bring target onto the beam**：按输入的 SN、SRn、SRz 计算 ST、SZ，**压电台回到中心**（PIX = PIY = 150 µm，即使输入框里还是上一个样品扫描时的位置），**SN 不变**（即日常实验的做法）。下方文字说明此时目标沿光束距分析器焦点多远（超过 50 µm 显示为红色：谱会畸变），以及消除该偏离所需的 ΔSN。只有当你判断偏离过大时，才按 **Correct SN**（样品台下方单独的 *Analyzer focus (SN)* 框）：计算把目标放到分析器焦点上的 SN、ST、SZ（见 [Correct SN](#correct-sn把该点放回分析器焦点)）。若某个电机会超出行程，或样品托会碰到聚焦元件或分析器，数值不会改变，并说明原因。**Centre the piezo**（*Bring target onto the beam* 旁边）：样品在 PIX / PIY 扫描中出现在偏离 150 / 150 µm 的位置时，输入该 PIX、PIY（以及在那里聚焦时的元件位置）后按此按钮：程序算出在同样的 SRn、SRz 下（SN 不变）压电台居中时看到它的 ST / SZ 和重新聚焦的元件位置，并填入输入框，与 Rotate sample 页的最后一步相同。图中在 SRn = 120°、SRz = 0° 下把 D1 移到光斑上：SN = 0 不变时它就在分析器焦点上。
3. **聚焦元件**：*Type* 是所用元件（zone plate + OSA 或 capillary）；输入元件位置，按 **Update schematic & optics**。示意图显示光束、分析器焦点、聚焦元件，以及在被照表面上聚焦 **所需的** 位置（图中 capillary 在 60.04，需要 59.6926）。
4. **Fine tunings by ZPS/CPS**（原理：聚焦元件的焦距是一个精确值，所以对焦时的 ZPS / CPS 能同时修正样品高度并把样品拉回分析器焦点）：找到样品并手动聚焦后，选择光束所在的 *Target*，输入此时的样品台位置和聚焦元件位置（ZPS / CPS），按此按钮。程序根据配置文件中的光学参考，由元件位置算出样品表面沿光束的位置，然后：
   - **修正位置和 H。** SRz = 0 时，焦点直接给出 *Target* 的真实位置（与旋转轴无关）：该样品的 Δx、ΔH 和样品托的 Δy（见 [下文](#在-srz-0-用-fine-tunings-by-zpscps-修正绘图误差)；ΔH 精度：ZP 约 ±0.014 mm，capillary 约 ±0.07 mm）；先询问再修正，已经准确时（x、y < 0.001 mm 且 H < 0.002 mm）不提示。SRz 不为 0 时只修正 H：若元件位置与预测相差超过 0.05 mm，程序寻找一个 ΔH，看它能否同时解释 ST、SZ 和聚焦元件的误差（SRz 转动后，H 错误会让 ST 和焦点一起偏）；能（剩余误差都 ≤ 0.03 mm）就询问是否修正，不能则 H 不变，并给出可能原因（托上位置 → 在 SRz 0 用本按钮；SRz 轴或 SN_f → 找线站人员）。
   - **拉回分析器焦点。** 移动 SN（ST 随之补偿，该点始终留在光束上，SZ 不变）把表面拉到分析器焦平面上，聚焦元件回到配置文件中对应分析器焦点的精确位置。电机下方一行给出新的 ST、SZ、SN、ΔSN、ΔST 和元件位置，以及该点在托上的位置。若某个电机会超出行程或样品托会碰到东西，则不移动（也不做任何修正）。
   - **Target's sample H**（按钮上方）显示并设置 *Target* 所在样品的高度（与 Samples 页中的 H 相同；手动输入会取消 *Set SN by eye* 的结果）。下方一行说明 H 的来源：*来自目测 SN*（橙色）、*新样品的默认高度*（红色：很可能从未输入，常常到 fine tuning 时才发现）或 *exact*（绿色）。**H is exact: do not correct it**（默认关闭）：样品高度精确已知时勾选，例如厚度已知的硅片、安装误差在 0.02 mm 以内。此时 fine tuning 保持 H 不变，只修正照片误差：*Target* 取在光束与该高度的样品表面相交处（样品的 Δx、托的 Δy），SN 把这个表面拉到分析器焦点。聚焦元件的读数只与 H 比较（在窗口中显示，超过 3 σ 时提示）；SRz 转动后不做高度检查。
   - **以哪个高度为准。** 可信度：已知的精确 H > ZPS / CPS 聚焦 > 目测 SN。H 只有在你确认后才被当作精确值：当 H 来自目测 SN、是默认值或尚未确认时，勾选 *H is exact*（或在勾选状态下按按钮）会弹出 *Is the sample height exact?*：*Yes, H = … is exact*、*Enter the known H…*，或 *Cancel*（此时取消勾选，什么都不改）。勾选 *H is exact* 时在 H 框里输入的值即视为已知高度。精确 H 取代目测 SN，目测 SN 只作为检查：结果行比较它和精确 H 对应的分析器焦点 SN（相差超过 0.1 mm：检查配置的 SN_f 或安装）。不勾选 *H is exact* 时仍由聚焦修正 H；若 H 仍是默认值或来自目测 SN，确认窗口会提醒：可以选 *No*，输入已知 H，勾选 *H is exact* 后再按一次按钮。
   - **Undo fine tuning** 撤销最近一次 fine tuning（或从目测 SN 改为精确 H 的那一步）：样品位置和高度、plate offset、*Set SN by eye* 的结果以及样品台和聚焦元件的输入框都回到这次之前的状态。再按一次撤销前一次，直到第一次 fine tuning 之前的状态（例如目测 SN 的结果）。

   ![Fine tunings by ZPS/CPS：Target 样品的 H、H is exact、Undo fine tuning](images/guide/fine_tuning_controls.png)

**示意图**（只在按 *Update schematic & optics* 时重画）：

- *Top view*（俯视，光束向上）：从上方看到的样品托及样品（橙色）、光束（红线，× = 表面上的光斑）、分析器前端（蓝色）及其接收锥（浅橙色）和焦点（蓝色 +）、分析器焦平面（紫色虚线）、聚焦元件及其焦点（○）和位置。样品托会碰到的部件显示为红色。
- *Sample plane, front view*（样品平面正视图）：沿光束方向看到的样品托，按 SRn 转动；坐标轴给出在 SRz = 0 时把某点移到光斑上的 ST、SZ。× = 光斑，蓝色 + = 分析器焦点在表面上的投影，紫色 ○ = SRn 轴。鼠标移到图上时，视图下方显示该点对应的 ST、SZ、托上位置 x、y 以及该处的样品。
- *Plate photo on the riser*（视图下方的勾选框，默认关闭；当前样品托没有已点过角的样品托照片时为灰色）：把最近配准的样品托照片（本次运行中的，或随打开的 session 保存的）贴到样品平面视图的 riser 上：整个 riser，或照片拍到的那一部分，按点过的角重新采样。此时样品只画轮廓，照片上可以看到画出的每个样品和 device 在真实样品托上的位置。

  ![样品平面视图：riser 上贴有样品托照片](images/guide/stage_photo_riser.png)

### 在 SRz 0 用 Fine tunings by ZPS/CPS 修正绘图误差

照片（或手画）的精度为 0.1–0.3 mm，所以 device 通常是在离列出位置稍远处找到的。当它在 SRz = 0° 时确实 **位于光斑上并已聚焦**，把它选为 *Target*，输入样品台位置和聚焦元件位置（ZPS / CPS），按 **Fine tunings by ZPS/CPS**。聚焦元件的焦距是精确值，所以元件位置说明了表面沿光束在哪里。窗口要求确认，并给出绘图误差（托上的 Δx、Δy，高度 ΔH）；按 *Yes* 后分两部分修正（然后样品台回到分析器焦点，见上面第 4 步）：

- **Δy（SZ）** 视为 **样品托** 在样品架中插入的高度不同（每次插入高度不一定相同）：整个托一起移动，**所有** 样品的 SZ 改变相同的量。初始位置列表显示 *plate offset*；超过 2.5 mm 时会提醒检查找到的是否是正确的样品。更换样品托时归零。
- **Δx 和 ΔH** 只修正该样品（连同所有 device），其他样品不动。勾选 *H is exact* 时不应用 ΔH（窗口显示 *H … kept*）：只修正 Δx 和 Δy，由光束与已知高度的表面的交点得出。

之后所有预测都使用修正后的位置（随 session 保存），初始位置列表也随之更新。

![D1 的 Fine tunings by ZPS/CPS 确认窗口](images/guide/fine_tuning.png)

例子中 D1 在 ST = −2.4601、SZ = 37.8095、SN = 0（SRn = 120°，SRz = 0°）处找到：它在图上画得偏右 0.20 mm，y 方向偏 0.27 mm（画得偏上 0.27 mm），作为样品托的偏移。SampleA 的 H 仍是默认值 0.525 mm，所以窗口最后提醒：若知道厚度，请输入已知值。Δx 或 ΔH 超过 0.3 mm，或所有样品的 ST 偏移相同，可能说明配置已过时：请告知线站人员。请在 SRz = 0° 时做：此时焦点直接给出 x、y 和 H，与转轴无关；转过 SRz 后，按钮只修正 H（当一个 ΔH 能解释误差时），因为那时 x、y 误差和转轴误差分不开。（这取代了原来的 *Found here* 按钮：它假设样品正好在分析器焦点上，而不是由聚焦元件读出焦点。）

### 防碰撞

俯视图按比例画出分析器前端（MBS A1，距焦点 35 mm）、zone plate 和 OSA（薄板；zone plate 重新聚焦时 OSA 不动）或 capillary，样品托碰到时显示为红色。*Bring target onto the beam*、*Correct SN* 和 Rotate 页会拒绝会发生碰撞的位置。降低 SN 会使表面靠近聚焦元件和分析器：SN 只有下限。样品托平行于焦平面时 ST、SZ 不受限制；SRz 使其倾斜或有突出物（gating plate 的螺丝）时才受限。尺寸为配置中的估计值（OSA、zone plate 或 capillary 前端到焦点的 **工作距离**），只能由线站人员在配置文件中修改（RealSampleCalibration）。请保持安全距离并观察相机。

## Rotate sample 页：转动而不丢失样品

![Rotate sample 页](images/guide/rotate_tab.png)

1. **Current position**：感兴趣的点位于光斑上且已聚焦时的位置及聚焦元件位置（*From Stage tab* 可直接复制）。
2. **Wanted angles**：新的 SRn 和 SRz（布里渊区高对称点的转角请问 agent，见[后文](#为布里渊区高对称点寻找转角)）。
3. **Compute new position**：在压电台居中、**SN 不变** 的情况下给出 ST、SZ，以及重新聚焦所需的元件位置（表格列出 *now*、*new* 和变化量 Δ）。所跟踪的是当前位置下光斑所在的托上那一点（*Point:* 一行：该处是什么及其托坐标 x、y）。文字说明该点距离分析器焦点有多远、在 *downstream*（沿光束更远处）还是 *upstream*，以及按模型计算的当前距离（超过 50 µm 显示为红色：谱会畸变）。只转 SRn 时表面平面不变，转 SRz 时会改变。
4. 只有当该点离焦点过远时，才勾选 **Correct SN**（每次重新计算都会恢复为不勾选；见下一节），可看到把该点放到 **分析器焦点上** 所需的 SN、ST、SZ 和元件位置。若电机行程不允许，则给出最接近的可达位置及其与焦点的距离。
5. **Send to Stage & Optics tab** 采用所显示的结果（勾选时为修正后的结果）；超出行程或样品托会碰到东西时拒绝。
6. **Sample seen off the piezo centre at the new position?** 如果在新位置上，样品在 PIX / PIY 扫描图上找到了，但不在 piezo 中心（150 µm），输入 **看到它时的 PIX 和 PIY** 以及在那里聚焦的聚焦元件位置，按 **Centre the piezo: correct ST / SZ / SN and the optic**。表格给出 piezo 居中时能看到它的 ST / SZ（SN 不变）和聚焦元件位置（转角不变），以及样品沿光束移动了多少；*Send corrected position to Stage & Optics tab* 把它们送到 Stage 页。
7. **Large SRz: sample off the analyzer focus? Pull it back by the optic position**（页面上的第 5 步，折叠在最下面；SRz 超过 ±15° 时计算后会自动展开）。超过 ±15° 时，第 3 步还会用橙色提醒：**铜编带可能拽动样品台**。2026-11-29 实测：从 SRz −25° 起（有一次在 −15°）样品台被拉偏约 0.1 mm，主要沿光束方向；SRz 保持大角度时一直偏着，回到 SRz 0 后大部分恢复。这时 SN 读数不能再说明样品是否在分析器焦点上，但聚焦元件可以（工作距离固定）。输入样品 **在光束上且聚焦** 时的位置（*From Stage tab*，或 *From steps 3 / 4* 后再填实际聚焦的元件位置），按 **Put it on the analyzer focus: correct ST / SN and the optic**。ST 和 SN 一起移动，样品沿光束滑到分析器焦点（SZ、SRn、SRz、PIX、PIY 不变）；聚焦元件回到分析器焦点对应的位置，样品此时应该是聚焦的。这是从聚焦元件位置出发的 **相对移动**，样品台被拉偏或样品高度未知时也成立（只用到配置的光学参考）。如果电机读数加样品高度给出的位置和聚焦元件给出的沿光束相差超过 30 µm，结果中会用橙色标出（样品台被拉偏，或 H 不对）。*Send to Stage & Optics tab* 把结果送到 Stage 页。

**例子。** D1 在 SRn = 120°、SRz = 0° 时位于光斑上（ST = −2.4601，SZ = 37.8095，SN = 0，capillary 59.6926）；目标：SRn = 92°，SRz = −24°。SN 不变时，ST = −6.0561、SZ = 38.9760、capillary 61.7277 能把 D1 放回光斑上，但它在分析器焦点下游 2035 µm（红色：谱会畸变）。勾选 *Correct SN*：ST = −4.6171，SZ = 38.9760，SN = −1.4390，capillary 不变：D1 位于分析器焦点上。在勾选状态下按 *Send to Stage & Optics tab*：

![转动后再次找到 D1](images/guide/rotate_found.png)

此时 Stage 页显示在新角度下 **再次找到** 了 D1：样品平面视图中托转到了 SRn = 92°（相对初始取向转了 28°），光斑（×）落在 D1 上，并与分析器焦点（+）重合；俯视图中托转过了 SRz = −24°。在该页按 *Bring target onto the beam* / *Correct SN* 会得到同样的位置。

**线站上的验证**：在 SRn = 92°、SRz = −24°、SN 保持 0 时，D1 实际在 ST = −6.0479、SZ = 38.9880、capillary 61.74 处找到，与上面 SN 不变的预测相差 8 µm、12 µm 和 0.01：转动不会丢失样品，同时给出聚焦所需的聚焦元件位置。

## Correct SN：把该点放回分析器焦点

![同一次转动后：SN 不变与 Correct SN](images/guide/correct_sn.png)

分析器只收集空间中一个固定点发出的电子，即 **分析器焦点**（蓝色 +；分析器焦平面就是相机上的 "SN = 0" 线）。被测的点必须既在光束上，**又** 在这个点上。

- **ST 和 SZ** 让样品托在垂直于光束的方向上移动：把该点移到光束线上。该点此时在光束上的哪个位置，取决于 **SN**；SN 沿托的法线方向移动样品托（与光束成 45°）。
- **SRn** 绕托自身的法线转动：表面留在原平面内，只要 ST、SZ 跟着修正，该点就仍在分析器焦点上。
- **SRz** 绕一根竖直轴转动，而这根轴不经过样品表面（按当前配置，它位于凸台顶面后方约 2.6 mm）。ST、SZ 跟着修正而 **SN 不变** 时，该点仍在光束上，但会 **沿着** 光束滑离分析器焦点。聚焦元件会重新聚焦到该点上，所以光斑仍然很小；但电子来自分析器焦点以外的点：能量和角度标尺会畸变，强度也会下降。超过 50 µm 时程序以红色显示。
- **Correct SN** 移动 SN（ST 随之补偿，因为 SN 不沿光束方向），把该点放回分析器焦点 **上**。聚焦元件随之回到聚焦于分析器焦点的位置。

例子中（左：SN 不变，右：Correct SN，均为 SRn = 92°、SRz = −24°），SN 不变时 D1 上的光斑在分析器焦点下游 2.0 mm；SN = −1.439、ST = −4.617 把它放回焦点，capillary 与转动前一样为 59.6926。

默认保持 SN 不变，一是因为样品台平时就这样操作（表面留在相机的线上，聚焦元件重新聚焦），二是因为 *Correct SN* 是绝对计算：它依赖配置中的 SN_f 和转轴参数。距离显示为红色时再使用它，并观察相机：SN 降低会使表面靠近聚焦元件和分析器（会碰撞的移动会被拒绝）。在 Stage 页中 *Correct SN* 是单独框中的一个按钮（针对所选目标和输入的角度），在 Rotate 页中是一个勾选框。

## Quick sample rotation：无需准备直接转动样品

![Quick sample rotation 页](images/guide/quick_rotation_tab.png)

用于 **没有做任何准备** 就在光斑上找到的样品：没有照片，Samples 页里也没有画样品。只需输入样品台位置和样品聚焦时的聚焦元件位置（ZPS / CPS）。

**原理。** zone plate / capillary 的工作距离不变，所以聚焦时的聚焦元件位置说明了样品表面沿光束在哪里。利用 **当前配置** 的光学参考和样品台模型，就能求出样品在托上的位置（x、y）和高度 H，再绕这一点计算转动。本页不使用其他页的任何内容（没有样品，没有 *Fine tunings by ZPS/CPS* 修正），也不会改变其他页。说明文字下方一行给出所用的配置、样品托和光学参考。

1. **Current position**：样品在光斑上且聚焦时的 ST、SZ、SN、SRn、SRz、PIX、PIY，以及聚焦元件位置。
2. **Wanted angles**，然后按 **Locate the sample and compute the new position**。
3. 结果：样品在托上的位置（x、y、H，由聚焦位置估算）；**SN 不变** 时新的 ST / SZ 和重新聚焦的聚焦元件位置；此时样品距分析器焦点多远（超过 50 µm 为红色）；勾选 **Correct SN** 时，把它放到分析器焦点上的 SN、ST、SZ 和聚焦元件位置。超出行程或样品托会碰到东西时用红色标出。
4. **Sample seen off the piezo centre**，与 Rotate sample 页相同（没有 *Send* 按钮：本页独立）。

**把找到的样品保存为样品配置。** 找到样品后（第 1 步已填好：在光斑上、已聚焦），按第 1 步下面的 **Save as sample configuration…**，输入样品名称，程序保存一个样品配置（session 文件，与 *Save* 相同）：这个样品在托上的位置 x、y 和高度 H 由聚焦时的聚焦元件位置得到（与第 3 步相同的估计），电机位置取第 1 步的值。托上已经有样品时，会问是加到这些样品里，还是只包含这个样品的新配置。之后新 session 就是当前使用的：窗口切到 **Stage && Optics**，并选中该样品为目标，*Rotate sample*、*Fine tunings by ZPS/CPS* 和防碰撞都像在准备好的托上一样工作（与 ANTARES-srv 的 Beamtime Assistant 在 *Read the motors now* 之后的做法相同）。它的 x、y、H 是本页的估计值：样品居中后用 *Found here* 修正。

SRz 超过 ±15° 时，结果中同样会提醒铜编带可能拽动样品台（见 Rotate sample 页第 7 条）。本页本来就是用聚焦元件来定位样品：在第 1 步输入聚焦时找到样品的位置和聚焦元件位置，第 2 步填相同的角度，勾选 *Correct SN* 即可把它拉回分析器焦点。

**例子：Cav，2026-11-14**（配置 2026-11-14 17:37:43 capillary，gating plate）。graphene 样品 Cav 在 SRn = 120°、SRz = 0° 时于 ST = −4.30、SZ = 36.35、SN = −0.05、capillary CPS 61.38 处找到；需要转到 SRz = −26.9°，把 K 点移到狭缝中心。仅凭 CPS，本页给出 Cav 在托上 x = 2.779、y = 4.666 mm，H = 0.840 mm。SN 不变时样品会在分析器焦点下游 2.7 mm（红色），capillary 重新聚焦到 64.21；勾选 *Correct SN*：ST = −5.3615，SZ = 36.35，SN = −1.9613，capillary 61.51（回到分析器焦点）。第 4 步中，若样品在 PIX = 127 µm（偏 23 µm）处看到，piezo 居中时 ST 为 −5.3924。

**估算的精度。** 光学参考的误差 δ 会使该点沿光束移动 δ。对于 Cav，其高度由相机参考线上的 SN 得到更准确的值（H = 0.748），完整预测（Stage & Optics / Rotate 页）为 ST = −5.238、SN = −2.002，实际在 27 µm 以内找到了 Cav（见下一节）；快速估算与之相差 0.12 mm，仍在一张 300 × 300 µm 的 SPEM 扫描图之内。到新位置后在相机 / 谱上确认样品，并用第 4 步把它居中。

## 精度：线站上的实测

使用 2026 年 11 月标定得到的配置测量（线站报告）。位置读数精度 ±0.02 mm；偏差在 SPEM 扫描图（300 × 300 µm，步长 10 µm）上测得。

| 测试 | 转动 | 样品台移动 | 预测误差 | 聚焦 |
|---|---|---|---|---|
| device D1（gating plate），2026-11-14 | SRn 120 → 150，SRz 0 → −10，SN 修正 | ST 0.15 mm，SZ 0.09 mm，SN 0.15 mm | **22 µm** | capillary 不变（61.51），谱相同 |
| 样品 Cav（graphene），2026-11-14 | SRz 0 → −26.9，SN 修正 | ST 0.94 mm，SN 1.95 mm | **27 µm** | capillary 不变（61.38），谱相同 |
| 标定检验点，2026-11-14 | SRn 100、SRn 100 / SRz −5（测量前预测） | – | ≤ **34 µm** | CPS 预测 61.764，实测 61.76 |
| Cav 用 zone plate，2026-11-15 | SRn 140 / SRz −15，SN 不变 | – | – | ZPS 预测 54.30，实测 **54.33** |
| SampleA / D1（本指南），2026-10-24 | SRn 120 → 92，SRz 0 → −24，SN 不变 | ST 3.6 mm，SZ 1.2 mm | **8 µm / 12 µm**（ST / SZ） | capillary 预测 61.73，实测 61.74 |

也就是说，找到并修正（*Fine tunings by ZPS/CPS*）第一个样品后，转动后样品仍在 **50 µm 以内**——在同一张 SPEM 扫描图上——而聚焦元件位置（或 SN 修正）让它保持 **聚焦**，即使是 25° 的 SRz 转动（否则该点会沿光束滑动 2–3 mm）。仅凭照片，第一个样品可在 0.1–0.3 mm 内找到（2026-11-14 的 D1：在一张模糊照片上 x、y 各偏 0.10 mm）。预测的好坏取决于配置：如果 *Fine tunings by ZPS/CPS* 使某个样品移动超过 0.3 mm，或几个样品移动相同的量，请告知线站人员。

## 为布里渊区高对称点寻找转角

对二维六角晶体，*"SRn 和 SRz 要转多少，才能让 K 点位于狭缝中心、狭缝沿 Γ–K、且 deflector 接近 0？"* 这个问题由 **agent** 回答（工具 `align_bz_angles` 和 `align_bz_point_to`；程序界面中没有对应窗口）。告诉它在 ARPES viewer 中 map 的 contour 上读到的内容（θ = deflector 角，contour 的 x；φ = 沿狭缝的角度，contour 的 y）：这张 map 的 SRn / SRz 和光子能量、**Γ** 和 **一个 K 或 M 点** 的角度、面内晶格常数 a、目标点和狭缝方向，以及新测量的光子能量。然后把得到的 SRn / SRz 填入 *Wanted angles*。

当 deflector 为 0 时该点距狭缝中心 |θ| ≤ 5°、|φ| ≤ 5°，狭缝与目标方向偏差在 2° 以内，且 SRn 在 60 … 180°、SRz 在 −25 … +10° 之内，即为 *可达*（优先 SRz ≤ 0：光更接近样品法线、光斑更小）。

### 达不到时

样品台 **没有 tilt 轴**。因此当某点位于狭缝中心且 deflector 为 0 时，狭缝总是沿 Γ 到该点的方向（对 K 点即 Γ–K）。要让狭缝 *垂直* 于这一方向（K–M、M–K），deflector 需要转到该点的出射角（95 eV 时为 15–20°），分析器难以做好。**径向替代方案**：K 点在中心、狭缝沿 Γ–K；此时 deflector 方向正好沿 K–M，做一个小范围的 **deflector map**（|θ| ≤ 5°）即可得到穿过 K 点的 K–M 切面，畸变很小。

当出射角超出 SRz 范围时，提高光子能量可能使该点可达：

- ANTARES：**capillary** 可用 30–180 eV；**zone plate 只能用 95 eV**。用 zone plate 时改变光子能量意味着换成 capillary（重新对光、使用 capillary 的配置）。
- 若受 SRn 限制，重新 mount 时需要 **把样品在托上转一个角度**。
- 若都不行，需要重新 mount 样品，或选择另一个等价点。

| 例子（E_F，功函数 4.5 eV） | K 点在 30 / 95 / 180 eV 的出射角 | K 点、狭缝沿 Γ–K |
|---|---|---|
| WSe2，a = 3.282 Å，Γ–K = 1.28 Å⁻¹ | 29.6° / 15.2° / 10.8° | 95 eV 可达，SRz ≈ −15° |
| graphene，a = 2.46 Å，Γ–K = 1.70 Å⁻¹ | 41.2° / 20.4° / 14.5° | 95 eV：SRz ≈ −20°；30 eV 不可达（需约 61 eV 以上） |

样品台与 ARPES viewer contour 之间的符号已经验证过一次（deflector 符号，2026-09）；第一次做新类型的测量时，请确认该点出现在 agent 给出的位置。

## Session、样品托与配置

- **New / Open… / Save**（工具栏）：一个 session 保存样品托、样品和 device（包括修正）以及电机位置，存为一个 JSON 文件。第一次 *Save* 时会询问文件名。文件以安全方式写入：如果保存失败（磁盘满、无权限），原文件保持不变，并提示原因。
- **随 session 保存的照片。** 每次保存（包括 *Save as sample configuration…*）都会把本次运行中用过的样品托照片（连同点过的角和点）以及 device 照片保存到 session 文件旁边的文件夹 `<文件名>_photos`（例如 `flake.json` 对应 `flake_photos`）。*Open…*（或启动时打开该文件）会把这些照片放回各照片窗口的 *recent photos…* 列表，即使程序已经关闭过：可以继续从这些照片添加样品或 device，不用再找照片文件、也不用重新点角，样品托照片也可以在 Stage & Optics 中贴到 riser 上。状态栏会显示恢复了几张照片。session 文件按照片在该文件夹中的位置记录它们，所以**移动或复制时请把文件和它的文件夹一起移动**（换文件夹、换电脑），照片仍然能找到。之后被修改或缺失的照片会被跳过（状态栏会说明是哪一张）。重新采样到 riser 上的样品托照片还会保存在 session 文件**内部**：即使照片文件夹已经不在，riser 上仍能显示这张照片。Beamtime Assistant（ANTARES-srv）打开该 session 时读取同样的照片。由 QuickAlignment 保存的文件夹在最后一次保存后保留 **两周**，之后在同一文件夹中保存或打开 session 时被删除；再次保存 session 可以延长保留时间（Beamtime Assistant 保存的文件夹不会被删除）。
- **Change plate…**：更换样品托；样品保留，位置不合适的会被标出。
- **Configuration…**：只读查看当前使用的配置（样品台常数、样品托倾斜和光学参考），由线站人员制作。可以为本次 session 选择较早的配置。在 *Motor limits* 中可以手动修改 ST、SZ、SN、SRn、SRz 的运动极限（最小 / 最大值，*Defaults* 恢复默认值）；*Apply limits* 将其用于输入框、超出行程和防碰撞检查，并保存到 `configs/motor_limits.json`，以后启动时继续使用。

![配置窗口](images/guide/configuration_dialog.png)

## 一次典型的机时流程

1. 启动 QuickAlignment，确认样品托和聚焦元件。
2. 在 mount 照片上标出样品（*From photo…*），在显微镜照片上定位 device（第 2 页），或者手画；也可以打开机时前准备好的 session。按 *Samples placed → Stage*。（没时间？先在光斑上找到样品，再用 *Quick sample rotation* 页。）
3. 用列出的 ST / SZ / SN（SRn = 120°，SRz = 0°）移到第一个样品或 device，用光斑找到它（相机、光电子 map）。
4. *Fine tunings by ZPS/CPS*：修正它的位置，其他样品随之也会更准。
5. 在 SRn = 120°、SRz = 0° 测一张 map；在 ARPES viewer 中读出 Γ 和一个 K / M 点。
6. 请 agent 给出布里渊区点的转角 → 填入 *Wanted angles* → *Compute new position*（若该点距分析器焦点超过 50 µm，勾选 *Correct SN*）→ *Send to Stage & Optics tab*。如果之后在扫描图上看到样品不在 piezo 中心，用 Rotate 页的第 6 步把它居中。
7. 保存 session。

## 提示信息与处理方法

| 提示 | 含义 / 处理 |
|---|---|
| *Out of range: ST = … (range …)* | 在这些角度下达不到该点；换角度或使用修正后的方案；若样品台实际行程更大，在 *Configuration… → Motor limits* 中设置 |
| *Collision: the plate would touch …* | 在该位置样品托（或样品、螺丝）会撞到聚焦元件或分析器；数值不变：换一个位置，或把聚焦元件退后 |
| *… in the analyzer acceptance cone: it would shadow the electrons* | 聚焦元件挡在电子飞向分析器的路径上；把它移开 |
| *… µm from the analyzer focus*（红色） | 转 SRz 后该点离开了焦平面：勾选 *Correct SN* |
| *Correct the plate / sample position and height?* | *Fine tunings by ZPS/CPS*：核对位置和 device；按 *Yes* 把样品托移动 Δy（所有样品），把该样品移动 Δx、ΔH |
| *Fine tunings by ZPS/CPS* 移动样品超过 0.3 mm | 绘图有误，或配置已过时（电机重新回零）：请联系线站人员 |
| *The beam misses the plate* | ST / SZ 没有把光打到托上 |
| *Check the input: Γ–K on the map is …* | 晶格常数、点或光子能量与 map 不符 |
| *An unexpected error occurred* | 程序继续运行；检查最近一次结果，保存 session，并把详细信息发给线站人员 |
