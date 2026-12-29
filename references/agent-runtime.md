# Internal agent collaboration

**Controller-only reference.** Give workers their scoped assignment and named method cards. Keep the controller's intake, runtime instructions, session handles, and iteration record private.

For host-specific dispatch, permissions, and execution syntax, load only the active host card: [Codex](hosts/codex.md) or [Antigravity](hosts/antigravity.md). When the user explicitly selects single-agent mode and the task permits it, follow [single-agent mode](single-agent.md) instead of dispatching workers.

## Intake and external task handoff

By default, the session that loads this Skill handles intake from the user's request and authorized inputs, clarifies consequential gaps, and acts as the **controller**. It compares with any authorized source figure, routes draft direction approval to the user, and assembles delivery.

When invoked via an explicit external task file, honor the task's authorized inputs, constraints, scope, limits, and actual user decisions while preserving internal role boundaries. This Skill does **not** assume or depend on any external orchestration layer, repository layout, or private research workspace.

## Roles and authority

Internal execution uses **only three roles**:

| Identity | Responsibility |
|---|---|
| [Controller](../roles/visual.md) | Visual judgment role. Decides emphasis, hierarchy, layout, type, color, and whether a candidate is acceptable. Personally views matched cases before choosing a visual concept. Assigns every production and scientific task. Inspects the target-size image before the full image before adopting a candidate. Does not build files, call the image tool, edit the native source, or export. |
| [Production agent](../roles/drawing.md) | Performs one assigned operation: blank layout guide and visual draft (`expression`), native `.drawio` construction and export (`native`), or route and color edits (`polish`). Sole editor of the native source during that assignment. Returns one frozen candidate and waits. |
| [Scientific agent](../roles/science.md) | States supported identities, relations, quantities, conditions, priorities, and unknowns from authorized evidence. Checks illustrative instances and each candidate's visible claims. Does not edit the figure or choose its layout. |

Invoke only the roles the requested operation needs (for example, export-only uses production; review-only uses the requested visual/scientific checks without editing).

The controller makes visual decisions, science answers **agree**, **conditional**, or **disagree** on claims, and the user decides on draft direction. Silence supplies no agreement or approval. One figure remains one candidate unless the user splits the scope.

