# Using Editable Scientific Diagrams in Antigravity

[简体中文](antigravity.zh-CN.md) · [Home](../README.md)

This guide explains how to install, configure, and run **Editable Scientific Diagrams** in Antigravity. For agent-side operational mechanics, see [references/hosts/antigravity.md](../references/hosts/antigravity.md).

## 1. Installation

Follow [Install on Windows](install.md). Place the whole `editable-scientific-diagrams/` directory in a Skill location recognized by Antigravity, such as the workspace's `.agents/skills/editable-scientific-diagrams/` directory. Keep the installed Skill directory read-only during diagram runs.

## 2. Invoking the Skill

In a new conversation, ask Antigravity to use the `editable-scientific-diagrams` Skill. If the host cannot discover it, point it to this directory's [SKILL.md](../SKILL.md). Provide:

- Your scientific description, reference figure, paper excerpt, sketch, existing `.drawio` file, or `meaning.md`;
- The main reader question(s) and any explicit delivery constraints (width, language, font, palette, external gallery, or output directory);
- Optional explicit selection of single-agent mode if you prefer staged self-checks rather than the multi-agent default.

## 3. Platform, Tooling, and Permissions Notes

To check loading first, try a meaning-only [example request](requests.md).

On first startup, the Skill checks local tools via `scripts/check_environment.py` (when Python 3.8+ is available) and caches non-sensitive local inspection facts:

- **Windows PowerShell:** confirm the current shell version. In Windows PowerShell 5.1, run commands separately and check their exit status.
- **Image viewing & visual drafts:** Antigravity reads PNG/JPEG/PDF files via `read_file`. In multi-agent mode, the production subagent verifies the live image-generation interface exposed inside its worker session before generating and copies host-managed draft outputs into its exclusive task directory without deleting the managed original.
- **Multi-agent isolation:** Antigravity launches fresh-context production and scientific subagents without parent conversation history (`define_subagent` + `invoke_subagent`) and continues them via `send_message`. Shared-board or forked `swarm` modes are not used for diagram roles.
- **Model tiers:** Antigravity subagent dispatch selects host model tiers (`inherit`, `pro`, `flash`, `flash_lite`) without exposing exact backend model IDs or per-subagent reasoning controls. When an exact model ID or strict model separation is requested and cannot be verified, the Skill stops and reports the obstacle rather than guessing.
- **draw.io Desktop and outside-workspace TeX:** when `draw.io` or TeX binaries live outside Antigravity's default workspace sandbox, even path checks may be blocked until authorized. Desktop export and blocked TeX compilation run as standalone outside-sandbox commands (`BypassSandbox: true`) scoped solely to the command and task-local paths, keeping all other work inside the default sandbox.

## 4. Preferences and Workspace Outputs

- Ask to view, save, update, or reset user-level or project-level preferences. Saving requires your explicit request. See [configuration](configuration.md) for paths and precedence.
- Final deliverables are placed in your chosen output directory while intermediate layout guides, drafts, and role notes stay in `work/`. Existing native sources and export targets are never silently overwritten.

See [troubleshooting](troubleshooting.md) and [upgrade and recovery](upgrade.md) for checking tools and resuming a task.
