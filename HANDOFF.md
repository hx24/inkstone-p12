# Mini M3 维护说明

[首页](README.md) · [结构和试装](M3/README.md) · [设备端 VAD 计划](docs/Firmware-VAD.md) · [实测记录](docs/Test-log.md)

当前结构的事实来源是 `M3/build.py`、实际导出的几何体和 `M3/audit.txt`。手持及佩戴图为 AI 场景示意，不能据图取尺寸。历史版本保存在 `archive/B1` 和 `M2`（旧预览入口跳转到 M3），勿将该目录的图纸、脚本和打印件打入当前包。

## 软件维护入口

[总体方案](docs/Software.md)记录采集、同步、留存与文字整理。[人物库](docs/Speaker-ID.md)记录身份确认规则。[资源预算](docs/Resources.md)记录价格和部署假设。[软件验收](docs/Software-Tests.md)记录实测结果。发布硬件时沿用下面的检查流程，软件规划不随打印包分发。

## 维护约定

- 单位 mm，顶边 `Y=0`，底边 `Y=−50`，背夹侧 `Z=0`，贴身面 `Z=9.8`，分型面 `Z=4.6`。X 轴从 USB-C 一侧指向麦克风侧。标准夹为 Arm14。本版为无物理开关紧凑设计，电池两焊点直连主板 `BAT+`/`BAT−`。
- 变更电池、T 槽、螺柱、声道、限位舌或外形尺寸后，务必核对 `M3/build.py` 内的联动尺寸，尤其是合盖旋转轴（`pivot`）、限位特征、过线槽和底部双插舌。仓体参数不控制所有相关特征。
- 工程检查覆盖五个实体、STL 边配对、假块与指定部件碰撞、九个标准夹合盖姿态。真实焊点、材料变形、线束、密封和天线性能须实测。用实际结果替换估算时附工况。
- 固件当前停留在开发计划阶段。新开发记录放在 `docs/`，注明上游提交、可重复构建步骤、测试结果和回退版本。

## Agent 改造与发布必检清单（切勿遗漏）

以后每次通过 Agent 或手动修改硬件结构、外形尺寸、元器件（如增删开关/按键/更换电池）时，**必须按以下顺序同步更新全部衍生文件与文档**，不能只改 `M3/build.py`：

1. **重建 CAD 与审计**：运行 `python M3/build.py > M3/audit.txt`，确认最后一行严格输出 `PASS`，且所有 `Back`/`Body`/`Arm12-16` 的 `.step` 和 `.stl` 已刷新。
2. **更新三视图预览图**：检查 `M3/preview.py` 顶部尺寸标题文字，运行 `python M3/preview.py` 重新生成 `M3/Preview.png`。
3. **更新网页 3D 预览器（容易遗漏）**：保留 build 生成的 M3/.cache，使用随仓库保存的 Three.js。同步检查 `M3/template.html` 与 `M3/viewer.py` 中的外形尺寸、内部元器件示意坐标与部件说明，运行 `python M3/viewer.py` 重新生成 `M3/P12-Mini-M3.html`，确保在线/离线 3D 预览与最新 STL 一致。
4. **更新比例尺寸图**：若机身长宽厚或背夹外廓变化，按每毫米 `7` 个 SVG 坐标单位同步更新 `docs/images/M3-scale.svg` 及其标注数值。
5. **全仓文档一致性扫查**：全局检索旧尺寸或已删除器件关键词（如旧长度、旧开关型号等），同步更新以下全部文档：
   - 根目录 `README.md`（尺寸表、与 Apple Watch 差值、装配清单）
   - `M3/README.md`（零件表、尺寸、接线与合盖步骤）
   - `docs/Guide-P12.md`（空壳/假块/接电/佩戴验收要点）
   - `docs/Test-log.md`（测试记录项）
   - `HANDOFF.md`（坐标系与维护约定）
6. **最后重新打包**：文档与预览图全部改完后，再运行 `python M3/package.py` 重新生成 `M3/P12-Mini-M3.zip` 与 `M3/Assembly.zip`，保证离线打印包里的 `README.md`、`Preview.png`、`audit.txt` 及 `docs/*.md` 均为最新版本。

## 从仓库根目录重建

Python 3.11/3.12、Linux Noto Sans CJK 字体和 zip。请在干净工作副本运行，确认检查通过后再发布。

```sh
set -e
python -m pip install -r M3/requirements.txt
python M3/build.py > M3/audit.txt
tail -1 M3/audit.txt | grep -x PASS
python M3/preview.py
python M3/viewer.py
python M3/package.py
```

`Assembly.step` 为本地生成的参考装配体，提交压缩版即可。打印 ZIP 内的 README 使用离线相对路径，下单只选一套格式。修改装配、刷机或固件文档后须重新运行 `M3/package.py`。检查两份压缩包与仓库中的零件及说明一致。
