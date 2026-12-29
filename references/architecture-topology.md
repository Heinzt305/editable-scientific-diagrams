# Architecture topology before transfer order

**Use when:** stage 2 needs hardware architecture, resource organization, software-to-hardware placement, or a mechanism's location in a system; reuse for a corresponding stage-4 finding. Not every buffer name makes a figure an architecture figure. [Architecture layout](architecture-layout.md) applies when arranging that supported structure; it is not an automatic companion read or a source of target science.

## Lock the main explanatory view

| Main reader job | What has priority | Insufficient substitute |
|---|---|---|
| Architecture | Supported resource ownership, functional organization, sharing, peer structure and interfaces | A chronological chain of resource names |
| Architecture + dataflow | The same structure with relevant transfers and the operation attached to its host | A large record-to-array mapping with disconnected hardware nouns |
| Representation / mapping | Fields, indices, stored entries and invariants | A generic accelerator enclosure with no mapping |
| Timeline | Resource lanes and temporal/dependency relations | A floorplan with arrows that falsely imply timing |

If both global and local questions are essential, assign their responsibilities within one coherent composition. A detail can be embedded in its host or explicitly associated with it; a separate panel is optional. Prefer shared objects over duplicate mini-overviews. Do not automatically add panels for every relationship card.

## Choose which facts belong in this view

