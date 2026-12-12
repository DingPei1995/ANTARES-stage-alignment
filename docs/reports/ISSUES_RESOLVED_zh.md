# 已经解决的问题（截至 2026-12-12）

英文版：[`ISSUES_RESOLVED_en.md`](ISSUES_RESOLVED_en.md)

从 `docs/reports/` 里所有报告和备忘录中整理出来。每一条写明：问题最早出现在哪份文件，后来怎么解决，现在的状态。
还没解决的问题见 [`ISSUES_OPEN_zh.md`](ISSUES_OPEN_zh.md)。一个问题解决以后，从那边移到这里，并注明日期和依据。

文件名缩写：
- **R11-14**：`2026-11-14_capillary_real_sample_calibration_en.pdf`
- **R11-15**：`2026-11-15_zone_plate_calibration_srz_axis_en.pdf`
- **R11-17**：`2026-11-17_zp_capillary_geometry_en.pdf`
- **M11-20**：`2026-11-20_cav_zp_memo_zh.md`（英文版 `2026-11-20_cav_zp_memo_en.md`）
- **T11-20**：`2026-11-20_retest_zps_vs_srz_todo_en.md`
- **R11-29**：`2026-11-29_srz_sn_drift_report_en.md`
- **C11-29**：`2026-11-29_capillary_memo_zh.md`（英文版 `2026-11-29_capillary_memo_en.md`）
- **P11-29**：`2026-11-29_photo_registration_memo_zh.md`（英文版 `2026-11-29_photo_registration_memo_en.md`）
- **M12-12**：`2026-12-12_photo_modes_memo_zh.md`（英文版 `2026-12-12_photo_modes_memo_en.md`）
- **E12-12**：`2026-12-12_riser_edges_memo_zh.md`（英文版 `2026-12-12_riser_edges_memo_en.md`）
- config 的说明在 `configs/calibration_*.json` 的 `comment` 字段里，没有单独的报告（11-27 的报告文件不在仓库里，见 ISSUES_OPEN）。

## 样品台机械参数（旋转轴、SN、ZPS）

| # | 问题 | 来源 | 怎么解决的 | 解决于 |
|---|---|---|---|---|
| 1 | 2026-10-24 的配置把样品放偏了 ST 0.97 mm、SZ 0.39 mm，capillary 离焦 2.2 CPS | R11-14 §1 | 在真实样品上重新做完整标定，5 组数据残差 ≤ 0.016 mm | 11-14 |
| 2 | SN_f 从来没有测过（10 月用的是假设值 −0.525） | R11-14 §6 | 第一次实测：样品表面在 SN −0.30 时处在分析器焦点上 | 11-14（之后的复查见 ISSUES_OPEN #4） |
| 3 | 标定程序把 "SN 不动" 的组当成在分析器焦点上来拟合（SRz −10 那组离焦点 0.6 mm，拟合出错） | R11-14 §3、§7 | 加了 `sn_kept` 参数，这类组按 ST、SZ、CPS 方程进入拟合 | 11-14 |
| 4 | 标定用的 Si 衬底按 0.525 mm 算，实际是 0.500 mm | R11-14 §8 | 重新拟合，只有 SN_f 和 SRz offset_n 变了 0.025 mm | 11-14 |
| 5 | PIY 方向在模型里是反的 | R11-14 §8 | 在线确认后改了 `StageModel._piezo` | 11-14 |
| 6 | PIX 方向没有检查过 | R11-14 §8、§10 | 在线确认和模型一致，不用改代码 | 11-15（R11-15 §3） |
| 7 | SRz 轴横向偏了 0.97 mm（capillary 的 CPS 分辨不出这个方向） | R11-15 §5 | 用 ZP 焦点重新定 SRz 轴；之后 11-20、11-27、11-29 又细化了几次，11-29 结果为 offset_t −0.2825 ± 0.027、offset_n +2.2529 ± 0.025，和 11-27 在 1σ 以内一致 | 11-15 起，11-29 最终 |
| 8 | ZPS 和焦点位移的比例看起来是 1.015 / 0.95–0.97 | R11-15 §4 | 其实是把 anchor 焦点当成 53.75 造成的零点误差；改正后是 1:1 | 11-20（M11-20 §3.1） |
| 9 | anchor 焦点：笔记写 53.75，slide 反推出 53.717 ± 0.008 | M11-20 §7.2 | 11-20 的 config 用 53.717；11-27 换了新的光学参考（D2 在 ZPS 53.83 对焦，分析器焦点对应 53.893），旧 anchor 不再使用 | 11-27（已被取代） |
| 10 | SRn 轴只靠一次 SRn 转动定出（没有冗余），"压电台随 SRn 一起转"也没有检验 | R11-15 §7 | 11-27 在 D2 上测了 SRn 75 / 120 / 150 / 165，联合拟合 rms 5.8 µm；ZPS 在整个 SRn 范围内不变 | 11-27（config 185529、215418） |
| 11 | ARPES 看到表面法线大约有 1° 倾斜 | R11-15 §7 | 模型里加了 plate 在样品托中的倾斜（tilt_u −0.263°、tilt_v +1.595°），用金线点的焦点拟合 | 11-27（config 122044；重新插板后的复查见 ISSUES_OPEN #5） |
| 12 | "SRz ≠ 0 时移动 SN 就出错"：11-15 / 11-20 在 SRz −25、SN 移动约 1.5 mm 时，焦点差 0.14–0.27 mm | R11-15 §7、M11-20 §4、§7.1 | 按 M11-20 §4 提出的测试做了：11-27 在 S7 上 SRz −10 / −15 移动 SN，ZPS 不变；11-29 在 D1 上 SRz −5 … −20 移动 SN，ZPS 一直在 53.86–53.87。所以**移动 SN 本身没有问题**。SRz −25 的偏差查清是样品台的机械位移（见 ISSUES_OPEN #1） | 11-27 / 11-29 |
| 13 | 标定程序只能沿用同一种光学元件最新 config 的机械参数 | R11-15 §2、§9 | `rsc_start(configuration=...)` 可以从任意 config 取机械参数 | 11-15 |
| 14 | 拟合没有考虑不同读数的误差 | R11-15 §9 | 加权拟合（位置 ±0.02、capillary ±0.10、ZP ±0.02），并报告 chi²/dof 和最没定准的参数组合 | 11-15 |

