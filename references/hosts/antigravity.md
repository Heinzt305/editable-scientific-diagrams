# Antigravity host runtime operations

Load this card only when executing in **Antigravity**. Always verify against the live session's actual tool interfaces; do not copy paths or probe conclusions from another machine or host.

## Shell and command syntax

- On Windows, Antigravity's shell is typically **Windows PowerShell 5.1** (verify actual shell/OS in the current session):
  - Do **not** use `&&` or `||` command chaining; separate statements with `;` and check `$LASTEXITCODE` or `$?`.
  - Do not assume POSIX utilities (`head`, `tail`, `grep`, `rm -rf`); use PowerShell cmdlets or `python -B`.
- Run Python scripts with `python -B` so bytecode caches are not created in the Skill installation directory or workspace.

## Fresh-context subagents and continuity

- **First assignment (no parent history):** create project worker roles with `define_subagent` and launch each fresh worker session with `invoke_subagent` using `Workspace="inherit"` (which shares the workspace filesystem without passing parent conversation history).
- **Prohibited modes:** do **not** use `swarm` (shared message board or `fork`) for diagram controller/production/science roles.
- **Continuity:** record each worker's returned `conversationId` only in the controller's private dispatch record (`iteration-state.md`). Resume the existing worker session for later stages, discussion, or repairs using `send_message(Recipient=<conversationId>)`.
- **Missing capability:** if subagent dispatch cannot be scheduled and the user has not explicitly selected [single-agent mode](../single-agent.md) (or the task forbids single-agent mode), stop and report. Never simulate workers or silently downgrade.

## Role tool boundaries and residual tool controls

Grant only the host tool capabilities each role requires:

| Role | Recommended `define_subagent` flags | Mandatory prompt / assignment prohibitions |
|---|---|---|
| Controller (if spawned separately by an external task) | `EnableWriteTools=true`, `EnableSubagentTools=true` | Does not draw, call image generation, edit native source, or export; web lookup disabled unless explicitly authorized |
| Production agent | `EnableWriteTools=true`, `EnableSubagentTools=false` | Image generation allowed **only** for authorized image assignments; web lookup disabled unless explicitly authorized |
| Scientific agent | `EnableWriteTools=false`, `EnableSubagentTools=false` | Read-only scientific inspection; explicitly prohibit drawing and web lookup tools |

- **Residual host-declared tools:** Antigravity may still expose declarations such as `generate_image` or `search_web` inside `define_subagent` sessions even when write/subagent tools are disabled. Manage drawing and web-access permissions **separately**: restrict drawing tools strictly to authorized production image assignments, keep web lookup (`search_web` / `browser`) disabled unless explicitly authorized for a named role and scope, and explicitly forbid unauthorized roles from calling residual host-declared tools in their role prompt and assignment.

## Model selection and verification

- Antigravity `invoke_subagent` selects host **tiers** (`inherit`, `pro`, `flash`, `flash_lite`) and does not expose an exact backend model list or per-subagent reasoning parameter.
- By default (when neither the user nor the task constrains models), host-provided inheritance and sharing are allowed.
- When a task explicitly requires an exact model ID, a specific reasoning setting, or verified model separation that Antigravity's tier interface cannot prove, stop the affected work and report the obstacle. Record undisclosed backend identity as `unknown` only when permitted by the task.

## Viewing images and PDFs

- Use `read_file` with resolved absolute local paths to inspect PNG, JPEG, and PDF files natively.
- Always inspect the target-size preview before the full-resolution image. Reading filenames, XML, or prose is not visual inspection.

## Visual draft generation and references

- **Two-stage verification:**
  1. *Before dispatch:* verify from host configuration or the current task's tooling/environment record that the host supports image generation and that the worker has required read/write access.
  2. *After production starts and before generating:* verify the **actual drawing interface exposed inside the live worker session**—in Antigravity, a `define_subagent` worker may expose a direct `generate_image(Prompt, ImageName, AspectRatio, ImagePaths)` tool rather than a top-level built-in `image-generator` subagent. Also verify read access to the viewed blank `layout-reference.png` (and any authorized edit target) and copy-back access to the worker's exclusive output directory.
- Pass authorized reference images directly via the supported parameter (e.g., `ImagePaths`) and respect supported `AspectRatio` options. When output lands in a host-managed directory, copy it into the worker's exclusive output directory under a versioned name while keeping the managed original intact. Record undisclosed model/seed as `unknown`. Never substitute code-drawn drafts or external CLIs/APIs.

## Outside-sandbox execution (draw.io Desktop and conditional TeX)

- Under Antigravity's default workspace sandbox, binaries or auxiliary databases outside the workspace (such as `draw.io` or MiKTeX) may fail even read-only existence checks (`Access is denied`).
- Follow [draw.io execution](../drawio-execution.md#required-host-execution-route) from the first launch: run `python -B <skill>/scripts/export_drawio.py ...` as a **single standalone command** with `BypassSandbox: true`, scoped strictly to the export command, task-local source/output, and task-local runtime directory. Never chain unrelated preparation or post-processing steps into a `BypassSandbox: true` command. Keep Electron's own sandbox enabled and keep all other editing/checking under `BypassSandbox: false`.
- Apply the same standalone `BypassSandbox: true` rule to `scripts/render_tnr_math.py` only when strict Times New Roman LaTeX math is requested and default sandbox execution is blocked by external TeX binaries, fonts, or TeX databases.
- Keep environment cache records in `hosts/antigravity.json` free of credentials or authorization tokens, and never treat a cached status as live authorization for a new command.
