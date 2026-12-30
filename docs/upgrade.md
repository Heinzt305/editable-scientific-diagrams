# Upgrade and resume

[简体中文](upgrade.zh-CN.md) · [Home](../README.md)

## Update a stable ZIP installation

The package includes an [independent updater](../scripts/update_skill.py). The official GitHub route is described below and requires a published ordinary stable Release with its matching catalog and attachments; direct and offline catalogs remain supported. Ordinary diagramming runs use local files. The updater reads a source only when you explicitly choose `--source github`, a trusted local catalog or a direct HTTPS catalog. A local catalog and its adjacent ZIP work offline. Checksums verify the ZIP against that catalog, so establish trust in the catalog's publisher first.

Finish or pause active tasks. Copy `scripts/update_skill.py` from the full source or unpacked installation ZIP to a location outside the Skill folder. Run the copy with Python 3.8+ from your workspace. Set `$install` to the intended Skill location and `$catalog` to the supplied catalog. The install parent must already exist.

```powershell
$install = '.agents/skills/editable-scientific-diagrams'
$catalog = 'releases/catalog.json'
python -B ./update_skill.py check --install-dir "$install" --source "$catalog"
python -B ./update_skill.py install --install-dir "$install" --source "$catalog" --apply
python -B ./update_skill.py upgrade --install-dir "$install" --source "$catalog" --apply
python -B ./update_skill.py upgrade --install-dir "$install" --source "$catalog" --version 0.1.0 --apply
python -B ./update_skill.py rollback --install-dir "$install" --apply
```

Choose one operation for your situation. Omit `--apply` from install, upgrade, or rollback to see the selected version and scope first. Upgrade defaults to the highest stable version in the catalog and preserves a newer installed version. Supply `--version` to pin a catalog version, including the version from a previous check. The updater checks required workflows and resources as well as the archive and file manifest before and after replacement. After a successful upgrade, verify that the host loads the intended copy in a new conversation, for example with a meaning-only request.

If you manually extracted a stable release ZIP, register it before its first managed check or upgrade. Run `python -B ./update_skill.py adopt --install-dir "$install" --source "$catalog" --apply`. This compares the existing files and release manifest with the trusted catalog's ZIP for the installed version and registers a match without replacing the files. Use `--version` to specify that exact version explicitly.

The updater stores the verified version and manifest identity for the current installation and any preceding backup in a sibling update directory. Keep that directory for future checks and rollback. Use `rollback` to restore the preceding version. If a lock or interruption is reported, close active file users and check `recover --install-dir "$install"`. If recovery is available, use the same command with `--apply`. If the updater reports local file changes or extra files, keep them and use a separate installation directory or restore the verified source before retrying. Store preferences, caches, external galleries, and research materials outside the Skill folder.

## Change a source, Git, or preview copy

Follow the [installation steps](install.md) for a new local copy and retain a backup of the previous one and any local changes. Git checkouts follow your usual Git workflow. A preview can be opened from a separate directory for local testing.

## Resume a task

1. Identify the scientific brief or `meaning.md`, current `semantic-plan.md`, approved draft and direction, latest maintained `.drawio`, and its matching renders. Recover remaining issues and actual used rounds from the saved task state.
2. Confirm that the recorded approval covers the next action. For same-scope maintenance, retain the relevant scientific basis and edit a new version of the source. If the science or intended explanation changed, establish the revised scope and obtain approval for a new direction before rebuilding.
3. On another device or host, use the durable files to recover state and re-verify environment and live capability. A saved conversation handle is specific to its previous host/session.
4. Deliver requested final artifacts in the task output directory. Keep approved drafts, layout guides, earlier candidates, and intermediate notes under the versioned run history or `work/`. [Workspace and recovery reference](../references/environment-and-workspace.md#5-read-only-installation-dir-workspace-separation-and-cross-session-recovery)

## Official GitHub Release source

`--source github` selects only `https://github.com/Heinzt305/editable-scientific-diagrams`. If no matching published ordinary stable Release exists, it reports an unavailable source. With no `--version`, it requests GitHub's latest published ordinary stable Release, excluding drafts and prereleases. `--version 0.1.0` pins that tag. The catalog and both matching attachments are bound to the same Release, with strict filename, version, size and digest checks. Only HTTPS and the official GitHub asset CDN destinations are allowed, with a bounded, checked redirect chain. Generic direct HTTPS catalogs still reject redirects; local catalogs remain available offline.

Use `python -B ./update_skill.py check --install-dir "$install" --source github` to request a version check. It reports version and scope without changing the installation. To install or upgrade, preview the corresponding command and add `--apply` only after authorization. Daily startup, drawing and local environment checks never check online automatically. The first cross-version upgrade and rollback are validated locally; real online cross-version verification waits for a later useful Release.
