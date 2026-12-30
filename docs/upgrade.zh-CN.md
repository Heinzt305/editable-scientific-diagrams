# 升级与续作

[English](upgrade.md) · [首页](../README.zh-CN.md)

## 更新稳定版 ZIP 安装

包内提供[独立更新器](../scripts/update_skill.py)。官方 GitHub 源见下文，须有已发布的普通正式 Release 及配套目录和附件；直连 HTTPS 和离线目录继续支持。日常制图使用本地文件，只有主动使用 `--source github`、可信本地目录文件或直连 HTTPS 目录地址时，更新器才读取对应来源。本地目录文件与同级 ZIP 可离线使用。校验和用于核对 ZIP 与目录记录是否相符，使用前请确认目录发布方可信。

先完成或暂停进行中的任务。从完整源码或已解压的安装 ZIP 中，将 `scripts/update_skill.py` 复制到 Skill 目录之外，再在工作区用 Python 3.8+ 运行该副本。将 `$install` 设为目标安装目录、`$catalog` 设为获准的版本目录文件。目标父目录须已存在。

```powershell
$install = '.agents/skills/editable-scientific-diagrams'
$catalog = 'releases/catalog.json'
python -B ./update_skill.py check --install-dir "$install" --source "$catalog"
python -B ./update_skill.py install --install-dir "$install" --source "$catalog" --apply
python -B ./update_skill.py upgrade --install-dir "$install" --source "$catalog" --apply
python -B ./update_skill.py upgrade --install-dir "$install" --source "$catalog" --version 0.1.0 --apply
python -B ./update_skill.py rollback --install-dir "$install" --apply
```

按实际情况选择一项操作。安装、升级或恢复命令省略 `--apply` 时先预览目标版本和作用范围。升级默认选择目录中的最高稳定版，并保留更新的已安装版本。用 `--version` 可固定目录中存在的版本，例如上一步检查选中的版本。替换前后，更新器核对必需的工作流和资源，同时验证归档及文件清单。升级成功后，可在新对话中用仅整理含义的任务确认宿主加载了预期版本。

如果通过手动解压安装稳定版 ZIP，请在首次受管检查或升级前登记。运行 `python -B ./update_skill.py adopt --install-dir "$install" --source "$catalog" --apply`。更新器会将现有文件及发布清单与可信目录中对应已安装版本的 ZIP 逐项核对，匹配后登记，保留现有文件。也可用 `--version` 明确指定该版本。

更新器在同级更新目录保存当前安装和上一份备份的核验版本与清单身份。请保留该目录供后续检查和回滚。用 `rollback` 恢复上一份版本。遇到占用或中断提示，先关闭正在使用文件的程序，再运行 `recover --install-dir "$install"` 检查。报告可恢复时，加上 `--apply` 执行。若提示安装目录有本地改动或额外文件，先保留这些文件，另选安装位置或核实并恢复原发布内容后再试。偏好、缓存、外部图库及科研材料存放在 Skill 目录之外。

## 更换源码、Git 或预览副本

按[安装步骤](install.zh-CN.md)准备新的本地副本，保留原副本及本地改动的备份。Git 工作树沿用自己的 Git 流程。可在独立目录打开预览包进行本地测试。

## 恢复制图任务

1. 找到科学说明或 `meaning.md`、当前 `semantic-plan.md`、批准的草稿和方向、最新维护用 `.drawio` 源及配套渲染。根据留存状态恢复未解决问题和实际用过的轮数。
2. 核对已有批准能否覆盖下一步操作。同范围维护时继承相关科学依据，并编辑源文件的新版本。科学或主要表达任务变化时，先确定新范围并取得新方向的批准，再进入重建。
3. 换设备或宿主时，凭持久化文件恢复状态，在当前环境重新核验依赖和实际能力。旧的会话句柄属于原宿主和会话。
4. 按要求将成品交到任务输出目录。批准的草稿、布局参考、历次候选和中间记录随版本化运行记录或 `work/` 保留。[工作区与恢复参考](../references/environment-and-workspace.md#5-read-only-installation-dir-workspace-separation-and-cross-session-recovery)

## 官方 GitHub Release 源

`--source github` 只选择 `https://github.com/Heinzt305/editable-scientific-diagrams`。没有匹配的已发布普通正式 Release 时，报告来源不可用。不带 `--version` 时读取 GitHub 最新已发布的普通正式版本，排除草稿与预发布；`--version 0.1.0` 固定对应标签。目录文件和配套附件绑定同一 Release，核验文件名、版本、大小及摘要。只接受 HTTPS 与官方 GitHub 附件 CDN，逐跳检查并限制跳转次数。普通直连 HTTPS 目录仍拒绝跳转，本地目录继续支持离线。

主动要求查更时运行 `python -B ./update_skill.py check --install-dir "$install" --source github`，只报告版本与范围，不改变安装。安装或更新先预览对应命令，经授权后才加 `--apply`。日常启动、绘图与本地环境检查不会自动联网查更。首次跨版本升级及回滚先用本地模拟验证，真实在线跨版本验收等待后续有价值的正式版本。
