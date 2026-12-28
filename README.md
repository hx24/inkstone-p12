# Inkstone P12 Mini M3

**[▶ 在线预览 3D 模型](https://hx24.github.io/inkstone-p12/M3/P12-Mini-M3.html)**　·　[下载离线 HTML](https://github.com/hx24/inkstone-p12/raw/refs/heads/main/M3/P12-Mini-M3.html)

点「走线」查看电池和主板，拖动旋转，滚轮或双指缩放。切换三种背夹，或打开「爆炸图」拖动滑杆查看内部结构。

一款夹在领口或衬衫口袋里的随身录音仪。XIAO nRF52840 Sense 负责采音，通过蓝牙把音频送到手机，计划由自建服务器转写，Gemini 负责文本整理。长时间佩戴和一天一充是设计目标。

**当前进度**　外壳和三款背夹已完成 CAD 检查，等待实物试装。固件开发选用 Omi DevKit 1 的 XIAO 配置（源码标识 1.0.5）。手机暂停、状态灯控制和设备端 VAD 均为计划功能。

[下载打印包](M3/P12-Mini-M3.zip) · [装配 STEP](M3/Assembly.zip) · [下单与装配](M3/README.md) · [刷机与验收](docs/Guide-P12.md) · [固件与 VAD 开发计划](docs/Firmware-VAD.md)

## 软件规划 · 待开发

手机自动留存录音并分批同步。计划在现有 Lightsail 上用 SenseVoiceSmall INT8 转写，结合说话人分段和 CAM++ 标注发言。Gemini 只接收授权的文字，用于摘要和待办。1 GB 主机的处理能力、识别效果和使用成本尚待实测。

[完整流程与录音留存](docs/Software.md) · [声纹登记与人物管理](docs/Speaker-ID.md) · [资源选择与成本估算](docs/Resources.md) · [开发顺序与实测表](docs/Software-Tests.md)

## 打样定版

**50 × 26.6 × 9.8 mm** 的机身搭配 Arm14 尼龙夹。标准 XIAO nRF52840 Sense 和 702025 带保护板电池直接相连，只焊两点。没有独立开关，拔掉 USB 后仍由电池供电。顶部靠 USB 一侧是状态灯观察窗，另一侧是进音孔。贴身面的小圆孔通向 K1，可免拆盖复位。

首轮只打 Back、Body 和 Arm14 三件。**下单前先测电池**，假块厚 7.5 mm，仓深 7.8 mm，余量要覆盖打印偏差和电芯所需空间。连续 16 小时按可用容量 85% 估算，平均电流需低于约 17.5 mA，尚无实测续航。

## 拿在手上和夹在衣服上

![单螺丝机身在手掌中的外观，以及夹在蓝色衬衫胸袋上的效果](docs/images/M2-wear.jpg)

机身放在口袋内侧，外面露出约 5.6 mm 宽的尼龙夹臂。夹在圆领上时，注意让顶部进音孔避开布边。薄棉和厚针织面料对夹持力的要求不同，背夹可以单独更换。

![浅色圆领和深色针织领口的佩戴示意](docs/images/M2-collar.jpg)

以上沿用早期 AI 模拟的手持和佩戴效果，尚无样机实拍。开孔位置、颜色和衣料下坠程度以实物为准，尺寸请看下图。

## 和 Apple Watch 放在一起有多大？

![M3 与 Apple Watch Series 9 45 mm 表壳正面、侧面同尺度示意图](docs/images/M3-scale.svg)

| 对象 | 高 × 宽 × 厚 |
|---|---|
| M3 机身 | 50 × 26.6 × 9.8 mm |
| M3 装标准 Arm14，未夹衣料 | 52.75 × 26.6 × 12.25 mm |
| [Apple Watch Series 9，45 mm 表壳](https://support.apple.com/zh-cn/111833) | 45 × 38 × 10.7 mm |

M3 机身比表壳长 5 mm、窄 11.4 mm。单看机身薄 0.9 mm，装上标准背夹后最厚处比表壳厚 1.55 mm。图中轮廓按相同比例绘制，在屏幕上显示的大小随设备变化。

## 怎么做一台

![从实际 STL 投影的背壳、贴身壳及装上 Arm14 的外观](M3/Preview.png)

1. 按[清单](M3/README.md)核对 702025 带保护板电池（330 mAh）和主板（本版已取消物理开关，电池两焊点直连）。先测电池含包膜、保护板和引线折弯的实际占用空间。
2. 打印 Back、Body 和一款背夹，建议先试 Arm14。T 形脚从顶边推入，底部双插舌配合一颗 M1.6 × 6 螺丝合盖。装配 STEP 仅供查看。
3. 按[上电与测试指南](docs/Guide-P12.md)做裸板、空壳和佩戴测试。把结果填进[实测记录](docs/Test-log.md)。
4. 在[固件开发文档](docs/Firmware-VAD.md)中查看采集、Opus 编码、蓝牙传输、静音门控与功耗验证计划。未经参与者同意请勿录音。

[CAD 源码](M3/build.py) · [几何检查结果](M3/audit.txt) · [维护与重新打包](HANDOFF.md)
