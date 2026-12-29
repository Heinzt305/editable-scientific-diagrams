# Visual draft, approval and native fidelity

**Use when:** stage 2 creates or restructures expression, or when resuming an approved direction or checking reconstruction fidelity. Follow the authorized scope, tools and limits. See [layout preparation](layout-reference.md) and [native polishing](native-polish.md) for their procedures.

## Scope and authority

For new drawing, redesign or expression restructuring, develop a raster visual draft with the task-authorized image-generation model before native construction. Export-only, review-only and wording/technical maintenance preserving expression are exempt. An identified, already approved draft may be reused within its approved scope.

Meaning remains the scientific authority. The draft supplies the approved explanation, visual hierarchy and direction, not new facts. After approval, reconstruct that direction and perform the authorized native polishing; incidental coordinates, model-created bends and provisional hues are not scientific constraints. A supplemental example, label or local expansion is not automatically user-fixed because it appears in an approved draft: within the approved explanation, compare retaining, combining or replacing it while preserving its required visible evidence. Preserve explicit user visual requirements and unrelated manual edits. A genuinely different main explanation or a change to a user-fixed feature still needs revised scope.

## Develop expression before fixing geometry

Establish the supported answer, priorities, invariants and unknowns. After [example use](example-use.md), choose the core carriers and relation encodings under [structural expression](structural-expression.md#choose-a-visual-vocabulary-for-the-answer). Use the [layout method](layout-reference.md) to check their grouping, relative weight and route space, with nested reserves where the internal arrangement matters.

Before generation, check the relations that the chosen evidence must implement precisely. For a selected illustrative instance, reconcile its quantities, units, value/position identities, ranges, directions and shared-object identity. Keep its definition in the existing plan or reusable data and distinguish it from implementation facts. Scientific checks and generator-selected layout geometry have separate authority. If no exact instance is needed, do not invent one for the check. Inspect the returned pixels; correct prompt text does not establish correct artwork.

Supply the image model with:

- The reader job, supported scientific contents/relations and consequential unknowns from meaning.
- The selected carriers and how their selection, correspondence, shared use or change explains the core relationships. Specify the intended reading hierarchy and the local labels each relation needs.
- Delivery constraints, expression problem and the planned organization, with room for justified refinement.
- The actually viewed layout-reference PNG, explicitly identified as a blank layout-only guide, plus any authorized edit target or expression reference, each with its distinct role and limits.

In the actual prompt separate **scientific consistency**, **selected visual expression**, and **intended visible text**. Apply the [annotation contribution pass](annotation-policy.md#concise-names-operations-and-states) before specifying visible text, then apply it to the actual render. Retain user-required literals and conditions that prevent a wrong reading. Keep consistency-only calculations in the scientific input and specify the intended visible copy so the model leaves out unselected headings, equations or repeated explanations. Inspect the pixels for invented text, unsupported geometry and lost evidence.

Carry uncertainty at the [meaning contract's](meaning-contract.md#preserve-the-requested-kind-of-explanation) actual resolution; do not expand an unknown exact assignment into a ban on supported group correspondence. Source dimensions need not become mandatory full depictions. Absence of supplied numbers is not a ban on [illustrations](meaning-contract.md#illustrative-instances), and unknowns need not be canvas labels. Generator-selected locators, sample extents and aspect remain replaceable unless task/decoding binds them; reconcile any changed instance throughout.

Keep the actual prompt and reference-image roles in the existing plan or caption execution section. Cases teach expression but cannot contribute target science. The image tool's capabilities do not grant access to old drawings or external sources.

## Use the available image tool

Use the host drawing capability expressly authorized for the production assignment. Its interface may be a direct tool or a host-built-in subagent. Use the applicable [tooling record](agent-runtime.md#task-tooling-and-environment-records) for host-specific permissions and invocation details. Supply only the authorized prompt, references and image inputs for the current assignment. Direct a follow-up edit to the authorized draft and, for a session-based interface, its associated drawing session.

If the authorized capability is unavailable, fails or cannot produce a persistable image, retain the work and report the obstacle to the controller. Use the active assignment's retry boundary and authorized host route. Switching to an API, CLI, another model, an installation or a code-drawn substitute falls outside this draft assignment.

Use model names, seeds, size controls and output paths only as provided by the actual interface. When files first appear in a host-managed location, copy the selected return into the authorized output location with a unique version name. Leave the managed source intact. Persist returned in-memory images through supported tools. View referenced images before edits, then inspect the generated target-size and full images.

Develop one selected design. Return one complete candidate and self-check per assignment, including all related views. A local image edit or detail study uses the same revision rule and must be assessed in the complete draft. Retain each actual prompt, reference and draft association.

## Review before asking for approval

The controller uses [image-first review](quality-and-delivery.md#read-the-image-before-its-explanation) and the applicable [source comparison](quality-and-delivery.md#compare-with-the-source-at-reading-size). Science checks the actual claims. Before requesting approval, decide what must change to recover each affected answer.

| Finding | Decision |
|---|---|
| Required fact or scope is unresolved | Return the specific question to intake. Do not fill the gap with a visual assumption. |
| The proposed organization obscures a main answer or implies a wrong relationship that local repair cannot resolve | Revisit the [layout](layout-reference.md#choose-the-organization-before-image-generation) in the draft step. If a credible revision is available within the limit, preserve successful cues, update the affected guide and compare the complete revision with the prior draft. |
| The direction is recognizable and a specific correction preserves its main relationships and emphasis | Identify the affected cue, feasible native repair and what the next render must show. Carry the issue to the direction decision without another image draft. Science can accept the proposed correction separately from the actual pixels. |

Classify by effect. A small edit can change the explanation, while coordinated reflow may preserve it. If a material problem cannot be resolved within scope or budget, report it explicitly under [approval and continuation](#approval-and-continuation). Do not promise that finishing work will solve an unresolved layout problem.

Present the identified whole draft, main gain, largest reading cost, evidence to retain and remaining repair scope. The user decides at figure level unless they specify separate scopes.

## Approval and continuation

Record the draft version, user's actual wording, accepted explanation, visual priorities and consequential spatial relationships, plus unresolved regions and authorized native work. Retain this with the identified draft and `semantic-plan.md` (and any caller-maintained task record when invoked externally). Describe the reading benefit to preserve and identify any colors or geometry explicitly fixed by the user. Other layout, route and color decisions remain tunable within the approved expression. Keep draft direction, scientific agreement and final user acceptance distinct.

Pending approval, return the draft and stop: normally `in_progress` / `awaiting_visual_approval`; at the round limit report `partial` if material defects remain, while still offering a recognizable direction with credible bounded repairs for the user's decision. Silence, elapsed time, acceptance of the workflow or another figure's approval is not approval of this version. Batch approval can cover multiple explicitly identified IDs/versions; keep all unapproved members visible as pending.

Continue from the actual decision, identified draft and repair scope. In direct conversation the same controller (or explicitly selected single agent under [single-agent mode](single-agent.md)) carries these forward. When invoked through an external task file, transfer the actual decision and repair scope into continuation without editing frozen inputs. Resume workers with the current handoff under [runtime continuation](agent-runtime.md#review-continuity-continuation-and-stopping). Honor valid authorization within its scope and retain unresolved findings. Reconcile new science or changed constraints before proceeding.

## Reconstruct and compare

Use editable native objects and real terminals to reproduce the approved draft under the following boundary. The draft is not a flattened image inserted as the finished diagram. Native .drawio remains the maintenance source; SVG/PNG derive from it.

| Preserve overall | Permitted local corrections |
|---|---|
| Approved explanation, hierarchy, recognizable main organization and explicit user spatial requirements | Connected position/size/gap/port changes and local reflow to improve routing, clearance and reading while retaining those responsibilities |
| Recognizable content/action/state/scope vocabulary, role consistency and explicit user style requirements | Editable approximations, type/line treatment, curve tuning, [annotation selection](annotation-policy.md#native-reconstruction) and coherent local-palette selection under [native polishing](native-polish.md) |
| Supported object identities, relationships and evidence visible in the selected draft | Correct an unambiguous scientific defect against meaning, including a missing/wrong endpoint or arrow, while preserving the overall design |

Within the approved direction, reflow related objects, labels and routes together. Retain scientific spatial facts and user-fixed features. Local cues may be added, combined or replaced for an established relation without renewed approval. Freeze each candidate for [native comparison](quality-and-delivery.md#native-comparison) and scientific review. Use the [repair rules](quality-and-delivery.md#blocking-defects-and-statuses) for remaining issues.

If a correction requires new science, a different main organization or departure from a user-fixed requirement, preserve the source and report the specific change before proceeding. Resolve the scope and obtain a new direction decision for restructuring.
