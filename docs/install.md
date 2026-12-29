# Install on Windows

[简体中文](install.zh-CN.md) · [Home](../README.md)

The same Skill directory works with Codex and Antigravity. A local source copy is sufficient. Locate the directory that contains `SKILL.md`, `references/`, `scripts/`, and `assets/`, then place this whole directory, named `editable-scientific-diagrams`, in a skill location recognized by your host. A workspace example for both hosts is `.agents/skills/editable-scientific-diagrams/`. Avoid an extra wrapper directory between that directory and `SKILL.md`. Keep installed files read-only during diagram runs and put research inputs and outputs in a separate authorized workspace.

| Route | How to use it | Availability |
| --- | --- | --- |
| Local source | Use a complete source copy supplied to you. Copy the Skill directory to your host's skill location. | Available with a local copy. |
| Release ZIP | After an ordinary stable Release is published, extract its single `editable-scientific-diagrams/` directory and use it as the Skill directory. | Not yet available. No Release ZIP or installation attachments are published. |
| Source ZIP | Download the source ZIP from the public repository's Code menu, extract it and locate the root containing `SKILL.md`. The ZIP wrapper may include a branch name. Copy or rename the directory to `editable-scientific-diagrams` for host discovery. | Available now. This is a source archive, not the slim installation ZIP. |
| Git clone | Use the public repository's clone URL below. Keep your checkout for development and use a complete copy at the host's skill location, or clone directly into the recognized location if you intend to use that checkout there. | Available now. |

## What you need

| Work | Dependencies |
| --- | --- |
| Content planning and visual review | Host input and image viewing as the task requires. Python 3.8+ is needed for the bundled XML/checking utilities, with no extra Python packages for those checks. |
| Full drawing and export | Python 3.8+ with Pillow, host image generation, an existing runnable draw.io Desktop, and an available sans-serif font such as Arial. Multi-agent work needs live role support. |
| [Export only](../workflows/revise.md#1-resolve-source-and-scope) | Start from an existing draw.io source and go directly to export. The bundled Desktop exporter uses the Python 3.8+ standard library. Verify that draw.io Desktop can run under the host's execution permissions and that the figure's fonts are available. |
| Conditional helpers | PyMuPDF for optional SVG rasterization. XeLaTeX (for example from MiKTeX), dvisvgm, and Times New Roman files for explicitly requested strict Times New Roman LaTeX assets. |

The environment check looks for installed tools and reports what each operation needs. Install any missing software yourself if you need that operation. See [environment troubleshooting](troubleshooting.md) for how cached detection differs from live tool execution.

## Verify the installation

1. From your workspace, start a conversation and follow the [Codex](codex.md) or [Antigravity](antigravity.md) invocation. Ask for a meaning-only task, such as “Use Editable Scientific Diagrams to record which components two channels share. Stop after the meaning check.”
2. In the response, check that the host loaded the intended Skill copy and stayed at meaning preparation. With Python available, the first use should initialize or read the environment record for this workspace and host. With Python unavailable, the host can report that limitation and check the capabilities it can see.
3. For a first full figure, provide a reader question and authorized inputs. Check that the host can view a matched case and produce a draft. Approve the direction before native construction. Verify export separately under the host's draw.io permissions. A successful meaning-only check verifies loading and intake.

The documented support scope is Windows. Host, tool, and dependency availability can vary across Windows installations. See [upgrades and recovery](upgrade.md) for the stable ZIP updater and the source checkout procedure.

## Official distribution and installation

The public repository is [https://github.com/Heinzt305/editable-scientific-diagrams](https://github.com/Heinzt305/editable-scientific-diagrams), with source code, Issues and pull requests open. Source ZIP downloads and Git cloning are available now. No ordinary stable Release or installation attachments have been published. Once v0.1.0 is published, choose its ordinary stable Release from [Releases](https://github.com/Heinzt305/editable-scientific-diagrams/releases). The three custom attachments will be `editable-scientific-diagrams-0.1.0.zip`, `catalog.json`, and `SHA256SUMS.txt`. GitHub's available source archives contain development files and a repository wrapper; they are different from the slim installation ZIP.

For manual Release ZIP installation after publication, verify the ZIP and catalog against `SHA256SUMS.txt`, extract the single `editable-scientific-diagrams/` root, and confirm `SKILL.md` lies directly inside it. Select an unoccupied host discovery directory. Keep an existing installation and its changes as a separate backup; do not merge the extracted files over it. Ask Codex or Antigravity to reload in a new conversation and follow the verification steps above. You may ask the host to explain and carry out these steps with your chosen target; it must confirm scope and preserve existing work.

For a source ZIP or Git clone, use the repository's Code menu or `git clone https://github.com/Heinzt305/editable-scientific-diagrams.git`, then copy the complete source root into a host-recognized `editable-scientific-diagrams` directory. Git clones keep their own update workflow. Do not run the ZIP updater against a Git worktree.

After an ordinary stable Release and its matching attachments are published, script installation is available: copy `scripts/update_skill.py` outside the installation, then preview `python -B ./update_skill.py install --install-dir <chosen-parent>/editable-scientific-diagrams --source github --version 0.1.0`. The parent must exist and be outside Git worktrees. After reviewing the target and scope, repeat with `--apply`. The script installs Skill files only, never dependencies or host configuration. It refuses an occupied unmanaged target; use verified adoption or a different directory. See [upgrade and recovery](upgrade.md).
