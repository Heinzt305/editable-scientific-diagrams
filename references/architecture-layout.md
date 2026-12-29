# Architecture layout: relational order, not a tidier flowchart

**Use when:** stage 2 arranges hierarchy, shared resources, repeated execution, hardware placement or a coupled structural/dataflow view; reuse for a corresponding stage-4 finding. Start from supported topology already established; consult [topology obligations](architecture-topology.md) if those relationships need clarification, rather than rereading a valid earlier result. Do not choose a layout from the order in which nouns appear in prose.

## Choose one primary spatial grammar

| Supported relation | Useful organization | Avoid |
|---|---|---|
| Levels of scope with repeated peers | Aligned levels and repeated peer groups | Jagged, alternating left/right stages |
| Common resource serving local participants | Shared backbone with local branches | One duplicated shared resource per branch |
| Modification inside an existing system | Context with a localized changed region | A giant change banner that obscures the host |
| Local mechanism needing system context | Main architecture with an anchored detail or embedded witness | A disconnected detailed mapping that displaces all context |
| Before/after representation or method comparison | Registered peer views sharing identities | Independent panels with no corresponding anchors |
| Temporal overlap | Resource lanes with a time coordinate | Treating vertical hardware placement as time |

These are options, not mandated orientations, panel counts or universal templates. A pure algorithmic figure need not adopt architecture bands. Apply [route simplification](native-polish.md#simplify-the-actual-routes) to rendered connections without prescribing a universal line style.

## Make block geometry carry structure

Choose extents from structural duty before fitting text. A containing scope must visibly accommodate its members; a shared strip can span the peers it serves; a repeated family carries recognizable structural landmarks; an expanded local detail has an explicit scale/host relationship. A collection of equally sized noun boxes connected in order usually expresses a process, not these relations.

Distinguish three meanings of size:

- **Scope:** an enclosing/group extent covers its supported members; shared span indicates service scope.
- **Information duty:** an array or explained mechanism needs more area than a compact interface label; real peers remain comparable.
- **Physical quantity:** chip area, capacity or throughput is proportional only when evidence and the task explicitly support that encoding. Visual size alone must not assert those ratios.

Do not inflate an isolated resource to imply importance or make an abstract system look like a measured floorplan. Keep major hierarchy boundaries visible at target size; subordinate internal dividers should not overpower them.

## Allocate area in the right order

Reserve room together for the essential structural relationships, the main mechanism and the paths connecting them. Test whether a reader can recover ownership, sharing and placement before following a local example. Reduce background detail where it competes with these answers.

Choose relative area by information duty and intended reading size. An inset is not compulsory; one compact integrated view can be better. Do not solve narrow width by accumulating a long serial tower, a huge empty corner, or text-heavy caveats. Do not preserve a bad aspect ratio merely because the first export used it.

## Repeat structure at the needed fidelity

Choose the amount of repetition by the relationship a reader must recover. The same reasoning applies to any repeated group.

| Reader question | Evidence to consider |
|---|---|
| Are there several instances? | A recognizable family, a bounded repetition cue or overlapping outlines may suffice. |
| What recurs inside each instance? | Combine a detailed member with simplified peers that retain corresponding roles, interfaces or landmarks. |
| What is shared, repeated locally or done together? | Connect the common element to identifiable participants at the supported scope. Preserve enough of their local structure or actions to distinguish these relations. |
| Where do members differ or interact? | Expose the relevant differences or connections on comparable members. Use full views when the comparison needs them. |

Test the less detailed members at reading size. Can the reader tell what repeats, what stays local and which participants share a relation? If outlines convey only multiplicity, expose the missing landmarks where needed. With overlap, keep hidden interiors hidden. Never invent different contents, hardware counts or individual links to fill space.

Fit each member to its evidence under [comparable-object guidance](structural-expression.md#comparable-objects-across-views). Reassess the whole before shrinking type. For repeated views of **one** resource use [resource identity](memory-hierarchy.md#canonical-resource-explicit-stage-detail).

## Build alignment families, not independent coordinates

Fit padding, sibling gaps, separation between levels and route clearance to the actual labels, symbols and ports at the requested final scale. Use comparable spacing where it identifies peers. Adjust individual gaps when content, density or connection needs differ, and preserve enough separation to read the intended groups.

For comparable peers, reuse appropriate body dimensions, edge/center landmarks, label baselines and port positions; compact or expanded views can differ while preserving correspondence. Across the figure, appropriate common edge guides may improve visual order without implying peer status or forcing equal bodies. Apply the general [contour/alignment judgment](quality-and-delivery.md#composition-and-aesthetic-judgment) to the actual rendered extents.

When alignment carries the comparison, align **corresponding supported levels across peers**, rather than the outlines of unrelated boxes. Shared resources should visually span or serve their intended scope. Group boundaries need padding around children and their labels. Differentiate semantic enclosure from editor grouping: XML parentage alone does not make scope visible.

## Route as part of the layout

Place the major paths while placing the structure, before committing independent coordinates for each block. For each principal connection:

1. Put strongly connected objects adjacent within their valid scopes; align their facing port coordinates where this preserves peer/hierarchy order.
2. Apply [route simplification](native-polish.md#simplify-the-actual-routes) to the actual labels, conditions and arrowheads as well as boundaries. An off-center native port is valid when it still refers to the intended object.
3. If a bend remains necessary, use a short deliberate corridor for a real obstacle, fan-out, return path or fixed interface. Reconsider block order/orientation or local detail size before adding a detour through unused space.
4. Reinspect all affected links after a group move. Route simplification must not introduce overlap, reverse a direction, collapse distinct paths, falsify scope or invent a hardware bus.

Optimize the principal path and its dependency neighborhood as a whole. Straightening one edge by scattering groups or bending every other edge is not progress. Repeated peer ports and aligned levels usually simplify several edges together. Anchor true endpoints and distinguish crossings from joins.

There is no fixed maximum bend count. Feedback, shared fan-out, local selection and architectural boundaries may justify turns. Record only consequential retained detours in the short plan; do not add a route justification table to the artwork.

## Compactness without compression

Apply the [composition checks](quality-and-delivery.md#composition-and-aesthetic-judgment) to the occupied architecture. Reclaim space from redundant copies, headers or detached notes while preserving membership, peer landmarks and route interfaces. Use the [boundary roles](structural-expression.md#choose-boundaries-by-role) where the enclosure contributes to that structure.
