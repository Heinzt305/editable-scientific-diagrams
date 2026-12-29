# 在 Antigravity 中使用

[English](antigravity.md) · [首页](../README.zh-CN.md)

按 [Windows 安装指南](install.zh-CN.md)放置完整 Skill，例如工作区的 `.agents/skills/editable-scientific-diagrams/`。新建对话，请 Antigravity 使用 `editable-scientific-diagrams`。若宿主未自动发现，指定该目录的 [SKILL.md](../SKILL.md)。附上获准使用的科学输入、主要读者问题和交付要求。可先用[含义整理请求](requests.zh-CN.md)验证宿主加载。

多代理模式下，主控按需启动无父历史的生产和科学角色，并在实际工作会话核验图像生成接口。可选模型档位依宿主提供的接口而定。要求精确模型、推理强度或模型分离时，若派发前无法核验，流程停止并报告。任务允许且你明确选择单代理时，可以分阶段自查，交付时标明独立复核的缺失。

[环境检查](troubleshooting.zh-CN.md)会记录工具检测。执行前确认当前会话的 PowerShell 版本。使用 Windows PowerShell 5.1 时逐条运行命令并检查退出状态。工作区外的 draw.io Desktop 与 TeX 可能需要核实路径和单条命令的沙箱外执行授权。授权限当次命令，其余工作使用默认权限。宿主内部执行细节见 [Antigravity 参考](../references/hosts/antigravity.md)。

[偏好](configuration.zh-CN.md)由你明确要求后才保存。[交付目录和续作](upgrade.zh-CN.md)说明如何在任务目录保留审批、源与输出。
