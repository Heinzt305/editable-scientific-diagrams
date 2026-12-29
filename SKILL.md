---
name: editable-scientific-diagrams
description: Create, redesign, review, polish, and maintain editable scientific diagrams for papers and technical reports (draw.io native source with source-matched SVG and PNG export). 适用于科研绘图、论文配图、方法示意图、架构与数据流图、论文插图重绘及可编辑 draw.io 修改与审查。
license: Apache-2.0
---

# Editable Scientific Diagrams / 可编辑科研示意图

Create, redesign, review, polish, and maintain editable scientific diagrams grounded in the reader's question and supported science. Follow the three-step production workflow (**layout-guided visual draft & direction approval → native editable draw.io construction → route/color/appearance polishing & delivery**) across four reading stages, while keeping narrower operations scoped to their exemptions.

## Start from the request

Accept natural-language requests and any authorized combination of: plain text descriptions, reference figures, papers or technical documents, hand-drawn sketches, existing native `.drawio` files, existing `meaning` records, or scoped task files. Do not require users to fill out project templates before starting.

1. **Check environment and preferences first.** Read or initialize the cached local inspection through [environment and workspace](references/environment-and-workspace.md) (`scripts/check_environment.py`) and load active defaults/preferences under [configuration and preferences](references/configuration-and-preferences.md) (`scripts/manage_preferences.py`). Honor mandatory task constraints and host permissions above all preferences; external tasks may exclude personal and project preferences.
2. **Identify the operation and scope.** Support content analysis, content planning only, review only, wording or technical repair preserving expression, native polishing, export only, resuming an approved direction or repair, and full creation or redesign.
3. **Establish meaning proportionately.** Keep supported scientific facts, source-presentation observations, explicit user requirements, and unknowns separate under the [meaning contract](references/meaning-contract.md). For every new drawing or expression restructuring—whether meaning stays in conversation or is saved to a standalone `meaning.md`—run the meaning-only coverage and knowledge-priority check before drafting, and separately record [explanation responsibilities and evidence approach](references/expression-methods.md) (representative instance, abstract relationships, explicit combination, or explicit user delegation for the current task). Ask only about consequential gaps that authorized inputs cannot resolve. Use conversation for simple requests; save a standalone `meaning.md` when the task is complex or must resume across sessions. Local expression-preserving maintenance remains exempt and checks only the relevant scientific basis.
4. **Apply scoped task inputs when supplied.** When invoked with an explicit task file, honor its authorized materials, scope, limits, and actual user decisions without requiring awareness of any external repository or orchestration workflow.

## Roles and execution modes

By default, the session that loads this Skill acts as the **controller** and orchestrates only three internal roles under [agent runtime](references/agent-runtime.md): [controller](roles/visual.md) (visual judgment, case viewing, decisions, adoption), [production agent](roles/drawing.md) (sole builder/editor for the assigned operation), and [scientific agent](roles/science.md) (scientific coverage and claim verification). Invoke only the roles the requested operation needs.

- **Multi-agent default.** Production and scientific workers start in fresh sessions without parent conversation history, with bounded inputs, exclusive outputs, and explicit tool permissions. Model inheritance and sharing provided by the host are allowed by default unless the user or task sets exact model, tier, reasoning, or separation constraints.
- **Explicit single-agent option.** Single-agent execution is allowed **only** when the user explicitly selects it and the task permits it; follow [single-agent mode](references/single-agent.md). Perform staged self-checks honestly, disclose single-agent limitations, and never simulate roles, dispatch, discussion, independent review, or multi-agent agreement.
- **Stop on missing prerequisites.** If a required role, tool, model requirement, or matched viewable example is unavailable, stop and report the obstacle. Never silently downgrade from multi-agent to single-agent.

## Select the workflow

Load host-specific mechanics only for the active host: [Codex host guide](references/hosts/codex.md) or [Antigravity host guide](references/hosts/antigravity.md).

