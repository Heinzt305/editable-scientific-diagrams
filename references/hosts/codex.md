# Codex host runtime operations

Load this card only when executing in **Codex**. Always verify against the live session's actual tool interfaces; do not copy paths or probe conclusions from another machine or host.

## Shell and command syntax

- Confirm the active shell and version in the current session (for example PowerShell 7 / `pwsh` on Windows, or POSIX shell on Linux/macOS) before running helper scripts.
- Run Python scripts with `python -B` (or `python3 -B`) so bytecode caches are not written into the Skill installation directory or workspace.

## Fresh-context subagents and continuity

- **First assignment (no parent history):** launch each required worker role (production or science) in a fresh context without parent conversation history (e.g., `collaboration.spawn_agent` with `fork_turns="none"` or the live Codex equivalent). Pass only the scoped assignment, allowed inputs, and exclusive output directory.
- **Continuity:** record each worker's host-returned session handle only in the controller's private dispatch record (`iteration-state.md`). Resume the recorded worker for later stages, discussions, or repairs using `collaboration.followup_task` / `send_message` (or the live continuation handle).
- **Missing capability:** if subagent dispatch is unavailable and the user has not explicitly selected [single-agent mode](../single-agent.md) (or the task forbids single-agent mode), stop and report. Never simulate workers or silently downgrade.

## Role tool boundaries

- Separate **drawing** and **web-access** permissions:
  - Grant image generation only to an authorized production image assignment.
  - Keep web lookup (`web__run` or equivalent) disabled unless explicitly authorized for a named role and scope.
- Scientific workers receive read-only access to their assigned inputs and must not edit native sources or call drawing tools.
- Production is the sole writer of the native source during its assignment and writes only to its exclusive output directory.

## Model selection and verification

- By default (when neither the user nor the task constrains models), host-provided model inheritance and sharing are allowed.
- When exact models, reasoning effort (`reasoning_effort`), or model separation are required:
  1. Verify available models and reasoning options through the host's model-listing capability (e.g., `list_agent_models`) before dispatch.
  2. Pass explicit `model` and `reasoning_effort` parameters at launch and verify them on continuation.
  3. Stop affected work and report if a required selection or separation cannot be applied or verified. Record undisclosed backend identity as `unknown` only when no unresolved identity/separation constraint applies.

## Viewing images and PDFs

- Use Codex's image-viewing capability (e.g., `tools.view_image`) with resolved absolute local paths.
- Opening XML, SVG text, filenames, or prose notes is not visual inspection. Always inspect target-size previews before full-resolution images.

## Visual draft generation and references

- **Two-stage verification:**
  1. *Before dispatch:* verify from host configuration or the current task's tooling/environment record that the image-generation route (e.g., `image_gen__imagegen`) and required read/write permissions are available.
  2. *After production starts and before generating:* verify the actual live drawing interface exposed inside the worker session, read access to the viewed blank `layout-reference.png` (and any authorized edit target), and persistence/copy-back access to the worker's exclusive output directory.
- Pass the viewed blank layout PNG via the tool's supported reference-image parameter (e.g., `referenced_image_paths`), identifying it explicitly as a blank layout-only guide. Persist returned images to the exclusive output directory (or copy host-managed output while leaving the managed source intact). Record undisclosed image model or seed as `unknown`. Never substitute code-drawn drafts or unapproved external APIs/CLIs.

## Outside-sandbox execution (draw.io Desktop and conditional TeX)

- Follow [draw.io execution](../drawio-execution.md#required-host-execution-route) from the very first launch (including probes, previews, exports, and retries):
  - Request standalone command authorization outside the terminal sandbox (e.g., `exec_command` with `sandbox_permissions="require_escalated"` and a clear `justification`), scoped strictly to `python -B <skill>/scripts/export_drawio.py`, task-local source/output, and a task-local runtime directory.
  - Never chain unrelated preparation or post-processing steps into the escalated command. Keep Electron's own sandbox enabled (`--no-sandbox` is forbidden).
- Apply the same standalone outside-sandbox authorization rule to `scripts/render_tnr_math.py` only when strict Times New Roman LaTeX math is requested and confirmed external TeX binaries, fonts, or TeX auxiliary databases are blocked by the default terminal sandbox; keep ordinary permissions otherwise.
- Keep environment cache records in `hosts/codex.json` free of credentials or authorization tokens, and never treat a cached status as live authorization for a new command.
