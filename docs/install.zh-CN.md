# 在 Windows 上安装

[English](install.md) · [首页](../README.zh-CN.md)

Codex 与 Antigravity 使用同一个 Skill 目录。本地源码副本即可使用。找到同时含 `SKILL.md`、`references/`、`scripts/` 和 `assets/` 的目录，将整个目录命名为 `editable-scientific-diagrams` 并放到宿主识别的 Skill 路径。两种宿主都可尝试工作区的 `.agents/skills/editable-scientific-diagrams/`。该目录和 `SKILL.md` 之间无需再套一层。制图时保持安装目录只读，将研究输入和结果放在另一个获准工作区。

| 方式 | 操作 | 当前可用性 |
| --- | --- | --- |
| 本地源码 | 使用已有的完整源码副本，将 Skill 目录复制到宿主的 Skill 路径。 | 有本地副本即可使用。 |
| Release ZIP | 普通正式 Release 发布后，解压其中唯一的 `editable-scientific-diagrams/` 根目录，将其作为 Skill 目录。 | 暂不可用，尚无已发布的 Release ZIP 或安装附件。 |
| 源码 ZIP | 从公开仓库的 Code 菜单下载源码 ZIP，解压并定位含 `SKILL.md` 的根目录。外层目录名可能带分支名。复制或改名为 `editable-scientific-diagrams`，供宿主发现。 | 已可下载。这是源码归档，不是精简安装 ZIP。 |
| Git 克隆 | 使用下文公开仓库的克隆地址。可以保留开发工作树并把完整副本放入宿主的 Skill 路径，也可按使用意图克隆到该路径。 | 已可克隆。 |

## 依赖

| 工作 | 所需条件 |
| --- | --- |
| 含义整理和读图审查 | 按任务提供宿主输入与图像查看能力。包内 XML 等检查工具需要 Python 3.8+，这些检查无需额外 Python 包。 |
| 完整制图和导出 | Python 3.8+、Pillow、宿主图像生成能力、已有且可运行的 draw.io Desktop，以及 Arial 等可用无衬线字体。多代理还需要宿主实际支持角色调度。 |
| [仅导出](../workflows/revise.md#1-resolve-source-and-scope) | 从已有 draw.io 源直接导出。包内 Desktop 导出工具使用 Python 3.8+ 标准库。核验宿主权限允许执行 draw.io Desktop，并确认图中所需字体可用。 |
| 条件性工具 | 可选的 PyMuPDF 用于 SVG 栅格化。明确要求严格的 Times New Roman LaTeX 资源时，需已有 XeLaTeX（例如由 MiKTeX 提供）、dvisvgm 和 Times New Roman 字体文件。 |

环境检查会查找已安装的工具，说明各项操作所需条件。需要某项操作时，由你安装缺少的软件。[故障排查](troubleshooting.zh-CN.md)说明如何区分缓存中的检测结果和实际工具调用。

## 确认安装成功

1. 在项目工作区开一个新对话，按 [Codex](codex.zh-CN.md)或 [Antigravity](antigravity.zh-CN.md) 的方法调用。可先请求「用可编辑科研示意图整理两条通道共享哪些组件，核对含义后停止。」
2. 确认宿主加载的是预期副本，并停在含义准备。Python 可用时，首次调用应初始化或读取当前工作区和宿主的环境记录。Python 缺失时，宿主可说明限制并检查当前可见能力。
3. 首次完整制图时，给出读者问题和获准输入。确认宿主能实看匹配案例并制作草稿，批准方向后再进入原生重建。按所在宿主的 draw.io 权限另验导出。仅含义任务可验证加载与输入处理。

当前文档支持范围为 Windows。不同 Windows 环境的宿主、工具与依赖可用性可能不同。稳定 ZIP 安装的更新器用法及源码续用方式见[升级与恢复](upgrade.zh-CN.md)。

## 官方分发与安装

公开仓库为 [https://github.com/Heinzt305/editable-scientific-diagrams](https://github.com/Heinzt305/editable-scientific-diagrams)，源码、Issue 和 PR 已开放，源码 ZIP 下载和 Git 克隆现已可用。普通正式 Release 和安装附件尚未发布。v0.1.0 发布后，从 [Releases](https://github.com/Heinzt305/editable-scientific-diagrams/releases)选择该普通正式版本。届时三件自制附件为 `editable-scientific-diagrams-0.1.0.zip`、`catalog.json`、`SHA256SUMS.txt`。GitHub 已可下载的源码归档含开发文件及仓库包装目录，与精简安装 ZIP 不同。

Release ZIP 发布后手动安装时，先依据 `SHA256SUMS.txt` 核对 ZIP 与目录文件，再解压单根 `editable-scientific-diagrams/`，确认 `SKILL.md` 直接位于其中。选择未占用的宿主发现目录；已有安装及其修改单独备份，不合并覆盖。让 Codex 或 Antigravity 重载并在新对话中按上文验收。也可用自然语言请宿主说明并执行安装，指定目标并确认范围，保留已有成果。

源码 ZIP 或 Git 克隆使用仓库 Code 菜单或 `git clone https://github.com/Heinzt305/editable-scientific-diagrams.git`，将完整源码根复制到宿主识别的 `editable-scientific-diagrams` 目录。Git 工作树按 Git 流程更新，不能用 ZIP 更新器覆盖。

普通正式 Release 及其配套附件发布后，才能使用脚本安装：先把 `scripts/update_skill.py` 复制到安装目录外，用 `python -B ./update_skill.py install --install-dir <选定父目录>/editable-scientific-diagrams --source github --version 0.1.0` 预览。父目录须已存在且位于 Git 工作树之外。核对目标与范围后再加 `--apply`。脚本只安装 Skill 文件，不安装依赖或改宿主配置；拒绝占用的未受管目标，可核实后接管或另选目录。参见[升级与恢复](upgrade.zh-CN.md)。
