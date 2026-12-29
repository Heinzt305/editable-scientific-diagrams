# Single-agent execution mode

**Opt-in only.** Multi-agent execution under [agent runtime](agent-runtime.md) is the default. Use this mode **only** when both conditions hold:

1. The user **explicitly selects** single-agent mode for the task or in active user/project preferences.
2. The governing task does **not** require multi-agent separation or forbid single-agent execution.

If a required multi-agent worker cannot be scheduled and the user has not explicitly selected single-agent mode, **stop and report**. Never silently downgrade.

## Core truthfulness boundary

In single-agent mode, one session performs all stages sequentially.

- Perform content analysis, visual concept selection, production, and verification as distinct sequential passes.
- **Disclose limitations plainly** in the plan and delivery summary: state that single-agent staged self-check was performed rather than independent multi-agent review.
- **Strictly prohibited:**
  - Never simulate separate controller, production, or scientific agents.
  - Never fabricate role handoffs, dispatch messages, session handles, multi-agent discussions, independent reviews, or multi-role agreement.
  - Never label a self-check as independent scientific verification or independent visual review.

## Preserved methodology and gates

Single-agent mode shares the exact same scientific, visual, native construction, and quality methods as [agent runtime](agent-runtime.md) (no reduced quality bar):

1. **Stage 1 — Understand and select content:** separate supported science, expression observations, explicit user requirements, and unknowns under the [meaning contract](meaning-contract.md) and [expression methods](expression-methods.md). Stop here if content planning only was requested.
2. **Stage 2 — Case viewing, blank guide, and visual draft:** select and actually view matched accepted cases from the authorized gallery ([example use](example-use.md)), render and view the blank SVG/PNG [layout reference](layout-reference.md), generate or edit the raster draft with the authorized host image capability ([visual draft](visual-draft.md)), inspect target-size pixels before full-resolution pixels, perform a separate scientific self-check pass against meaning, and **stop for explicit user direction approval** before native construction.
3. **Stage 3 — Native reconstruction and export:** build an editable `.drawio` source implementing the approved direction and repair scope ([draw.io construction](drawio-construction.md)), check structure (`scripts/check_drawio.py`), verify the [required host execution route](drawio-execution.md#required-host-execution-route) before Desktop export, inspect the target-size render before full size, and run a dedicated self-check pass against scientific claims and edit units.
4. **Stage 4 — Native polish and delivery:** refine routes, spacing, typography, and semantic `p02` palette ([native polish](native-polish.md), [semantic color](semantic-color.md)), perform [native comparison](quality-and-delivery.md#native-comparison) and [blocking-defect checks](quality-and-delivery.md#blocking-defects-and-statuses), and assemble requested deliverables while keeping `work/` intermediates separate.

## Round control, mode switching, and recovery

- Enforce the same per-step round limit (default max 2 rounds per production step: draft, reconstruction, polish), stopping early when quality is met and reporting remaining material defects as `partial` at the limit. Same-source export recovery retries remain separate from design rounds.
- Record actual round counts, approved draft version, and unresolved scientific or visual defects honestly in the task records.
- **Switching modes or resuming:** if the user switches between multi-agent and single-agent mode (where permitted by the task), or resumes across sessions/hosts/devices, carry forward the existing valid direction approval, maintained native source, drafts, actual used round counts, and every unresolved scientific disagreement or material defect. Mode switching never resets round counts or bypasses mandatory task constraints.
