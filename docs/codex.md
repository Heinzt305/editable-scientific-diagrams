# Using Editable Scientific Diagrams in Codex

[简体中文](codex.zh-CN.md) · [Home](../README.md)

This guide explains how to install, configure, and run **Editable Scientific Diagrams** in Codex. For agent-side operational mechanics, see [references/hosts/codex.md](../references/hosts/codex.md).

## 1. Installation

Follow [Install on Windows](install.md). Place the whole `editable-scientific-diagrams/` directory in a Skill location recognized by Codex, such as the workspace's `.agents/skills/editable-scientific-diagrams/` directory. Keep the installed Skill directory read-only during diagram runs.

## 2. Invoking the Skill

In a new conversation, invoke `$editable-scientific-diagrams` or ask Codex to follow this directory's [SKILL.md](../SKILL.md). Provide:

- Your scientific description, reference figure, paper excerpt, sketch, existing `.drawio` source, or `meaning.md`;
- The main reader question(s) and any explicit preferences (column width, language, font, palette, external gallery, or output path);
- Optional explicit request for single-agent mode if you prefer staged self-checks instead of the multi-agent default.

## 3. Tooling and Permissions Checklist

To check loading first, try a meaning-only [example request](requests.md).

On first startup, the Skill runs `scripts/check_environment.py` (when Python 3.8+ is available) and records non-sensitive local inspection facts:

- **Basic review / planning / XML checking:** Codex image viewing (`view_image`) and optional Python 3.8+.
- **Full diagram creation & export:** Python 3.8+ with Pillow, Codex image generation, and an existing local **draw.io Desktop** installation.
- **Strict Times New Roman LaTeX math (conditional):** existing **MiKTeX XeLaTeX**, **dvisvgm**, and Times New Roman font files.
- **Outside-sandbox export authorization:** Desktop `draw.io` (and outside-workspace TeX binaries when applicable) typically require standalone outside-sandbox command authorization in Codex (e.g., escalated execution scoped strictly to the export command and task-local paths). Keep Electron's own sandbox enabled and keep normal editing/checking under default permissions.
- **No unsolicited changes:** the Skill never installs software, modifies apps/ACLs, searches the web, or stores credentials/tokens in its cache.

## 4. Roles, Models, and Preferences

- **Default multi-agent mode:** the current Codex session acts as controller and dispatches fresh-context production and scientific subagents. By default, subagents inherit the host's model configuration unless you specify exact models, reasoning settings, or model separation.
- **Single-agent mode:** only enabled when you explicitly ask for it (and permitted by any governing task file). The agent performs staged self-checks and reports that no independent review occurred.
- **Preferences:** ask to view, save, update, or reset user-level or project-level settings. Saving requires your explicit request. See [configuration](configuration.md) for paths and precedence.

## 5. Workspace Outputs

The Skill keeps final deliverables (`figure.drawio`, `figure.svg`, `figure.png`, `target-size-preview.png`, `caption-and-text.md`, `semantic-plan.md`) separated from intermediate files under `work/` in your authorized output directory, and refuses to overwrite existing native sources or export targets.

See [troubleshooting](troubleshooting.md) and [upgrade and recovery](upgrade.md) for checking tools and resuming a task.
