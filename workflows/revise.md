# Revise, review, polish, export, or resume a scientific figure

Use the authorized scope from [Start from the request](../SKILL.md#start-from-the-request) and load only the relevant [reading stages](../SKILL.md#four-reading-stages). Check cached [environment status](../references/environment-and-workspace.md) and active [preferences](../references/configuration-and-preferences.md) proportionately to the requested operation.

In default multi-agent mode, the controller assigns edits to production, scopes any needed scientific checks, preserves the maintained native source and selected feedback, and manages handoffs and round control under [agent runtime](../references/agent-runtime.md). When single-agent mode is explicitly selected and permitted, execute the applicable stages sequentially under [single-agent mode](../references/single-agent.md).

## 1. Resolve source and scope

Resolve the request and current authorized artifacts. Review-only work starts with target-size pixels under [quality](../references/quality-and-delivery.md#read-the-image-before-its-explanation), then checks full pixels, science, and relevant native source only when supplied or authorized. Editing or exporting starts from the maintained native `.drawio` source and matching render; preserve manual edits and stable IDs and never substitute a stale builder script. Resolve any ambiguous source or feedback target before editing.

| Request | Route and exemptions |
|---|---|
| Review only | Needed visual/scientific checks at stage 4 image-first inspection; no source writer, forced example viewing, or draft. Disclose prior involvement (and single-agent self-check if applicable). |
| Export only | Production in native mode at stage 3 execution and artifact checks; no forced visual review, redesign, polishing, or draft/approval. |
| Wording / technical repair preserving expression | Production in native mode plus affected scientific/visual checks; no forced case viewing, draft, or general polishing. |
| Redesign / expression restructuring | [Develop and approve the direction](#2-develop-expression-when-needed) before native editing, polishing, and final review. |
| Resume authorized direction or repair | Continue at stage 3 with the identified draft and actual decision, or at the authorized current stage with existing source, counts, and unresolved issues. |
| Route / color / appearance polishing | Production in polish mode with current native source and applicable reviews at stage 4; preserve scientific/explanatory structure and user-fixed requirements. No fresh raster draft merely for connected placement or palette tuning. |

Changing a scientific relation, the main hierarchy, or the explanatory organization is **restructuring**, even through a small source edit. For an approved direction, use the [correction boundary](../references/visual-draft.md#reconstruct-and-compare) to distinguish a clearer local cue for an existing relationship from a new explanation. A narrow wording or export task does not authorize general polishing.

## 2. Develop expression when needed

Recover the supported answer using [visual structure](../references/visual-structure.md). Distinguish incorrect science, weak content selection, and ineffective encoding; never alter a confirmed scientific fact to justify cleaner geometry.

For restructuring, follow [creation stages 1–2](create.md#1-understand-and-select-content) through case viewing, layout guide, visual draft, scientific review, and explicit user direction approval. If the current preview serves as an authorized edit target, distinguish its role from the blank layout guide and scientific evidence. Preserve unrelated edits and facts.

## 3. Edit and export

Read [draw.io construction](../references/drawio-construction.md). Preserve a recoverable base and versioned candidates in `work/`; update affected labels, routes, and bounds together while keeping unaffected content and stable IDs intact. Reconstruction implements the actual accepted direction and repair scope under the [correction boundary](../references/visual-draft.md#reconstruct-and-compare). Removing a box does not remove its scientific duty or authorize inventing hardware or partitions.

Verify the [required host execution route](../references/drawio-execution.md#required-host-execution-route) before any Desktop export. Keep source and renders matched; never overwrite an existing destination, rerun a stale builder over manual edits, introduce a competing editable SVG, or alter host environments.

## 4. Inspect and deliver

For a reconstruction or polishing request, perform [native polishing](../references/native-polish.md) after scientific and native structure are checked. Use [quality and delivery](../references/quality-and-delivery.md), including [native comparison](../references/quality-and-delivery.md#native-comparison) and [repair handoff](../references/quality-and-delivery.md#repair-and-maintenance) when applicable. Assign further candidates only within controller round control, retaining versioned source/renders and reporting material unresolved defects as `partial` at the limit. Review-only and export-only tasks keep their narrower scope. Structural checks and successful export do not establish expression acceptance.

Verify the base has not changed before promoting final deliverables. Assemble only requested/reached artifacts and update `semantic-plan.md` and `caption-and-text.md` accurately. Keep execution completion, expression readiness, and final user evaluation separate; stop when the requested scope is complete.
