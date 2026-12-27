# Mini M2 维护说明

[首页](README.md) · [结构和试装](M2/README.md) · [设备端 VAD 计划](docs/Firmware-VAD.md) · [实测记录](docs/Test-log.md)

当前结构的事实来源是 M2/build.py、实际导出的几何体和 M2/audit.txt。手持及佩戴图为 AI 场景示意，不能据图取尺寸。历史版本保存在 archive/B1，勿将该目录的图纸、脚本和打印件打入当前包。

## 维护约定

- 单位 mm，顶边 Y=0，底边 Y=−54，背夹侧 Z=0，贴身面 Z=9.8，分型面 Z=4.6。X 轴从 USB-C 一侧指向麦克风侧。标准夹为 Arm14。
- 变更电池、T 槽、螺柱、声道或开关后核对脚本内的联动尺寸，尤其是合盖旋转轴、限位柱和插舌。仓体参数不控制所有相关特征。
- 工程检查覆盖五个实体、STL 边配对、假块与指定部件碰撞、九个标准夹合盖姿态。真实焊点、材料变形、线束、密封和天线性能须实测。用实际结果替换估算时附工况。
- 若外形变化，同时更新 docs/images/M2-scale.svg、手持和佩戴示意、首页尺寸及装配指南。尺寸图比例为每毫米 7 个 SVG 坐标单位，Apple Watch 数据来源见首页。
- 固件当前停留在开发计划阶段。新开发记录放在 docs，注明上游提交、可重复构建步骤、测试结果和回退版本。

## 从仓库根目录重建

Python 3.12、Linux Noto Sans CJK 字体和 zip。请在干净工作副本运行，确认检查通过后再发布。

```sh
set -e
python -m pip install -r M2/requirements.txt
python M2/build.py > M2/audit.txt
tail -1 M2/audit.txt | grep -x PASS
python M2/preview.py
python M2/package.py
```

Assembly.step 为本地生成的参考装配体，提交压缩版即可。打印 ZIP 内的 README 使用离线相对路径，下单只选一套格式。修改装配、刷机或固件文档后可单独运行打包脚本。检查两份压缩包与仓库中的零件及说明一致。
