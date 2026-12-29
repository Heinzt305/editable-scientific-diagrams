# Structural expression instead of explanatory boxes

**Use when:** stage 2 of creation/expression restructuring, or a corresponding stage-4 finding. Choose visible evidence, vocabulary and hierarchy for the supported answer. Concision preserves the needed evidence while changing how it is carried.

## Choose a visual vocabulary for the answer

Decide which supported distinctions the reader needs to see: resource versus contents, an action versus its executor, a group versus one member, a state change, or identity across views. Select content structure, occupancy/state cues, grouping, action/transition cues, scope and correspondence as appropriate. These are information channels to compose, not a list of shapes to add or a one-to-one dictionary from nouns to icons.

A short label can establish a familiar identity. Give each role a suitable cue, such as cells for contents, a bracket for a selected extent, and an edge or changed arrangement for a transformation. Reuse shapes for scientific peers and equivalent roles. Within a consistent family, vary internal detail, fill or contour where a distinction or priority matters. Choose [evidence depth](visual-structure.md#choose-evidence-depth) for the reader's question.

Keep equivalent meanings consistent and make consequential distinctions decodable. Relations of the same kind—two factors of one product, both ends of a shared advancing index, or the next state of the same selection on sibling objects—share one evidence family; do not mix abutment, dashed guides and extra grids for those siblings. Shared primitives can form different scientific representations; distinct roles need not each receive a unique symbol. Repeated peers can carry evidence, while duplicated inventories consume space. Apply the quantity/dimension and comparable-object choices below rather than a primitive or decoration quota.

Before the image call, apply the task's [explanation responsibilities and evidence approach](expression-methods.md) and the [claim-to-witness pass](#claim-to-witness-pass). Compare a plausible alternative when it materially changes reading or area. Record the consequential encoding choices in the existing plan and carry them into the prompt. Use [semantic color](semantic-color.md#declare-a-small-role-table) for roles carried by fill or stroke. Keep supported group correspondence at its known resolution.

Choose this vocabulary before the construction API. Native groups can combine content, states and relationships into maintainable edit units. Reusable helpers should implement those decisions rather than reducing every role to the helper's easiest box.

## Choose boundaries by role

Identify what each boundary lets the reader locate or distinguish. Match the prominence and extent of the enclosure to that job at the intended size.

| Level | Boundary choice |
|---|---|
| Whole figure and panels | Use alignment, spacing and panel labels where these already organize the views. Give an outer frame a purpose such as marking a common domain, a comparison extent or a needed separation. |
| Groups and scopes | Use an enclosure, a background region, a bracket or clear spatial grouping to show supported membership or ownership. Use nested boundaries when each level communicates a distinct scope. Combine redundant outlines when the supported boundaries remain recoverable. |
| Objects and selections | Make a contour prominent when a precise extent, connection endpoint or focal selection depends on it. A dark neutral outline or a contrasting stroke within the fill family can clarify that edge. A distinct fill or silhouette can carry an object without an added stroke when its extent and attachments remain clear. |
| Internal cells and dividers | Keep internal rules subordinate to the main evidence. Give a divider enough weight when it carries the partition, exact lookup or boundary that the reader needs. |

Choose line weight, contrast and solidity together with [color roles](semantic-color.md#separate-fill-stroke-and-accent). Give boundaries of equivalent roles a coherent appearance, with differences where the relation or emphasis warrants them. Use the rendered width and the actual neighboring marks to judge strength. Check scope and endpoints after removing, combining or lightening a boundary. A visible enclosure and an editable group serve different purposes.

## Quantities and dimensions in the drawing

Distinguish multiple instances from successive states of one object and from omitted detail. Represent a known quantity or extent at the precision the reader needs. Preserve binding counts, units and literals. A visible sequence can support an omission mark. Keep its referent clear and avoid suggesting an unsupported count, timing or assignment. For repeated structures choose [how much of each member to show](architecture-layout.md#repeat-structure-at-the-needed-fidelity).

Matrix, tensor or field dimensions can use axis-adjacent labels, brackets, extension/dimension lines or selected-span markers instead of a detached size string. Bind each symbol/unit to its actual row, column, axis or extent. A range mark lies on that grid and inside the object. Retain common-axis correspondence across related objects, and distinguish measurement guides from flow arrows. Without numerical sizes, use schematic proportions without implying a measured ratio. Keep a size formula when it is the clearest compact encoding; neither graphics nor text is mandatory everywhere.

For a comparison, decide what the reader needs to understand about the quantity, its content and its cause. When suitable, reuse a traceable representative instance across the compared representations and connected transformation rather than adding a detached ordering metaphor; a qualitative icon may convey direction but does not itself expose underlying contents or explain why. Make the same extent and corresponding contents recognizable from the actual marks, not merely an isolated label; include relevant metadata or overhead at the selected depth. Counts of items of different sizes do not by themselves establish byte counts. If actual field widths are unknown, a clearly identified hypothetical encoding may illustrate an internally consistent byte calculation under [illustrative instances](meaning-contract.md#illustrative-instances); it is not evidence of the target's encoding or measured ratio. Otherwise show the supported qualitative order without implying numeric precision. Check whether lengths, areas, counts or equal-looking units invite an unsupported numerical ratio; an unreadable “not to scale” note does not undo that impression. Keep an actual quantitative scale when evidence or user requirements supply one.

When showing successive selections or states, distinguish marks for current state, later state and omitted extent through a decodable convention. Spacing, gaps or repeated outlines must not accidentally suggest a jump, skipped region, simultaneous residency or other unsupported relationship. Retain explicit labels or a key when the depicted relationship cannot otherwise be recovered.

## Comparable objects across views

Use consistent orientation, outline, cell treatment and label attachment for comparable arrays, tiles, records and participants. Keep true peers equal in the dimensions relevant to their comparison. Side-by-side schematic bodies can share an extent when it aids correspondence and their labels or structure make each scientific scope clear. Use the actual differences in extent, format or scale when those differences carry the answer.

Repeated full views of the same object with unchanged extent and representation keep the same displayed dimensions, aspect and cell scale. Fit the reserve to that shared geometry. Mark an intentional partial view, change of format or change of scale, and follow explicit user specifications. Use [layout planning](layout-reference.md#choose-the-organization-before-image-generation) to reserve shared axes and leave room for annotations.

## Claim-to-witness pass

For each core claim, identify visible evidence sufficient at its intended scale and note it briefly in the existing plan. A witness is a meaningful relationship in the drawing; a renamed block or decorative icon alone does not establish it. For transformations distinguish an indexed operation from a representation-change claim using [claim-level evidence](layout-transformation.md#choose-evidence-for-the-actual-claim).

| Relationship to communicate | Possible witness, selected only during drawing | What belongs outside the figure |
|---|---|---|
| Membership / residency | A shared extent or payload visibly bound to its resource | A sentence explaining why containment was chosen |
| Indexed placement / scatter | Traceable record fields and selected destinations | Full traversal or instruction-level explanation |
| Sparse encoding versus materialized dense representation | Encoded contents and a materialized domain, traceable identities/positions and explicit zero/absence semantics | General definitions of sparsity |
| Data identity through a change | Repeated identifiers or known correspondences | A paragraph saying “these are the same values” |
| Parallel instances | Repeated peers with shared context / an omission cue with a visible referent | Unsupported physical counts or an unexplained ellipsis appended to a name |
| Overview operation and its mechanism detail | Selected source/operation with a traceable expansion relationship | A long title that merely says the detail belongs to the overview |
| Shared resource, different uses | Common identity plus the supported use/range correspondence needed by the question | A warning that there are not two resources, or a caption supplying the missing use relation |
| New versus retained mechanism | Stable baseline object plus localized alteration | Promotional claims about efficiency |
| Iteration / reuse | Fixed and advancing selections, retained state | A full pseudocode block when scheduling is not the question |

Reuse a visible object, comparison axis, boundary or state change when it can carry several claims. Add an explicit connector when spatial cues leave a necessary dependency uncertain. Keep identity, direction, scope and conditions decodable. Use these choices to allocate space under [layout planning](layout-reference.md#choose-the-organization-before-image-generation).

## Label policy

Use [annotation policy](annotation-policy.md) for draft text selection and its native reassessment. The exact-text list serves the chosen evidence; it is not another inventory of scientific prose to reproduce.

Develop these choices through the [visual draft](visual-draft.md) before native helpers or coordinates lock them in. An approved composition then guides construction; model-generated details never become scientific evidence.

## Representative examples and factual restraint

Choose numerical, symbolic or partial instances under the [illustrative-instance policy](meaning-contract.md#illustrative-instances), at the [depth needed for the claim](layout-transformation.md#choose-evidence-for-the-actual-claim). Check displayed relationships and keep teaching choices distinct from target implementation facts. Any scope or illustration wording follows [annotation policy](annotation-policy.md#avoid-defensive-qualifiers); no separate caption disclaimer is required here.

A dense representation may contain zeros; dense does not mean all entries are nonzero. An empty slot might mean absence, stored zero, unused capacity or unknown value—choose and explain one meaning. In transformations, separate payload identity from representation identity.

An operation performed by existing execution resources must not be rendered as a newly invented hardware block. Preserve its established hardware host and distinguish that host from software participation. Evidence can support drawing existing compute resources without proposing a new dedicated unit.

## Readability test

Use [image-first review](quality-and-delivery.md#read-the-image-before-its-explanation) on the complete figure. When [both scales](visual-structure.md#two-scales-of-witness) matter, verify the [organization](architecture-topology.md#what-qualifies-as-a-structural-witness) separately from the example. Check [correspondence](partition-correspondence.md) between an expanded mechanism and its overview. For format changes assess the [actual before and after](layout-transformation.md#read-the-change-at-delivered-size).
