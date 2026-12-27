# Inkstone P12 Mini M2 · Agent 工作约定

任何修改硬件结构、外形尺寸、元器件（如增删开关/按键/电池规格）或装配方式的任务，都**必须严格遵循 [HANDOFF.md](HANDOFF.md) 中的「Agent 改造与发布必检清单」**，禁止只修改 `M2/build.py` 而遗漏衍生模型、预览器或文档：

1. 重建 CAD 并通过审计：`python M2/build.py > M2/audit.txt`（末行必须为 `PASS`）。
2. 重建静态三视图预览：`python M2/preview.py`（核对 `M2/preview.py` 尺寸标题，刷新 `M2/Preview.png`）。
3. 重建网页 3D 预览器：`python M2/viewer.py`（核对内嵌尺寸、元器件示意与部件文案，刷新 `M2/P12-Mini-M2.html`）。
4. 若外形或背夹轮廓变化，按 7 单位/mm 同步更新 `docs/images/M2-scale.svg`。
5. 全仓扫查旧尺寸与已删除器件关键词，同步更新 `README.md`、`M2/README.md`、`docs/Guide-P12.md`、`docs/Test-log.md`、`HANDOFF.md`。
6. 以上全部完成后再运行 `python M2/package.py`，保证 `M2/P12-Mini-M2.zip` 和 `M2/Assembly.zip` 与最新文档及模型完全一致。
