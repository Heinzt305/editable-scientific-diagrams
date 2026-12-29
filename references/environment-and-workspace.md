# Environment inspection, caching, workspace layout, and recovery

Use this guide at startup, after tool/environment changes or failures, and when resuming across sessions, hosts, or devices.

## 1. First-run comprehensive check and startup cache read

Every session starts by reading the cached local inspection record before attempting heavy tool steps. When Python 3.8+ is available, run:

```text
python -B "<SKILL_DIR>/scripts/check_environment.py" --host <codex|antigravity> --workspace "<authorized-workspace-dir>"
```

- **First run (or missing/corrupt/incompatible cache):** performs a comprehensive read-only local inspection covering platform, Python version, Pillow, PyMuPDF, draw.io Desktop executable detection, standard fonts (Arial / sans-serif / Times New Roman), XeLaTeX, dvisvgm, and workspace writability, while initializing host-capability placeholders (`unknown`) for the active host.
- **Normal startup:** reuses the valid cached `environment.json` and `hosts/<host>.json` without repeating a full scan. Ordinary Skill updates do **not** invalidate the cache unless the independent `check_spec_version` increases.
- **When Python itself is missing:** the agent cannot run `check_environment.py`. Perform host-side read-only probes (shell/OS, image viewer, image generation, subagent support, basic executable lookup where permitted), explain which operations can still proceed (e.g., review-only or content planning), and tell the user how to install Python 3.8+ and Pillow without installing anything automatically.

## 2. Dependency tiers and non-intrusive boundary

| Tier | Capabilities covered | Required local/host components |
|---|---|---|
| **Basic** | Review only, content planning, XML checks | Host image viewer; optional Python 3.8+ standard library |
| **Full drawing** | Blank layout guide, visual draft, editable `.drawio`, SVG/PNG export | Basic + Python 3.8+ with Pillow, host image generation, runnable draw.io Desktop, standard sans-serif fonts |
| **Conditional** | Strict Times New Roman LaTeX math; optional SVG rasterization helper | Existing MiKTeX XeLaTeX + dvisvgm + Times New Roman font files; optional PyMuPDF |

- Report missing dependencies clearly along with what operations remain available right now.
- **Never** install software/packages, modify applications or ACLs, invoke paid APIs, or launch external binaries (such as draw.io or XeLaTeX) during environment discovery without explicit authorization.

## 3. Cache files, storage fallback, and status semantics

`scripts/check_environment.py` separates device facts from host-specific capability records and **never** writes into the read-only Skill installation directory or stores credentials/tokens:

| File | Scope |
|---|---|
| `environment.json` | Device-level local inspection facts (`check_spec_version`, `device_id`, OS/arch, Python, Pillow, PyMuPDF, draw.io, fonts, XeLaTeX, dvisvgm, missing items, dependency tiers) |
| `hosts/codex.json` | Device-bound Codex host-specific capabilities recorded by the Agent (`device_id`, image viewer, image generation, subagents, outside-sandbox export route, web access); automatically reinitialized if `device_id` changes or is missing |
| `hosts/antigravity.json` | Device-bound Antigravity host-specific capabilities recorded by the Agent (`device_id` bound identically) |

**Storage priority and write safety:**
1. Approved user-level local configuration directory (or explicit `--config-dir`), strictly outside the read-only Skill installation directory.
2. When user-level config storage is refused, blocked, or fails on actual file write/replace, automatically fall back to `<workspace>/.scientific-figure/` (also rejected if the workspace lies inside the Skill installation directory).
3. If neither location accepts the actual write of `environment.json` (and `hosts/<host>.json` when requested), return the inspection result cleanly with persistence marked `unpersisted` and inform the user that this session could not save the cache.

**Six status codes (strictly distinct):**