| Request | Entry / boundary |
|---|---|
| New drawing or redesign | [Create](workflows/create.md), stages 1–4 |
| Analysis or content planning only | [Create](workflows/create.md), stage 1; stop before visual choices |
| Review only, export only, wording/technical repair, native polish, or resume | [Revise](workflows/revise.md); review starts from target pixels, editing/export from the maintained native source |
| Extract or normalize scientific meaning | [Meaning contract](references/meaning-contract.md#build-and-check-meaning-before-freezing); no prescribed layout |
| View, save, update, or reset preferences | [Configuration and preferences](references/configuration-and-preferences.md) |
| Inspect or refresh local environment | [Environment and workspace](references/environment-and-workspace.md) |

## Four reading stages

Four reading stages support the three production steps: stage 1 establishes content, stage 2 develops the layout-guided visual draft and obtains direction approval, stage 3 reconstructs and exports the editable native source, and stage 4 tunes routes, semantic palette, and finish before delivery.

| Stage | Load at this stage / trigger | Result |
|---|---|---|
| 1. Understand and select content | Authorized scientific evidence, user requirements, active preferences, selected workflow; [meaning contract](references/meaning-contract.md) and [visual structure](references/visual-structure.md) as needed | Supported answer, knowledge priorities, consequential depth choices, invariants, and unknowns |
| 2. Plan layout, develop and approve expression | [Expression methods](references/expression-methods.md), [example use](references/example-use.md), [starter gallery](assets/examples/index.md) (or task-authorized gallery), selected case records/images, [structural expression](references/structural-expression.md), [layout reference](references/layout-reference.md), and [visual draft](references/visual-draft.md) | Blank SVG/PNG layout guide, complete raster draft, target/full review, and user direction decision |
| 3. Reconstruct / export | [Draw.io construction](references/drawio-construction.md), [draw.io execution](references/drawio-execution.md), and [native comparison](references/quality-and-delivery.md#native-comparison) | Editable `.drawio` implementing the approved direction and repair scope, plus matched renders |
| 4. Tune routes / palette / finish / deliver | [Native polish](references/native-polish.md), [semantic color](references/semantic-color.md), and [quality and delivery](references/quality-and-delivery.md) | Refined native figure, matched-width comparison, and requested artifacts |

**Reading contract:** load support at its stage and actual trigger rather than recursively preloading all linked files. Reuse valid readings within the same context; recover affected evidence after restart, compaction, or known changes. Keep the Skill installation directory read-only at runtime.

## Conditional support

Load these cards in stage 2 when the relation applies, and revisit in stage 4 only for a relevant finding. A card is not a required panel.

| Trigger | Support |
|---|---|
| First run, tool change, failure, or workspace/host/device switch | [Environment and workspace](references/environment-and-workspace.md) |
| Setting defaults, preferences, or precedence conflicts | [Configuration and preferences](references/configuration-and-preferences.md) |
| Active host mechanics (dispatch, tools, permissions, export route) | [Codex](references/hosts/codex.md) or [Antigravity](references/hosts/antigravity.md) |
| User explicitly selects single-agent mode (when permitted) | [Single-agent mode](references/single-agent.md) |
| Extracting meaning or resolving missing/conflicting scientific scope | [Meaning contract](references/meaning-contract.md), stage 1 |
| Several complementary panels or views | [View coordination](references/visual-structure.md#coordinate-multiple-views) and [multi-view review](references/quality-and-delivery.md#review-within-between-and-across-views) |
| Architecture, functional organization, integration, ownership, or execution placement | [Architecture topology](references/architecture-topology.md) and [architecture layout](references/architecture-layout.md) |
| Residency, sharing, payload path, or resource identity across uses | [Memory hierarchy](references/memory-hierarchy.md) |
| Cooperating mechanisms and what a method changes | [Mechanism composition](references/mechanism-composition.md) |
| Representation selection, packing, conversion, or reordering | [Layout transformation](references/layout-transformation.md) |
| Fields, indices, or selected ranges must be traced | [Indexed encoding](references/indexed-encoding.md) |
| Overview/detail or part/participant correspondence | [Partition correspondence](references/partition-correspondence.md) |
| Overlap, occupancy, and reuse dependencies | [Resource timeline](references/resource-timeline.md) |
| Traversal of a partitioned domain or active subset | [Blocked iteration](references/blocked-iteration.md) |
| Draft/native labels, local conditions, legends, peer-type consistency, or reading-size text | [Annotation policy](references/annotation-policy.md) |
| Graphical quantities, dimensional guides, or comparable objects across views | [Structural expression](references/structural-expression.md#quantities-and-dimensions-in-the-drawing) |
| Color identity, hue relationships, or emphasis | [Semantic color](references/semantic-color.md) and local [p02 swatches](assets/palettes.json) |
| NVIDIA/CUDA naming | [GPU terminology](references/gpu-terminology.md); naming aid only, not a hardware template |
| Native objects, grouping, geometry, or terminals change | [Draw.io construction](references/drawio-construction.md), stage 3 |
| Basic LaTeX labels with explicit Times New Roman requirement | [LaTeX TNR math helper](references/latex-math.md), stage 3; existing XeLaTeX/dvisvgm and fonts only |
| Any draw.io Desktop render or export | Verify [required host execution route](references/drawio-execution.md#required-host-execution-route) before first launch |
| Actual draft/native review or delivery | [Quality and delivery](references/quality-and-delivery.md), stages 2–4 |
| Optional declared-contract source audit | [Audit guide](references/audit-drawio.md), stage 3/4 |

## Boundaries and stopping

- Complete matched, actually viewed example inspection under [example use](references/example-use.md) before drafting or restructuring. Follow actual index links (including neutral views where listed) and resolve relative image paths inside each gallery. Stop and report if no authorized example fits or can be viewed; never fall back to unauthorized sources or fabricate examples.
- Follow the [draft review gate](references/visual-draft.md#review-before-asking-for-approval) and obtain explicit user [direction approval](references/visual-draft.md#approval-and-continuation) before native construction. Never embed a raster draft as the finished editable diagram.
- Keep the [semantic plan](templates/semantic-plan.md) short and separate final deliverables from `work/` intermediates in the authorized output directory. Preserve maintained native sources, drafts, approvals, and attempts.
- Keep round counts and step limits private to the controller (default max 2 rounds per production step; stop early when quality is met; report material unresolved defects as `partial` at the limit). Same-source technical export retries are separate from design rounds.
- Distinguish export success, visual inspection, draft direction approval, expression readiness, execution completion, and final user evaluation. Do not install software, change system settings, invoke paid external APIs, or search the web without explicit authorization.
