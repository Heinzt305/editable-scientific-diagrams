# Memory hierarchy and resource-aware dataflow

**Use when:** ownership, residency, sharing, transfer, conversion location or consumption matters. A list of cache names is not itself a hierarchy.

## Identify what is a resource and what is a view

Record supported storage scope, shared/local status, relevant execution actors and the representations resident at each use. Distinguish a resource from its contents, logical memory roles from physical arrays, and chronological use from independent instances. Unknown cache behavior, capacities and partitions remain unspecified.

For architecture-related questions use [architecture topology](architecture-topology.md). Preserve supported scope and execution placement in the main view; overlay the relevant dataflow. A long chronological chain through resources does not substitute for organization. For a pure transfer question, a trace can be sufficient—do not append a complete chip diagram merely because memory is mentioned.

## Canonical resource, explicit stage detail

Separate the identity of a resource, its uses and the number of times it appears. Preserve the supported identity at the chosen scale. Compare the likely reading costs when uses are far apart or branches serve different states.

| Choice | Check at reading size |
|---|---|
| One body with several uses | Can the reader follow a return to the right state and then find its consumer? Look for ambiguous branches or unused spans. |
| Linked views of successive uses | Do shared landmarks and explicit state cues identify the same resource without implying additional instances? Weigh the extra area against the reduction in backtracking. |
| Overview with associated detail | Can the reader locate the use in the overview and return from the detail without losing its context? |

Preserve supported physical organization, including known partitions. Keep logical stages, access and allocation distinct from physical containment or simultaneous residency. A caption cannot correct a contradictory visual claim. When shared use matters, show the participants and the known extent of that use, even if exact assignments are unknown.

## Trace a payload through resource reuse

When a payload path answers the question, state its supported input-to-result-to-consumer relationship before routing. At each consequential handoff distinguish its representation/state, the resource holding it, and the actor changing or consuming it. Record only the few transitions needed by the reader question in the existing plan; do not add a per-edge ledger or a new scientific schema.

Make those distinctions decodable along the visible route. Local payload cues, concise route qualifiers, associated state views or another consistent encoding can work. A compound resource label can identify multiple uses, but when its outgoing branches carry different representations it may not explain which use supplies which branch. Conversely, a transfer labelled only “load” need not be expanded if its state and destination are already evident. Choose cues for the actual ambiguity rather than labelling every arrow.

Preserve genuine fan-out, cycles and parallel paths. A payload dependency does not establish a global barrier, mutually exclusive residency or a fully serial execution schedule. The goal is a traceable explanation of the supported path, not to turn all architectures into pipelines.

Parsing/scattering is activity on an existing executor unless the input establishes a dedicated unit. Preserve any source-established general-purpose execution hardware; it need not be newly proposed to be shown. Tensor computation, software warps and storage have different roles. Do not automatically add software participants or issue paths to explain that hardware executes instructions. Apply [view admission](architecture-topology.md#choose-which-facts-belong-in-this-view); include supported software relations when their explanatory or orientation value warrants an overlay. Never turn them into intermediate operand stages or assume a warp-to-core bijection.

## Read the path at delivered size

Trace a changed item through the actual return or branch to its consumer. Check both the resource endpoint and the state it appears to reach. Could the reader continue from the wrong state or bypass the change? If so, adjust the cue, port or connected arrangement. If the representation itself causes the ambiguity, reconsider [how the uses appear](#canonical-resource-explicit-stage-detail) within the [approved scope](visual-draft.md#reconstruct-and-compare). Judge continuity by the search it demands, not by the number of bends.

## Show the conversion at its real responsibility

A representation change needs both its location/executor and, when central, a local witness. The witness shows the encoded contents, traceable placement, materialized entries and essential zero/initial-state conditions without overwhelming architecture context. Use [indexed encoding](indexed-encoding.md) and the sparse-to-dense guidance in [layout transformation](layout-transformation.md) when applicable. A generic value-to-slot write does not by itself expose the storage-format difference.

Keep the resource label stable while distinguishing resident data and state using [label roles](annotation-policy.md#resource-names-and-resident-contents). A compound resource/content label can clarify this path without defining a new hardware type; assess the reading in context. If the witness is expanded outside its host, visibly connect it to the conversion operation using [partition correspondence](partition-correspondence.md). A result with zero entries does not alone establish a prezeroed workspace; preserve that necessary precondition through a compact state cue or associated detail.

Keep value identity traceable and index/position roles distinct. “Dense” means a dense representation, not that all entries are nonzero. Do not assert a specific dimension merely because a small example is convenient. Put unnecessary schematic/dimension commentary in the caption while retaining essential conditions in place.

## Geometry, color and review

Check [structural relationships](architecture-topology.md#what-qualifies-as-a-structural-witness) with the payload path mentally set aside. Apply [semantic color](semantic-color.md) when color carries grouping or priority.