| Status | Meaning |
|---|---|
| `verified` | Actually executed/probed and confirmed working under live conditions (e.g., the running Python interpreter, or an export/tool actually verified by the Agent in live execution) |
| `detected` | Executable or font files located on disk by read-only lookup, not yet executed/verified live (e.g., draw.io Desktop binary found via PATH or standard directory) |
| `available` | Python package or local library confirmed importable/present by read-only inspection (e.g., Pillow, PyMuPDF) |
| `missing` | Checked and not found on this machine |
| `blocked` | Check or path access denied by sandbox or filesystem permissions |
| `unknown` | Not inspectable by the script alone (such as host-side image viewer, image generation, or subagent dispatch) until checked by the live Agent |

**Critical cache boundary:** `check_environment.py` records only verifiable local facts. Host capabilities are checked by the live Agent and may be recorded via `--record-host-cap` using a short non-sensitive summary. Never pass raw error dumps, credentials, tokens, or `key=value` secret assignments into `--reason` or `--record-host-cap` (the script rejects sensitive keys and credential-bearing strings before writing). **Cached records never replace live pre-invocation verification of host permissions, tool interfaces, model constraints, or input/output paths.**

## 4. Incremental refresh, invalidation, and switching rules

| Trigger | Behavior | Command |
|---|---|---|
| Same device, normal restart or normal Skill update | Reuse `environment.json` and `hosts/<host>.json` | Default startup call |
| Same device, switching host (e.g., Codex ↔ Antigravity) | Reuse `environment.json`; load or initialize the new `hosts/<host>.json` | `--host <new-host>` |
| Same device, switching workspace | Reuse `environment.json`; check read/write access on the new workspace | `--workspace <new-dir>` |
| Different device (`device_id` changed) | Re-initialize `environment.json` **and** any stale device-mismatched `hosts/<host>.json` automatically | Automatic on startup |
| User installed or changed one tool (e.g., draw.io, Pillow, XeLaTeX) | Recheck only that component while preserving other entries | `--check drawio` (or `pillow`, `pymupdf`, `fonts`, `xelatex`, `dvisvgm`, `python`) |
| Tool invocation failed at runtime | Invalidate that item with a short non-sensitive summary so the next check re-verifies it | `--invalidate drawio --reason "<short non-sensitive summary>"` |
| Independent `check_spec_version` upgraded | Automatically rebuild cache and record rebuild reason | Automatic on startup |
| Cache JSON corrupted, missing required fields, or non-UTF-8 | Safely rebuild the affected device or host cache file and report recovery | Automatic on startup |
| User requests full recheck | Re-run full device inspection | `--refresh` |

## 5. Read-only installation dir, workspace separation, and cross-session recovery

- **Read-only installation directory:** treat `<SKILL_DIR>` as strictly read-only during diagram runs. Never write caches, temp files, `.pyc` files, or task outputs inside the Skill directory.
- **Output layout:** honor any user- or task-specified output path. Otherwise write into an authorized task directory that separates final deliverables at the task root from intermediate artifacts under `work/`:
  - Task root (deliverables): `figure.drawio`, `figure.svg`, `figure.png`, `target-size-preview.png`, `caption-and-text.md`, `semantic-plan.md` (only those requested/reached).
  - `work/` (intermediates & provenance): `meaning.md` (when persisted), `layout-plan.json`, `layout-reference.{svg,png}`, draft prompts and versions (`draft-v01.png`, previews), native candidates (`native-v01.drawio`, renders), `.drawio-runtime/` logs, and controller-private `work/control/iteration-state.md` plus role assignments.
  - Never overwrite an existing maintained native source, draft, approval record, or previous candidate; version every revision.
- **Cross-session, cross-host, and cross-device recovery:**
  - Recover state from durable files—`meaning.md` (or confirmed scientific brief), `semantic-plan.md`, controller-private `iteration-state.md` (round counts and active step), `caption-and-text.md`, approved draft image/decision, and the latest maintained `.drawio` source with matching renders. Do not invent redundant parallel state files.
  - When resuming on a new host or device, **first** verify the latest artifact versions, scientific basis, approval scope, used round counts, and unresolved issues from files, **then** re-verify live capabilities on the current host/device (re-running or updating `check_environment.py`). Treat previous session handles (`conversationId` / thread IDs) as historical trace metadata only; never assume an old handle is resumable across hosts or devices.
