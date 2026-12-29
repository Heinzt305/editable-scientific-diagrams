# 贡献指南

[English](CONTRIBUTING.md) · [首页](README.zh-CN.md)

欢迎贡献代码、文档、绘图方法、案例、配色、宿主支持、测试和反馈。范围清楚的小修可以直接提交 PR。新增依赖、宿主、核心流程，调整代理角色或隔离规则，或改变默认行为时，先在相应 Issue 中讨论并明确范围，再完成改动。

## 选择贡献入口

| 主题 | 模板 |
| --- | --- |
| 可复现的错误 | [错误](.github/ISSUE_TEMPLATE/bug.md) |
| 新能力 | [功能](.github/ISSUE_TEMPLATE/feature.md) |
| 图可以渲染，但读起来有问题 | [画质](.github/ISSUE_TEMPLATE/figure-quality.md) |
| 平台、依赖或宿主兼容 | [兼容](.github/ISSUE_TEMPLATE/compatibility.md) |
| 原创案例或教学题目建议 | [图库](.github/ISSUE_TEMPLATE/gallery.md) |
| 指南错误、缺失或不一致 | [文档](.github/ISSUE_TEMPLATE/documentation.md) |

使用公开或合成输入。检查附件和日志，去除未公开研究、凭据、个人信息及本机路径。最小复现或对读者问题的描述就可以开始讨论。公开复现会暴露敏感信息时，参见[安全报告说明](SECURITY.zh-CN.md)。请遵守[行为准则](CODE_OF_CONDUCT.zh-CN.md)。

## 准备 PR

说明影响了哪类读者或流程、做了什么、如何核对。用户或贡献文档有改动时，同步英文和简体中文页面。内部执行规则保持英文，保留 Skill 中文和英文触发。保留适用许可及归属。见 [PR 模板](.github/pull_request_template.md)和[案例贡献指南](docs/contribute-cases.zh-CN.md)。

组合执行适用档次的检查。小改动可以做有针对性的检查。列出命令、实际观察和未测试的平台或情形。

| 等级 | 核查 |
| --- | --- |
| L1 · 文档 | 对照真实行为核实说明、双语页面及术语，并检查相对链接和锚点。 |
| L2 · 工具与测试 | 运行相关测试，并检查有代表性的成功、失败和作用域边界。共享工具受影响时，从完整源码根运行 `python -B -m unittest discover -s tests`。 |
| L3 · 案例和配色 | 查清案例身份、来源及再分发权。实看全图及适用的目标尺寸图，核对[公开案例投稿](docs/contribute-cases.zh-CN.md#public-gallery-submissions)所需的可编辑源及配套渲染。配色变化还需实看语义区别和对比度。 |
| L4 · 绘图方法 | 在有代表性的获准案例上对照前后方法，指出读者能追踪的关系、退步及限制。改变图件输出时还需执行 L3。 |
| L5 · 核心流程或宿主 | 验证受影响的任务、角色、失败和恢复路径、上下文边界及权限范围。共享行为在两个 Windows 宿主上核验，记录宿主限制。代码和表达方法受影响时分别加做 L2、L4。 |

维护方记录未决验证，在完成审查并获授权后整合贡献。准备后续发布前，从最近共同版本核对公开改动和后续开发的分歧。保留社区贡献，有重叠时提请维护决策。验证使用公开例子，使用私有真实研究需另行取得授权。

## 构建安装预览

从完整源码根运行 `python -B scripts/build_release.py --source . --version 0.1.0 --output ../editable-scientific-diagrams-preview.zip`。新生成的 ZIP 只有一个根目录，默认标记为预览。安装文档和原创图库来自同一源码目录。

## 仓库与本地验证

公开源码及反馈入口为 [Heinzt305/editable-scientific-diagrams](https://github.com/Heinzt305/editable-scientific-diagrams)。源码、Issue 和 PR 已开放，贡献不必等待正式 Release。反馈统一走公开 Issue，使用最小脱敏复现。源码保留四份工作流定义，但仓库 Actions 暂停，不要求 Actions 状态检查。提交审查前，按影响在本地运行 `python -B -m unittest discover -s tests` 及 `python -B scripts/validate_public.py skill`、`gallery`、`package`。自动检查不能代替人工审阅及合并授权。
