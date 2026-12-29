# 设置与偏好

[English](configuration.md) · [首页](../README.zh-CN.md)

「这张图宽 85 mm，使用英文标签和 300 dpi」只作用于本次任务。「把 85 mm 和 300 dpi 保存为项目偏好」才会持久化。也可要求查看实际设置及来源、移除某个偏好，或重置指定作用范围的偏好。

| 设置 | 默认值及可选范围 |
| --- | --- |
| 用途、语言和字体 | 默认用于论文，英文标签、Arial，交谈语言跟随用户。可指定图中文字语言和本机可用字体。 |
| 栏型和宽度 | `column_layout` 默认为 `auto`，也可选 `single` 或 `double`。`width_mm` 接受正数，`null` 表示自适应宽度。85 mm 是常见单栏规格。`height_mode` 接受 `adaptive` 或 `fixed`。 |
| 输出 | `dpi` 为 72 至 2400 的整数，默认 300。`background` 为六位十六进制颜色，默认 `#FFFFFF`。`output_formats` 为字符串列表，默认 `drawio`、`svg`、`png`。用 `deliverables` 指定交付文件名，并指定可写任务目录。 |
| 表达与配色 | 可选 `representative_instance`、`abstract_relationships`、`combined` 或 `delegate`。默认 `ask_or_delegate` 用于尚待解决的关键表达选择。内置配色为 `p02-role-separated-1`，模式可选 `semantic_color` 或 `monochrome`。 |
| 图库 | 默认为 `builtin`，声明本地索引后还可用 `combined` 和 `exclusive`。参见[外部图库](external-gallery.zh-CN.md)。 |
| 角色与轮数 | 默认 `multi-agent`。任务允许时，可明确指定 `single-agent`，按阶段自查。每一步的轮数设置为 1 至 10 的整数，默认 2，服从当次任务限制。原生重建前必须获得草稿方向批准。 |
| 工具路径 | draw.io、字体及 TeX 的本地路径提示仅作参考，实际调用前仍须核验可用性和权限。 |

优先级从高到低依次为宿主权限和强制任务约束、当次明确要求、作用域明确的任务设置、项目偏好、用户偏好、内置默认。受控任务可以排除用户或项目偏好。与强制约束冲突时，暂停受影响的操作。[完整参数参考](../references/configuration-and-preferences.md)

项目偏好保存在工作区的 `.scientific-figure/preferences.json`，用户偏好保存在获准的用户配置目录下的 `preferences.json`。两者与本地环境检查记录 `environment.json` 和 `hosts/*.json` 分开。只保存可复用设置。科学事实、单图反馈和临时授权留在当次任务。

## 本地偏好命令

在工作区运行，按实际安装位置设置 `$skill`，逐条执行。保存、移除和重置仅写入选定的偏好文件。查看时可加 `--user-prefs` 和对应路径，同时纳入用户偏好。

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
$prefs = '.scientific-figure/preferences.json'
python -B "$skill/scripts/manage_preferences.py" show --project-prefs "$prefs"
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --set dpi=600 --set width_mm=85
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --unset width_mm
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --reset
```
