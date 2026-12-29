# 故障排查

[English](troubleshooting.md) · [首页](../README.zh-CN.md)

| 现象 | 核对和恢复 |
| --- | --- |
| 未发现 Skill，或加载了另一份副本 | 检查 `editable-scientific-diagrams` 目录下直接包含 `SKILL.md`，且位于宿主识别的路径。在新对话中告诉宿主使用该文件。[安装](install.zh-CN.md) |
| 依赖缺失或工具变化 | 核对当前宿主和环境记录。首次全面检查本地依赖，正常启动复用有效缓存。工具变化后刷新对应项目，并在当前会话确认宿主权限和实际执行。 |
| Python 不可用 | 视任务使用宿主能力做读图、含义整理或审查。包内脚本及依赖脚本的操作等 Python 可用后再继续。 |
| 沙箱外导出或 TeX 命令失败 | 核对独立命令、可写输出路径及宿主授权，区分找到可执行文件和实际运行。保留当前源文件并查看任务导出日志。[draw.io 执行](../references/drawio-execution.md#failure-and-verification) |
| 案例索引、版本或图像失败 | 检查是否使用获准图库，核对确切的索引和案例链接、版本、ID 及图像。相关案例无法实看时，等可用案例获准后再制作草稿。[外部图库](external-gallery.zh-CN.md) |
| 无法核验所需角色或指定模型 | 检查宿主实际接口和角色或模型要求。任务允许时，可明确选用单代理并按阶段自查。[单代理限制](../references/single-agent.md) |
| 草稿批准或上轮状态不清楚 | 重新打开留存的计划、批准记录及其对应的最新源和预览，核对获批版本和未决事项后继续。[恢复](upgrade.zh-CN.md) |

在获准的任务工作区运行环境检查。下例使用 Codex。Antigravity 使用 `--host antigravity`。

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
python -B "$skill/scripts/check_environment.py" --host codex --workspace .
python -B "$skill/scripts/check_environment.py" --host codex --workspace . --check drawio
python -B "$skill/scripts/check_environment.py" --host codex --workspace . --refresh
```

正常启动用第一条，draw.io 变化后按需用第二条，必要时全面刷新。设备事实与宿主能力分开缓存。`detected` 表示找到可执行文件或字体，`available` 表示本地库可用，`verified` 表示实际验证过的能力。缺失、权限阻挡和未知也各有状态。脚本执行本地检查，实际渲染、图像生成和角色调度由宿主核验权限并执行。[缓存存储和状态定义](../references/environment-and-workspace.md)