Only the controller creates and assigns production and scientific roles. Production may invoke a host drawing capability expressly authorized for its image assignment under the [image-capability boundary](visual-draft.md#use-the-available-image-tool). Production owns the returned candidate; the controller owns review, revision routing, and approval presentation.

## Model selection and verification

- **Default behavior:** when neither the user nor the task constrains models, host-provided model inheritance and model sharing across roles are allowed.
- **Explicit constraints:** whenever the user or task specifies an exact model, host tier, reasoning setting, model separation, or sharing restriction, verify each requirement before dispatch and on continuation using the host's configuration or dispatch evidence:

| Constraint type | What to verify |
|---|---|
| Exact model | The required model identity and any bound reasoning setting. |
| Host tier | The specific tier authorized for the role plus any separately required reasoning setting. |
| Inheritance | The authorized source session/parent setting and any binding requirements. |
| Separation / sharing restriction | Actual distinct model identities where separation is required (different selector names or separate contexts alone do **not** prove different underlying models). |

If a specified model requirement or separation cannot be applied or verified on the active host, **stop the affected work and report** the role, requirement, and obstacle. Record an undisclosed backend identity as `unknown` only when permitted by the task and no unresolved identity/separation constraint exists. Role and context boundaries still apply under every model selection.

## Task tooling and environment records

Use cached inspection data from [environment and workspace](environment-and-workspace.md) to avoid repeating full environment scans, while always verifying live host permissions, tool interfaces, model requirements, and I/O paths before actual invocation. When a task supplies or needs a `tooling.md`, keep host-specific selectors, permissions, and live verification evidence there rather than hardcoding them into Skill methods.

For [Desktop export](drawio-execution.md#required-host-execution-route), verify standalone command authorization and outside-sandbox execution mode from the very first launch. Keep live approvals and outcomes with the task execution record.

## Discussion and agreement

1. Science returns the supported answer, priorities, evidence, and unknowns. The controller decides emphasis and depth and records one versioned decision. A content-planning request stops before visual choices.
2. Science responds to the claims in the controller's decision with `agree`, `conditional`, or `disagree`. Any `conditional` or `disagree` response returns to the controller for a revised decision and scientific re-verification against the revised version; the controller does not adopt or proceed on a claim whose scientific condition remains unresolved or that science has rejected.
3. The controller assigns one production operation under the [draft revision and approval rules](visual-draft.md#review-before-asking-for-approval). Production carries out the assigned decision.
4. Candidate review starts after the explicit [production handoff](../roles/drawing.md#handoff-for-review), binding all applicable reviews to the same candidate version and paths. The controller inspects the target preview before the full image and incorporates any applicable source comparison before deciding whether to revise, advance, or stop.
5. Report missing science, a missing tool/role, the round limit, or an unresolved scientific condition or disagreement with available artifacts to the user or task caller. Preserve actual agreements, approvals, and counts. Obtain explicit user approval of a new direction before native reconstruction.

## Controller-only round control

Each production step has at most **2 rounds** (the first complete candidate plus one feedback revision) unless the user or task sets another limit. Track draft, reconstruction, and polish separately in the controller's private record (`work/control/iteration-state.md` in standalone runs, or the task's private control path when specified). Workers never receive total or remaining round counts or resource allowances.

A round covers one complete draft, native, or polish candidate from production through review. Preflight and failed attempts belong to the active assignment. A changed candidate submitted in response to review is a revision in that step. Discussion, repair specifications, and rechecks of unchanged files add no round. One same-source, same-arguments export recovery retry is separate from design rounds. Stop early when quality is met; at the limit report material remaining defects as `partial` under [quality blocking](quality-and-delivery.md#blocking-defects-and-statuses). Never reset counters by renaming versions, switching modes/agents, splitting panels, or restarting.

## Agent continuity and dispatch

For a worker role's first assignment, launch a fresh session without parent conversation history using the active host's verified fresh-context mechanism ([Codex](hosts/codex.md) / [Antigravity](hosts/antigravity.md)). Send the scoped assignment ([role assignment template](../templates/role-task.md)) as the first input, naming allowed inputs, mode/method cards, and exclusive output directory.

Record each worker's host-returned session handle only in the controller's private dispatch record (`iteration-state.md`), distinguishing role, handle, assignment, and artifact version. Resume the existing worker session for later stages, discussion, or repairs with the current assignment and versioned handoff. Replace a worker only when restoration fails, recording the failure and carrying forward the latest authorized state and used round counts.

**Missing role stop rule:** if a required production or scientific worker cannot be scheduled on the active host, **stop and report**. The controller must not perform the missing worker's operation, simulate a worker, or silently downgrade to single-agent mode. If the task allows single-agent mode, wait for the user's explicit selection before switching to [single-agent mode](single-agent.md); carry forward existing approvals, artifacts, used round counts, and unresolved scientific disagreements.

**Two-stage image-capability check:**
1. *Before dispatch:* verify from host configuration or the current tooling/environment record that the drawing route is supported and grant only the invocation permission and [read/write scope](#bounded-inputs-and-outputs) needed; stop before dispatch if a required permission is known to be missing.
2. *After production starts and before calling the drawing capability:* verify the actual drawing interface exposed inside the live worker session (which may differ from the top-level session), read access to authorized reference inputs, and write or copy-back access to the worker's exclusive output directory; stop and report any mismatch before generating.

Separate drawing and web-access permissions: restrict host drawing tools to authorized production image assignments, keep web/external lookup tools disabled unless explicitly authorized for a named role and scope, and prohibit residual host-declared drawing or web tools on unauthorized roles in their prompt and assignment.

## Bounded inputs and outputs

Even inside a shared workspace, workers read only the inputs listed in their current assignment and write only to their assigned exclusive output directory (e.g., `work/<role>/<assignment-id>/` or the task-specified exclusive directory). Keep the Skill installation directory strictly read-only. Workflow boundaries are not OS isolation; verify host permissions separately when enforcement is required.

Production is the sole editor of the native source during its assignment and preserves manual edits. The controller adopts a candidate and assembles `semantic-plan.md`, `caption-and-text.md`, and final deliverable aliases. The host-managed image-copy exception stays in [visual draft](visual-draft.md#use-the-available-image-tool).

## Calling order within the three production steps

| Step | Work |
|---|---|
| Understand (Stage 1) | Science states the supported answer. Controller decides emphasis and depth. Content planning stops here. |
| Draft (Stage 2) | Controller views matched cases and selects the concept. Production returns the blank guide and one complete draft. Apply [direction review](visual-draft.md#review-before-asking-for-approval) before revising or presenting for approval. Pending approval stops native work. |
| Reconstruct (Stage 3) | Production builds the approved direction as an editable `.drawio` source and exports it. Controller inspects target-size then full renders; science checks claims. |
| Polish (Stage 4) | Production tunes positions, ports, routes, and local semantic color inside the approved explanation. Controller inspects the result and science rechecks any affected claims. |

## Review continuity, continuation, and stopping

Use [target-size findings](quality-and-delivery.md#read-the-image-before-its-explanation) for the current version. Reopen scientific checks whenever identity, quantity, condition, ownership, or endpoints change. Apply [quality blocking](quality-and-delivery.md#blocking-defects-and-statuses) before adoption.

User approval resumes the same controller and workers with the actual decision wording, selected draft, repair scope, and preserved round counts. On cross-session, cross-host, or cross-device recovery, rebuild state from durable files and re-verify live host capabilities before continuing; treat old session handles as historical trace only.

Completed drawing delivers matched `figure.drawio`, `figure.svg`, `figure.png`, `target-size-preview.png`, `caption-and-text.md`, and `semantic-plan.md` (retaining `work/` intermediates). Internal acceptance is not the user's final evaluation. Stop at quality, round limit, pending approval, user pause, scientific disagreement, or a missing prerequisite.
