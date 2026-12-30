# 可编辑科研示意图

[English](README.md)

在 Windows 上使用 **Codex** 或 **Antigravity** 创建、重绘、审查和维护论文或技术报告中的可编辑科研示意图。从读者问题出发，提供科学说明、参考图、论文片段、手绘草图或 draw.io 源。完整制图先看布局引导草稿，经你确认方向后，用 draw.io 重建可编辑源，再导出与源匹配的 SVG 和 PNG。

1. 查看 [Windows 安装](docs/install.zh-CN.md)，或直接阅读 [Codex 指南](docs/codex.zh-CN.md)和 [Antigravity 指南](docs/antigravity.zh-CN.md)。
2. 在新对话中请宿主使用 `editable-scientific-diagrams`。例如「画出一个校准单元如何服务两个通道，说明哪些组件共享。用英文标签，重建 draw.io 前先给我看草稿。」
3. 参考[请求示例](docs/requests.zh-CN.md)、[设置偏好](docs/configuration.zh-CN.md)或[浏览八个内置案例](docs/gallery.zh-CN.md)。遇到错误或需要续作时，参见[故障排查](docs/troubleshooting.zh-CN.md)和[升级与恢复](docs/upgrade.zh-CN.md)。

默认由主控按需调度独立的生产与科学角色。任务允许时，可以明确选择单代理。新建或重构表达时，若获准图库中没有可实看的匹配案例，流程停在草稿之前。你可以授权含有合适案例的[本地图库](docs/external-gallery.zh-CN.md)。

**分发与版本**：源码已开放。普通正式版本及安装附件的实际发布情况以下方 Releases 页面为准。v0.1.0 采用普通正式 Release 格式，非预发布，属于早期开发阶段。方法、配置、案例与协作方式仍会调整；正式科研使用前应复核科学准确性与图面表达。

项目地址：[源码与 Issue](https://github.com/Heinzt305/editable-scientific-diagrams) · [Releases](https://github.com/Heinzt305/editable-scientific-diagrams/releases)。源码、Issue 和 PR 已开放，可克隆仓库或从 Code 菜单下载源码归档。使用 Release 安装方式时，选择已经实际发布且具有配套安装附件的版本；参见[安装指南](docs/install.zh-CN.md)。

## 最终成图展示

### 闭环校准

[![校准流程分为调节并复测、接受并停止两条路径](assets/examples/closed-loop-feedback/figure.png)](assets/examples/closed-loop-feedback/figure.png)

绝对偏差超过容差时调节装置并复测。偏差等于或低于容差时，接受结果并停止。[完整案例与可编辑源](assets/examples/closed-loop-feedback/case.md)

### 剖切对应

[![两条竖直剖切线采用同一观察方向，A–A 显示圆形空腔，B–B 显示实心剖面](assets/examples/section-correspondence/figure.png)](assets/examples/section-correspondence/figure.png)

两个截面分别对齐对应剖切线，只有 A–A 穿过球形空腔。[完整案例与可编辑源](assets/examples/section-correspondence/case.md)

### A100 资源层次

[![A100 总览显示片外 HBM2，被展开的 SM 内有共用缓存带和四个分区](assets/examples/a100-resource-hierarchy/figure.png)](assets/examples/a100-resource-hierarchy/figure.png)

展开一个 SM，显示 SM 共用资源和四个分区中重复的局部资源。[完整案例与可编辑源](assets/examples/a100-resource-hierarchy/case.md)

### 肺屏障芯片

[![从芯片中放大标记区域，显示两个通道之间的多孔膜及其两侧细胞层](assets/examples/lung-barrier-chip/figure.png)](assets/examples/lung-barrier-chip/figure.png)

局部放大保持与总览中标记区域的对应，展示膜的两面及相邻通道。[完整案例与可编辑源](assets/examples/lung-barrier-chip/case.md)

## 开发与许可

Skill 入口为 [SKILL.md](SKILL.md)。参见[变更记录](CHANGELOG.zh-CN.md)及[发布说明草案](RELEASE-NOTES.zh-CN.md)。完整源码提供 `CONTRIBUTING.zh-CN.md` 和回归测试。在安装了 Python 和 Pillow 的环境中，从源码根目录运行 `python -B -m unittest discover -s tests`。

Skill 和原创起步案例采用 [Apache License 2.0](LICENSE)。上游方法、配色来源及归属见 [NOTICE](NOTICE.md)。
