# RealSampleCalibration 线站人员指南

ANTARES 线站（SOLEIL）· 用 RealSampleCalibration 标定样品台模型，以及程序的维护

## 目录

1. [线站人员的职责](#线站人员的职责)
2. [样品台模型及其常数](#样品台模型及其常数)
3. [何时需要重新标定](#何时需要重新标定)
4. [启动 RealSampleCalibration](#启动-realsamplecalibration)
5. [仅光学（常见情况）](#仅光学常见情况)
6. [光学 + 电机（完整标定）](#光学--电机完整标定)
7. [测试点：检查与修正](#测试点检查与修正)
8. [保存，以及 QuickAlignment 如何使用该文件](#保存以及-quickalignment-如何使用该文件)
9. [2026 年 11 月标定的结论](#2026-年-11-月标定的结论)
10. [程序维护](#程序维护)
11. [故障排查](#故障排查)

---

## 线站人员的职责

用户只 *读取* 样品台标定：QuickAlignment 载入所选聚焦元件的最新 **配置文件**，无法修改它。配置由线站人员用独立程序 **RealSampleCalibration** 生成，保存在 `configs/` 中：

```
configs/calibration_YYYY-MM-DD_HHMMSS_<optic>.json      optic: zone_plate 或 capillary
```

每次标定生成一个新文件，从不覆盖。用户剩下的误差（主要是在托上画样品的误差）由 Stage & Optics 页中的 *Fine tunings by ZPS/CPS* 修正。

## 样品台模型及其常数

从下到上：ST / SN / SZ 平移 → SRz → SRn → PIX / PIY 压电台 → 样品托。俯视：光沿 +y，分析器焦平面成 45°，ST 沿焦平面，SN 垂直于焦平面。

| 常数 | 含义 | 由哪组测量确定 |
|---|---|---|
| ST0, SZ0 | 使托中心位于光斑上的 ST / SZ（SRn 120°，SRz 0°） | 第 1 组 |
| SN_f | 使标准托凸台表面（5.0 mm）位于分析器焦平面的 SN | 第 1 组 |
| SRn 轴 x, y | SRn 转轴在托上的位置 | 转动 SRn 的一组 |
| SRz 偏移 ST, SN | SRz 轴相对托表面中线的偏移 | 转动 SRz 的一组 |
| 光学参考 | 使焦点位于分析器焦点的聚焦元件位置 | 各组中记录的元件位置 |
| 样品托倾斜 u、v | 样品托在托座里的倾斜：表面沿 +x / +y 每 mm 朝分析器升高 sin(倾角)；随 SRn 和压电台转动；0 = 平放 | 单独测量（见下）；样品台的属性：最新的值用于所有配置；不拟合 |

SRn = 120°（托竖直、tab 朝上）为机械参考；标定时 PIX = PIY = 150 µm。聚焦元件被建模为沿光束移动的焦点：ST、SZ、SRn 不改变表面平面，不需要移动元件；SN、SRz 和样品高度会改变（沿 SN 移动 1 mm，光斑沿光束移动 √2 mm）。

### 样品托在托座里的倾斜

样品托在托座里不一定是平的。倾斜（`stage_config` 中的 `plate_tilt_u`、`plate_tilt_v`，单位为度）是样品托的固定倾斜：
它随 SRn 和压电台转动，绕标准托座顶面上的样品托中心转动，因此 ST0、SZ0、SN_f 的含义不变。QuickAlignment 据此按倾斜的
样品托计算位置、由高度求 SN（在样品的 x、y 处）以及布里渊区工具的初始法线。倾斜是样品台的属性，与聚焦元件无关：
QuickAlignment 和 RealSampleCalibration 读取**所有**配置（capillary 和 zone plate，包括较早的配置）时，都使用最新一份记录了
倾斜的文件中的倾斜（*Configuration…* 中注明来源）；RealSampleCalibration 用这个倾斜拟合其他常数，并把它写入新文件。

- **测量**：在 SRn 120°、SRz 0° 下，在样品托上相距较远、已知为平面的标记上（2026-11-27：gating plate 上的金线 S），
  分别沿 x 和沿 y 测：两点相距 Δy 时，使表面位于分析器焦点的 SN（或换算为高度的 zone plate 焦点）给出
  `plate_tilt_v = asin((SN(+y) − SN) / Δy)`，沿 x 同理得到 `plate_tilt_u`。在其他 SRn（如 90 / 150°）检查应得到相同的
  倾斜：样品托倾斜随 SRn 转动，SRn 轴的误差则不会。
- **输入**：和防碰撞实体模型一样，修改最新配置的副本（`"stage_config"`：`"plate_tilt_u"`、`"plate_tilt_v"`），需要时重新
  拟合，另存为新文件：此后它用于两种聚焦元件的所有配置。要恢复为平放，保存一份倾斜为 0 的文件（没有该项的文件，如
  2026-11-27 之前的文件，不算记录了倾斜，读取时使用最新的倾斜）。
- **只对应一次安装**：样品托取出再装回后要重新测量（或设为 0，依靠 *Fine tunings by ZPS/CPS*）。

## 何时需要重新标定

| 情况 | 模式 |
|---|---|
| capillary 或 zone plate 重新准直（光打在托上的位置变了，焦点移动） | **仅光学** |
| 电机重新回零 / 复位、样品台维护、更换样品座 | **光学 + 电机** |
| 首次使用，或该元件还没有配置 | **光学 + 电机** |
| 用户 *Fine tunings by ZPS/CPS* 的修正超过约 0.3 mm，且多个样品偏移相同 | 先用仅光学检查；残差仍大则做完整标定 |

## 启动 RealSampleCalibration

双击 **`RealSampleCalibration.py`**（Windows：`RealSampleCalibration.pyw`）。第一个问题是重新标定了什么：

![启动时选择模式](images/guide/ic_mode.png)

只有已存在配置时才提供 *仅光学*（机械参数取自该配置）。

两种模式下都先输入 **参考特征**：一个能用光斑找到的小而清晰的特征（参考样品的角、标记），靠近托中心，以便转动时仍可到达。输入它在托上的坐标 x、y（mm，从底板中心量起，正视、tab 朝上）和高出托面的高度 H，并选择 **聚焦元件**。如果参考特征是 QuickAlignment session 中的某个样品或器件，请改用 **Load from session…**：选择 session 文件和样品/器件，托的类型、x、y、H 会直接从中读入，无需手动输入（把 4.608 误输成 4.068 会使所有预期 SZ 偏 0.54 mm；窗口会显示数值来源，以及之后是否被手动修改过）。**Show front / side view** 画出托和该特征，并列出用当前配置时各组应在何处找到它（检查电机行程）：

![参考特征的正视图和侧视图](images/guide/ic_feature.png)

**每组都使用同一个特征**。

## 仅光学（常见情况）

![光学重新标定](images/guide/ic_optics.png)

拟合：ST0、SZ0 和光学参考。保留所选元件最新配置中的：SN_f、SRn 轴和 SRz 轴偏移。每组按平常运行样品台的方式测量：

1. 设定该组的 SRn 和 SRz；PIX = PIY = 150 µm。
2. **SN 保持不变**（不需要位于分析器焦点）。
3. 用 ST / SZ 把特征移到光斑上。
4. 在特征上重新聚焦。
5. 记下 ST、SZ、SN 和元件位置。

第 1 组（SRn 120°、SRz 0°）就够了。建议测第 2–3 组（转动 SRn 和 SRz），用来检查保留的转轴。如果它们的残差仍高于约 0.05 mm，说明机械已变化：重新启动程序并选择 *光学 + 电机*。

## 光学 + 电机（完整标定）

拟合全部 7 个常数和光学参考。每组都把特征放到 **分析器焦点** 处。

| 组 | SRn | SRz | 用途 |
|---|---|---|---|
| 1 | 120 | 0 | ST0、SZ0、SN_f、光学参考 |
| 2 | 140 | 0 | SRn 轴 |
| 3 | 120 | −10 | SRz 轴 |
| 4 | 100 | 0 | 检查（建议） |
| 5 | 120 | +10 | 检查（建议） |

**至少 3 组**（每组给出 ST、SZ、SN）；**建议 5 组**，这样错误的测量会在残差中显现。转角越大，转轴越精确（|SRn − 120| ≥ 20°，|SRz| 在几何允许范围内 ≥ 10°）。未测的组取消勾选；*Add set* 可添加其他角度的一组。

每组：

1. 设定 SRn 和 SRz；PIX = PIY = 150 µm。
2. 用 ST / SZ 把特征移到光斑上（扫过特征，取边缘或特征的中心）。
3. 用 SN 把它移到分析器焦点。
4. 重复 2–3 直到稳定；记下 ST、SZ、SN。
5. 在特征上优化聚焦并记下元件位置：至少在第 1 组，最好每组都记（+ 表示元件向样品移动）。

按 **Compute**：

![拟合结果](images/guide/ic_window.png)

- **拟合常数**，附 1σ 不确定度、最新配置中的值和变化量。
- 每组的 **残差**（模型 − 测量，mm），包括 ST、SZ、SN 和元件位置。5 组时应 ≲ 0.01–0.02 mm。单个残差大通常说明该组测在了别的点或没有聚焦：重测或取消勾选。
- 警告：*Not enough data*（哪些常数无法由现有各组确定）、*minimum data set*（无法发现错误）、残差高于 0.05 mm、未输入元件位置（光学参考未标定）。
- 对不可能的数值（输入错误、NaN）拟合时会报告问题，而不会保存。

## 测试点：检查与修正

*Compute* 之后，**Test points** 页预测未用于拟合的转角（SRn ± 30°、SRz ± 15°、SRn 与 SRz 组合）下，配置认为特征所在的 ST、SZ、SN 和元件位置：

![测试点](images/guide/ic_tests.png)

每个测试点：

1. 移到预测的 SRn、SRz、ST、SZ、SN 和元件位置。
2. 如果特征在 **0.05 mm 以内** 位于光斑上并已聚焦，勾选 **Found**。
3. 否则：保持 SRn、SRz 和 SN，用 ST / SZ 把特征移到光斑上，聚焦，并输入 **实际的 ST、SZ 和元件位置**（元件可选）。红色的预测超出了某个电机的行程：修改该测试点的角度（会重新预测）。

**Correct the configuration with the test results → new test points** 把实际位置加入拟合（Found 的点只起确认作用），重新拟合全部常数，并预测新一轮测试点。已回答的轮次保留在表中（只读）并显示偏差。重复直到某一轮所有测试点都 Found，或偏差足够小；始终是离群值的那一组很可能测错了：取消勾选并重新修正。

## 保存，以及 QuickAlignment 如何使用该文件

添加注释（日期、原因、测量内容），按 **Save as new configuration**。文件以原子方式写入（写入失败不会留下不完整的文件），包含常数、光学参考、各组测量、测试点及其残差，以备查阅。

- QuickAlignment 每次启动时载入 **用户所选元件的最新文件**。zone plate 的配置不会取代 capillary 的配置，反之亦然。
- 如果该元件没有文件，则使用最新文件的样品台常数，并显示元件位置未标定。
- `configs/` 中损坏或无关的文件会被跳过。要撤回一个错误的配置，请把文件移出 `configs/`（不要修改文件）。
- 用户可以在 *Configuration…*（只读）中为自己的 session 选择较早的配置。
- ST、SZ、SN、SRn、SRz 的运动极限可在 *Configuration…* → *Motor limits* 中修改，保存在 `configs/motor_limits.json`（删除该文件即恢复内置极限）。

### 防碰撞实体模型

分析器前端、zone plate 与 OSA、capillary 用简单实体表示（见 QuickAlignment/README.md 的 *Anti-collision*）。zone plate / OSA 的尺寸是 **占位值**（capillary 的工作距离 7.4 mm 为厂家给出的值）：请测量（各前端到焦点的距离、宽度、厚度；OSA 还需对应的 OSA_S 位置），写入配置文件的 `"collision"` 项（修改副本后另存为新文件）。RealSampleCalibration 会沿用同一元件上一份配置中的实体模型。

## 2026 年 11 月标定的结论

报告：`docs/reports/`（2026-11-14 capillary，2026-11-15 zone plate / SRz 轴）。

- **好的配置给用户带来什么。** 2026-11-14 标定之后，转动预测误差为 22 µm（device，SRn 120 → 150 / SRz −10）和 27 µm（Cav，SRz −26.9，SN 修正），由 SPEM 扫描图验证，capillary 保持同一 CPS：样品仍在同一张 300 × 300 µm 扫描图上并保持聚焦。测量前预测的检验点误差在 34 µm 以内。
- **拟合权重。** 位置读数 ±0.02 mm，聚焦位置 capillary 为 ±0.10 mm，zone plate 为 ±0.02 mm（`realsample/fit.py` 中的 `measurement_sigmas`）。
- **SRz 轴垂直于光束方向的位置只能从聚焦看出。** 它对 ST 只有二阶影响，ST / SZ 读数定不出来，capillary 的聚焦也不够精确：2026-11-15 用 zone plate 做了 SRz −5 … −20 的系列（SN 不变，记录 ZPS），发现它偏了 0.97 mm。尽量用 zone plate 测 SRz 组，并覆盖实际要用的 SRz 范围（到 −20 / −25）。
- **SN_f** 是在相机参考线上目测的；2026-11-14 表面在 SN −0.3 而不是 0 时聚焦。请用已知厚度的样品测一次。
- **另一种样品托。** 用 gating plate 做的配置也用于标准托，反之亦然：2026-11-19 发现 gating plate 在样品座中的高度与标准托相同（误差 0.08 mm 以内）。
- **样品托倾斜（2026-11-27，zone plate，gating plate）。** 发现样品托在托座里有倾斜：沿 x −0.263°，沿 y +1.595°，由 SRn 120 下金线 S 的聚焦得到（只用金线、覆盖 SRn 90 / 120 / 150 的拟合给出 −0.10 / +1.53 ± 0.14°，一致）。加入倾斜后，当天的联合拟合使位置误差在 6 µm 以内、ZPS 在 0.014 以内（配置 `calibration_2026-11-27_215418_zone_plate.json`；2026-11-17 … 11-20 未考虑倾斜的 zone plate 配置已移到 `configs/archive/`）。SN_f 沿用 2026-11-20 的值，未在这次安装下检查。
- **读数与模型矛盾时**，列出不符之处，逐一用全部数据检验可能的原因，而不是放开更多常数去吸收它们（SRz 轴误差就是这样找到的）。

## 程序维护

**安装**（Python ≥ 3.9）：`pip install -r requirements.txt`（PyQt5 或 PySide6、numpy、matplotlib；测试需要 pytest）。用 `QuickAlignment/QuickAlignment.py` / `RealSampleCalibration/RealSampleCalibration.py` 启动（Windows 下 `.pyw` 不弹出控制台）。

**测试**：在仓库根目录运行 `python -m pytest`（约 230 个测试，约 1 分钟；Qt 在后台运行）。测试覆盖样品台模型、转动、标定拟合、文件读取和主窗口。

**可能需要修改的限值**（各在一处）：

| 内容 | 位置 |
|---|---|
| ST、SN、SZ 电机行程（输入框和警告） | `src/quickalignment/core/motors.py` 中的 `MOTOR_SPECS` |
| 可用 SRn / SRz、deflector 限值、允许偏差、光子能量范围、zone plate 能量、功函数 | `src/quickalignment/alignment/bz_target.py` 开头的常数 |
| 分析器狭缝方向以及狭缝 / deflector 角的符号 | `src/quickalignment/alignment/rotation.py` 中的 `AnalyzerGeometry` |
| 样品托图形（标准托、门电压托） | `src/quickalignment/core/geometry.py` |

**稳定性**：程序中出现意外错误时会在对话框中显示（含详细信息），程序继续运行，已输入的位置不会丢失；请收集这些详细信息。session 和配置以原子方式写入；无法读取的 session 会给出提示而不是崩溃；表格中不合理的输入（nan、inf、文字）会被拒绝。

**指南**：截图由 `python devtools/guide_screenshots.py` 生成，PDF 由 `python devtools/build_guides.py` 生成（需要 pandoc 和带 Chromium 的 Playwright）。源文件：`QuickAlignment/docs/USER_GUIDE_*.md`、`RealSampleCalibration/docs/STAFF_GUIDE_*.md`。

## 故障排查

| 现象 | 可能原因 / 处理 |
|---|---|
| 所有样品都偏移相同的量 | ST0 / SZ0 变了（元件重新准直）：*仅光学* |
| 偏移随转角变化 | 转轴变了（电机重新回零）：*光学 + 电机* |
| *仅光学* 第 2–3 组残差高于 0.05 mm | 机械已变化：*光学 + 电机* |
| 某一组残差很大 | 点不对、未聚焦或输入错误：重测或取消勾选 |
| *Not enough data: …* | 所列常数需要一组转动了 SRn 和 / 或 SRz 的测量 |
| 某组需要 SN 低于防碰撞下限 | 特征太低；改用更高样品上的特征 |
| QuickAlignment 显示 *default* 配置 | `configs/` 中没有任何可读的配置文件 |
