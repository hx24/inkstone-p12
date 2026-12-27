# Inkstone P12 · Mini M2

**当前设计为 [Mini M2 试装版](M2/README.md)**。采用 XIAO nRF52840 Sense 和 702025 带保护板电池（330 mAh），机身 54 × 26.6 × 9.8 mm。双插舌与一颗 M1.6 螺丝合盖，T 形尼龙背夹可更换。未验证实际夹持力、线束、装配公差和续航。

[打印包](M2/P12-Mini-M2.zip) · [装配参考 STEP](M2/Assembly.zip) · [下单与装配指南](M2/README.md) · [CAD 源码](M2/build.py) · [几何检查](M2/audit.txt)

![M2 打印件与背夹](M2/Preview.png)

> M2 文件都在 `M2/` 目录。旧版 `print_files/`、`cad/` 及以下说明只适用于 B1，勿混用。M2 未修改 Omi 固件。

---

# Inkstone P12 B1 (Rev.A) — 全隐藏深背夹 AI 随身录音仪 DIY 方案

一套基于 **Seeed Studio XIAO nRF52840 Sense** 与 **Omi DevKit 1 官方现成 UF2 固件** 的超薄全隐藏式 AI 语音记录仪开源硬件外壳方案（零固件代码开发、仅 4 个焊点、嘉立创工业级 3D 打印）。

- **机身尺寸**：`63.0 × 31.0 × 10.5 mm`（顶部微收 29.4 mm，比 Apple Watch 45mm 更薄）
- **隐藏佩戴**：黑色 535 迷你不锈钢深背夹，机身 **100% 藏于衣领/门襟内侧**，外侧仅露 6 mm 细夹臂
- **声学设计**：贴身面光洁无孔，**顶边 90° 短声道（Ø2.0 mm + 5.6 mm 防堵浅槽）** 对准领口缝隙收音
- **续航快充**：`602530`（480 mAh）软包锂电；Omi `Friend_v1.0.4` 固件源码已实锤默认开启 **100 mA 快充**（~5.5 h 充满，连续录音估算 ~20–27 h）

> **给其他 AI 智能体 / 工程师接手**：请先阅读 [`HANDOFF.md`](HANDOFF.md)，内含全部设计决策理由、坐标系定义、踩坑记录和一键重建/审计命令。  
> **给 DIY 制作者**：请直接阅读 [`docs/Guide-P12.md`](docs/Guide-P12.md)，内含完整 BOM 链接、刷机、4 焊点接线、总装和嘉立创下单指南。

---

## 一、直观体量感与结构视图

### 1. 与 Apple Watch 45mm 尺寸对比
![与 Apple Watch 45mm 实寸对比](docs/images/Size-Comparison-AppleWatch.jpg)

### 2. 六视图结构总览
![P12 B1 六视图结构总览](docs/images/Preview-P12.png)

### 3. 实寸工程剖面图（Z 轴背夹解耦 · 顶边声道 · 中段开关与天线净空）
![P12 B1 实寸工程剖面图](docs/images/Section-P12.png)

---

## 二、仓库目录结构

```text
inkstone-p12/
├── README.md                      # 项目总览（本文件）
├── HANDOFF.md                     # 给 AI 智能体与工程师的完整技术交接文档
├── docs/
│   ├── Guide-P12.md               # 完整 DIY 制作手册（BOM / 刷机 / 焊接 / 总装 / 嘉立创下单）
│   └── images/                    # 对比图、6 视图渲染图、剖面图
├── cad/
│   ├── pebble_p12.py              # 100% 参数化 3D 建模脚本（build123d）
│   ├── audit_p12.py               # 10 项全量独立几何与干涉审计脚本
│   ├── render_p12.py              # 6 视图与实寸剖面图渲染脚本
│   └── requirements.txt           # Python 环境依赖
├── ref/
│   └── XIAO-nRF52840 v15.step     # Seeed 官方 XIAO 3D 模型（供审计与渲染自包含调用）
└── print_files/                   # 已导出的嘉立创直传打印件（STEP / STL / 装配体 / ZIP）
```

---

## 三、快速复现 / 实测改参重建

收到实物电子件并量完 5 个关键尺寸后（见 [`docs/Guide-P12.md`](docs/Guide-P12.md) 第三节），只需修改 `cad/pebble_p12.py` 顶部的配置常量并执行：

```bash
pip install -r cad/requirements.txt
python cad/pebble_p12.py   # 重新生成 print_files/*.step 与 *.stl
python cad/audit_p12.py    # 运行 10 项全量独立几何审计（目标：0 failures）
python cad/render_p12.py   # 重新生成 docs/images/Preview-P12.png 与 Section-P12.png
```

---

## 四、已通过的独立几何审计摘要（Rev.A）

- 5 个打印件 `.step` / `.stl` 全部单实体有效且封闭流形（watertight）
- 前后壳 vs 官方 `XIAO-nRF52840 v15.step`（84 实体）：**`0.00000 mm³`** 干涉
- `602530` 最大包络（`6.4 × 25.6 × 30.8 mm`）及垂直直落：**`0.0000 mm³`** 干涉
- `SS12D00G2` 开关完整直落扫掠（本体 + 拨柄 + 引脚）：**`0.0000 mm³`** 干涉
- 535 背夹双 M2 捕获螺母及 M2×4 螺丝：零干涉，距主板背面 **`0.65 mm`** 空气隔离
- 连续 3D 线束 vs 所有壳体、主板、电池：**`0.0000 mm³`** 干涉
- 3 颗 M1.6 螺孔全高度 360° 最小径向壁厚：**`0.83–1.92 mm`**
- USB-C 全宽上下唇最小壁厚：**上沿 `1.64 mm` / 下沿 `2.18 mm`**（零飞边）
- 顶边 Ø2.0 mm 声道与灯窗通透无阻挡：**`0.0000 mm³`**
