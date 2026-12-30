# Changelog

[简体中文](CHANGELOG.zh-CN.md)

Changes are grouped by version. Publication status and release dates are recorded on [GitHub Releases](https://github.com/Heinzt305/editable-scientific-diagrams/releases).

## Unreleased

Changes after the initial version will be recorded here.

## Initial version · v0.1.0

### Added
- Bilingual Windows installation, upgrade and contribution guides, with a standalone install ZIP builder and a user-invoked updater. The updater can check a trusted catalog, install or select a stable version, and restore the previous installation.
- Standalone `editable-scientific-diagrams` Skill structure supporting both **Codex** and **Antigravity**, with separate agent host references (`references/hosts/codex.md`, `references/hosts/antigravity.md`) and user setup guides (`docs/codex.md`, `docs/antigravity.md`).
- Natural-language intake covering text, reference figures, papers, sketches, native `.drawio` files, existing `meaning` records, and scoped tasks, with proportional persistence and explicit user delegation for evidence approaches.
- Explicit opt-in single-agent execution reference (`references/single-agent.md`) alongside the default three-role multi-agent runtime (`controller`, `production`, `science`) independent of external orchestration layers.
- Local environment inspection and versioned caching (`scripts/check_environment.py`, `references/environment-and-workspace.md`) separating device facts (`environment.json`) from host-specific capability records (`hosts/<host>.json`), with fallback to `<workspace>/.scientific-figure/` and unpersisted reporting.
- Five-category configuration, built-in public defaults, and user/project preferences management (`scripts/manage_preferences.py`, `references/configuration-and-preferences.md`) with strict precedence and external task exclusion.
- Local gallery resolver (`scripts/resolve_gallery.py`) supporting the bundled Apache-2.0 starter gallery, external galleries, combined discovery, and exclusive gallery mode.
- Added worked examples on [closed-loop calibration](assets/examples/closed-loop-feedback/case.md), [section correspondence](assets/examples/section-correspondence/case.md), and [A100 resource hierarchy](assets/examples/a100-resource-hierarchy/case.md) to the eight-case starter gallery.
- Separated `tests/` regression suite runnable standalone via `python -B -m unittest discover -s tests`.

### Changed
- Stop gallery resolution on duplicate case IDs in the authorized pool. The bundled gallery tests check its reviewed revision, records, and required resources against a separate inventory.

### Retained
- Complete four-stage, three-step scientific diagram methodology (meaning separation, expression responsibilities and evidence approach, case viewing, nested blank layout reference, layout-guided draft and user direction approval, editable draw.io reconstruction, route/color/appearance polishing, semantic `p02` role palettes, matched-width native comparison, quality blocking gates, and isolated export/math/check helpers).

The initial version targets Windows in Codex and Antigravity. Check live host capabilities and tool permissions for the current task. See [installation](docs/install.md), [upgrades](docs/upgrade.md), and [upstream attribution](NOTICE.md).

- Provide the early-development v0.1.0 distribution format, explicit official GitHub source, safe asset redirects, bilingual installation and public Issue feedback. Consult GitHub Releases for publication and downloadable assets.
