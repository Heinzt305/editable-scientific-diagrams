# 在 Codex 中使用

[English](codex.md) · [首页](../README.zh-CN.md)

按 [Windows 安装指南](install.zh-CN.md)放置完整 Skill，例如工作区的 `.agents/skills/editable-scientific-diagrams/`。新建对话，输入 `$editable-scientific-diagrams`，或请 Codex 按该目录的 [SKILL.md](../SKILL.md) 执行。附上获准使用的科学输入、主要读者问题和交付要求。可先用[含义整理请求](requests.zh-CN.md)验证宿主加载，再做完整制图。

Codex 当前会话作为主控，按需在新上下文中派发生产和科学代理。默认继承宿主可用模型设置。你指定精确模型、推理强度或分离要求时，主控在派发前核验。任务允许且你明确选择单代理时，执行分阶段自查，并报告独立复核的缺失。

首次用 [环境检查](troubleshooting.zh-CN.md)识别工具，之后读取有效缓存。完整制图需要宿主能调用图像生成，已有 draw.io Desktop 能按当前沙箱的外部执行权限单独启动。工作区外的 TeX 在适用任务中也需核实执行权限。仅对当次命令授权，编辑和常规检查使用默认权限，保留 Electron 自身的沙箱。宿主内部执行细节见 [Codex 参考](../references/hosts/codex.md)。

[偏好](configuration.zh-CN.md)由你明确要求后才保存。[交付目录和续作](upgrade.zh-CN.md)说明如何在任务目录保留审批、源与输出。