## 程序与文档

| # | 问题 | 来源 | 怎么解决的 | 解决于 |
|---|---|---|---|---|
| 15 | MCP 服务器启动的手动标注窗口在 Windows 上卡住，不显示 | R11-14 §7 | 窗口和服务器的 stdin / stdout 分离启动 | 11-14 |
| 16 | *Correct H*、*Move found sample…*、*Found here* 的名字和功能与实际精度不符 | M11-20 §6 | 改为 *Set SN by eye*（粗测）和 *Fine tunings by ZPS/CPS*；删除 *Found here* 按钮 | 11-20；11-21 又加了 "H is exact"、Undo 等 |
| 17 | 用户手册截图和 PDF 版手册没有重新生成（旧截图显示的是旧按钮） | M11-20 §7.5 | 截图（`fine_tuning.png`、`fine_tuning_controls.png` 等）和三语 PDF 都已更新 | 11-20 / 11-27 |
| 18 | CadCollision 加载 `quickalignment.cadmodel` 的代码丢了，程序打不开 | M11-20 §6 | 已恢复（注：CAD 代码目前不在这个仓库里） | 11-20 |
| 19 | 光学元件的对焦位置只适用于 95 eV | R11-17 §8 步骤 6 | 程序支持其他光子能量（`configs/optics_vs_hv.json`，agent 工具 `align_photon_energy`、`align_add_optic_hv_point`） | 11-22 |
| 25 | 从照片上找到的 riser 边缘求角：程序能否自己找到？几条平行边（背板、托轮廓、样品边）中哪条是 riser 的？ | E12-12（原 ISSUES_OPEN #20） | 用户把俯视照片转正，贴着 riser 拖一个方框；每一侧在框线内侧附近的带内取沿全长都直的最强边（中位梯度），再精修；这个带排除了其他平行边。5 块测试托中 4 块精度 0.1–0.5 px，第 5 块在 5 px 内。已加入照片窗口，*Open photo…* 之后弹出（`ui/riser_finder.py`、`alignment/riser_edges.py`）；找到的角可以拖动修正或放弃 | 12-12 |

## Capillary 与光学元件

| # | 问题 | 来源 | 怎么解决的 | 解决于 |
|---|---|---|---|---|
| 20 | capillary 光斑和 ZP 光斑的相对位置对不上：config 给 −0.80 / −0.19 mm，11-17 的测试组给 −0.20 / 0.00 mm | R11-17 §5.1、§6 | 11-29 在同一个器件 D1 上直接测了两个光斑（相当于测试 T8）：偏移 −0.817 / −0.087。之后把 capillary 平移到 ZP 光束上（CPX −0.578、ZPZ +0.087），两个光斑在 10 µm 以内重合 | 11-29（C11-29 §3、§7） |
| 21 | CPX、ZPZ 的比例和方向没有确认（测试 T2 / T5） | R11-17 §4、§7 | 平移结果和预测一致：CPX 沿 x、ZPZ 沿 z 都是 1:1，方向和模型一致 | 11-29（C11-29 §3） |
| 22 | capillary 平移后 D1 的图很糊 | C11-29 §3、§4 | 调前级 Wolter mirror（M3Z 34400、M4Z 35850、RZ −23500）后通量和分辨率都明显变好，光斑位置不变（< 10 µm），支持 "偏心照明" 的解释 | 11-29 晚（C11-29 §7；RZ 到行程极限的问题见 ISSUES_OPEN #11） |
| 23 | capillary 应该用平移前还是平移后的 config | C11-29 §1 | 保留平移后的位置，新 config `calibration_2026-11-29_185958_capillary.json`；161927 那一版作为历史保留 | 11-29 晚 |
| 24 | 11-14 的 capillary 数据和 11-15 新轴不一致（SRz −10 的 CPS 变化：模型 +0.43，读数 +0.60） | R11-15 §7 | 不再追：11-29 的 capillary config 改为沿用 ZP 的机械参数，只用 optics 模式定 ST0 / SZ0 / CPS 参考；11-14 的 CPS 读数精度本来就不够（±0.1–0.2） | 11-29（已被取代；capillary 本身的轴检查见 ISSUES_OPEN #10） |

## 已经不需要的建议

- R11-14 §10 "重启 QuickAlignment MCP 服务器以使用新的标定代码"：一次性的操作，早已做过。
- R11-14 §10 "在显微镜照片上标器件，而不是只用板子照片"：程序已经有 `align_register_device_photo`（11-20 又改进了方向和最小二乘拟合）。照片配准本身的误差还在，见 ISSUES_OPEN #6。