Apply [content selection](visual-structure.md#make-three-distinct-decisions) before admitting a hardware, software or payload layer. In this view, hardware parallelism and software participation are different claims. Weigh a software overlay's concrete contribution to scheduling, placement, synchronization, orientation or tracing against its area, extra line semantics and duplication across peers. Mentally remove it to assess the reading loss; survival of the core claim alone is not a reason to discard useful context. Preserve explicitly requested software mappings; reconstruction follows its actual approved scope.

Admitting an actor does not establish an issue/control edge to every related resource. Check each specific relation and endpoint against meaning; do not expand a source label or domain familiarity into a generic scheduling model. A software row that only repeats the actor's presence can remain in supporting prose without deleting the scientific fact.

For an admitted issue/control relation, make its visible origin and destination identifiable at target size. A native edge attached to a large invisible editor group can appear to start in blank space or at an omission mark. Use a legible collective actor anchor when the relation is collective; do not invent one arrow per participant or an exact hardware assignment. Source IDs and dashed styling alone do not establish a readable actor-to-action relationship.

Use the existing short plan for consequential selections, not an extra overlay ledger. Dashed styling distinguishes an admitted layer; it does not establish its contribution or scientific validity.

## Minimum topology ledger — facts, not inventory

In the existing short plan record applicable relations and their source/status. Omit inapplicable rows rather than inventing facts.

| Relation to preserve | Questions for the actual task |
|---|---|
| Scope / ownership | What is inside which execution or storage scope? Is this physical containment, logical ownership, or a detail view? |
| Shared versus local | Which resource is one shared instance and which belongs to each depicted participant? |
| Functional organization | Which different resource types are peers at this abstraction? Which roles are integrated or share physical backing, and what remains unknown? |
| Repeated instances | Which resources or participants repeat? Is the count known, symbolic or deliberately omitted? |
| Operation and executor | What executes the operation, where, and is it software activity or proposed hardware? |
| Transition site / consumer | Where does format/state change, and which resource consumes the result? |
| Identity across views | Which appearances are the same resource at different stages rather than separate physical instances? |

Unknown **counts** do not erase known **repetition**; an unknown floorplan does not erase known sharing. Conversely, a familiar GPU noun does not license a generation-specific topology, count, bank organization, port, direct connection or cache behavior. When the evidence is insufficient, record the uncertainty or ask only the blocking scientific question. Do not silently downgrade an architecture request to pure dataflow.

## What qualifies as a structural witness

A structural witness establishes the relation it actually encodes: an enclosure may show membership, a common resource may show sharing, and repeated objects may show instances. None by itself establishes the functional peer relations within an instance. Match the input's concrete relations to visible evidence rather than treating any structural cue as proof of the whole organization. The background hierarchy may be compact, but remains necessary when it answers the requested question.

Translate the applicable relations into principal resource geometry before tracing transfers: an enclosing scope contains its members, functional peers form a coherent visual family, and a shared resource visibly serves its supported participant set. Parallel placement and comparable peer boundaries or landmarks can expose organization; a common top edge or aligned title alone is insufficient when surrounding bodies suggest a different hierarchy. Additional payload area may change size, but must not erase the peer relation. This does not require identical dimensions, one orientation or physical-area equivalence. Honor actual user layout requirements.

Distinguish membership, repeated identity and participation. Containment can answer ownership; identifiable peers or a collective representation can express supported multiplicity without a fixed count. When shared access or cooperation is part of the reader question, make the supplied participant-to-resource relation readable at its known collective or individual scope. A plural label can name an actor family, but does not by itself show what that family shares or does together. Grouping, service extent or an anchored relation may carry the answer; a separate software layer and one connector per actor are not required.

Repeated symbolic peers can express known parallelism, but repetition alone does not establish simultaneous timing, synchronization or an exact hardware assignment. Identify symbolic cardinality in the caption, preserve any supplied participation relation, and do not create parallel peers when only repetition over time is known. Select the repeated entity from the requested view: software concurrency does not establish physical unit replication.

Use [architecture layout](architecture-layout.md#repeat-structure-at-the-needed-fidelity) to choose and test the detail on repeated members.

## Hardware, software and data are different layers

Before drawing a hardware main view, classify its proposed blocks as physical resource, software participant, payload or operation. Physical ownership and supported hardware connectivity form the structural inventory. Operations attach to their established executor; payload views attach to storage or transfers. A box's color or a caption saying “software” does not undo a physical-stage interpretation created by its placement and arrows.

Do not portray software participants as physical storage/compute stages. A combined hardware/software view is valid when its roles and supported paths are clear; programming-model, scheduling and mapping views may legitimately make software groups primary. Apply the admission rules above rather than requiring or banning a separate panel.

Preserve existing source-established compute resources as well as storage. “No dedicated decoder” prohibits inventing hardware; it does not justify deleting the general-purpose execution hardware that runs a conversion. If only the software executor is supplied and hardware identity is consequential, flag the input gap instead of silently substituting a familiar core or scheduler. Naming distinctions are in [GPU terminology](gpu-terminology.md).

## Repetition and omission must have a referent

Use an ellipsis only where the visible sequence or repeated geometry makes the omitted object clear. Place it in that repetition's direction, separate from the object name. An ellipsis appended to one collective label does not show whether units, lanes, time steps or detail were omitted. Unknown count alone is not a reason to add dots.

Distinguish spatial repetition from repeated use over time. Use an indexed endpoint only if supported or explicitly symbolic.

At target size, identify the omitted object without using the caption to reconstruct a missing visual sequence. The caption can qualify the count, but cannot supply the missing referent. Repetition still must not imply a warp-to-core bijection.

**Structural probe:** for each task-essential relation, recover the organization from the main resource bodies before tracing the workload. State its visible support and any competing hierarchy impression; distinguish clear, present-but-hard-to-recognize and absent relations. Mentally setting aside a payload overlay can expose a gap while retaining structural interfaces or service links. A correct transfer sequence, membership frame or coordinate alignment cannot supply missing functional organization. Use the actual render, not an extra candidate or a prescribed floorplan.

## Resource identity and abstraction traps

- Preserve canonical identity at the chosen architectural abstraction; associated stage/detail views must remain recognizably the same resource. This does not assert a monolithic or unbanked implementation. Apply [resource identity guidance](memory-hierarchy.md#canonical-resource-explicit-stage-detail) for use/content views.
- A payload is not an architectural component. Distinguish resource names from resident contents under [label roles](annotation-policy.md#resource-names-and-resident-contents), retaining source-established functional names.
- A software operation is not automatically a dedicated decoder/scatter unit. Attach it to the supported existing execution resource or scope; an established hardware host need not be newly proposed to appear in the figure.
- Use a source-supported standard name for that host when its identity is established. Abstract scope/ownership language in an intake ledger is not a new hardware vocabulary; for NVIDIA/CUDA naming use [GPU terminology](gpu-terminology.md).
- Software participants (for example, warps) are not physical compute units or operand-storage stages. Repetition must not imply a one-to-one warp-to-core mapping unless supported.
- Logical memory roles need not imply physically separate arrays. Do not import one device's L1/shared-memory integration or register partitioning into another task.

A concise identifier or host association may be essential in the figure. Long explanations of abstraction belong in the caption. Never use a disclaimer as permission to draw a false relation.

## Revision trigger

If a rejected architecture figure is now a transfer chain, repair **main-view organization and identity**, not just arrow routing, border color or font size. Preserve correct local witnesses, but reduce or relocate their responsibility so the requested architecture becomes visible. If authorized scope/budget cannot support that repair, report it as unresolved rather than certify a neat but wrong-genre diagram.
