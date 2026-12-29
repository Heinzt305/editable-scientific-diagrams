# Native construction and local repair

Read at stage 3 for native construction and at stage 4 when [route/color polishing](native-polish.md) changes grouping, geometry, labels or connectors. `.drawio` remains the authoritative editable document. The [approved visual draft](visual-draft.md) guides its accepted explanation and direction; exported SVG/PNG are derived views, not competing maintenance sources.

## First native structure

For new or restructured expression, begin after the user's direction/repair authorization under the [draft protocol](visual-draft.md#approval-and-continuation). View the identified baseline and implement the accepted expression within its [correction boundary](visual-draft.md#reconstruct-and-compare). Before fixing native labels, apply [native annotation selection](annotation-policy.md#native-reconstruction). Direct maintenance follows its scoped exemption.

Build the principal bodies and their anchors together. Use the early whole-figure render for [native comparison](quality-and-delivery.md#native-comparison). Check visible endpoints and representative items prone to export changes, such as thin guides, structured fields or joined text and formulas. Inspect the affected [edit units](#group-what-should-move-together) before handoff. Keep this preflight within the active assignment and resolve tool or asset obstacles and placeholders before freezing the candidate.

Use stable IDs for objects that survive a revision. Before deleting an object, repair its incident links and preserve the facts its display carried. A generated script may be reused only when it actually reflects the current native source; otherwise edit that source directly.

## Layout and style parameters

From the selected draft recover the consequential relationships before native construction: major proportions/aspect, type hierarchy, line/arrow weight, color roles and spacing/routes. Keep observations in the existing plan, without an extra style-lock file. Stage 3 establishes the accepted explanation in editable form; stage 4 deliberately refines positions/routes and chooses a coherent local palette within [actual authority](visual-draft.md#reconstruct-and-compare). Explicit user dimensions/colors remain binding; incidental raster geometry and provisional hues do not block that authorized work. Repeated peers may share origins, extents, gaps and port offsets. [Architecture layout](architecture-layout.md) and [semantic color](semantic-color.md) support those choices.

Implement the consequential [body alignments](layout-reference.md#choose-the-organization-before-image-generation) with shared geometry where appropriate. Place titles, dimension markings and labels in their reserves while retaining each body's meaningful size, format and scale. Apply [local type consistency](annotation-policy.md#type-hierarchy-and-local-consistency) when placing same-role text and outlined symbols. Native text without automatic wrapping is a verified export route for simple labels. Preserve deliberate line breaks or richer text where needed and inspect SVG text/render behavior. Local scientific corrections retain unaffected visual parameters.

When several views instantiate the same scientific example, derive their identities, selected ranges and contents from one checked instance definition where practical. Preserve the supported unit, extent and state changes across representations. Use distinct stable native IDs for view-specific objects while recording their shared semantic identity in the existing plan; native edit groups may differ. This supports repeatable checks; valid XML, editable objects and source/export agreement do not by themselves establish scientific or visual correctness.

A builder must stay synchronized with the maintained source; never rerun a stale script over user edits. An optional [visual contract](audit-drawio.md) can reference existing IDs for read-only alignment, size, spacing and explicit-color checks. It does not become another editable figure or authoritative graph.

## Group what should move together

Choose edit units according to expected maintenance. A movable component, repeated peer or compound detail should carry its body, contents and associated labels or markers, with internal editing preserved. Attach these parts through native parentage or grouping. Prefer a shape's own label where it preserves font, notation, alignment and export fidelity. Attach separate text or math to its host and retain formula metadata. Independent keys and cross-view annotations can remain separate when their intended use calls for it.

Treat the affected body, contents/labels, ports, markers, incident routes and relevant background/reference strokes as one change unit. After a resize, reparenting or local reflow, reconcile their bounds and anchors under the [occupied-space checks](#connections-and-occupied-space). Keep compound outlines coherent without forcing unlike roles to equal sizes.

An operation's expansion marker should belong to its host or be attached through a suitable native anchor/port, with the guide connected to that identity. A root-level decorative marker beside a movable host can become detached even while every source/target ID resolves. Preserve meaningful data endpoints when introducing groups; do not redirect payload links to an unrelated outer frame solely for easier editing. Editor grouping does not establish physical ownership or partitioning.

In the first native candidate, inspect parentage, local coordinates and guide/edge attachment in a representative compound detail and connected component where present. Check the children of a movable enclosure as well as its outline. Recheck affected units after edits. With supported editor interaction within scope, move and undo on a permitted copy and verify that contents follow and connections retain their intended endpoints. Record static evidence and any movement limitation that affects maintenance. Keep the check in the active assignment.

## Geometry distinctions that matter

The mxGraph documentation distinguishes vertex geometry, relative ports, edge geometry, control points and label offsets.[1] Do not apply a single “relative” recipe to all of them.

| Element | Interpretation / check |
|---|---|
| Ordinary vertex | `x,y` are in its parent's coordinates; `width,height` are the vertex's size. |
| Relative vertex / port | `relative="1"` gives a relative position within the parent; an offset can further position it. This is not the default for every grouped child. |
| Edge geometry | Terminal points apply to unconnected ends; intermediate points are interpreted by the edge's routing style. |
| Relative edge label | `x` positions along the rendered edge; `y` displaces orthogonally, with optional offset. These are not ordinary vertex coordinates. |
| Geometry serialization | A cell's geometry uses `<mxGeometry ... as="geometry">`; passing Python `as_` as a literal XML attribute is not equivalent. |
| XML object wrappers | A user-object wrapper may own the ID and contain the `mxCell`; do not regenerate or renumber it indiscriminately. |
| Style units / tokens | Scale absolute lengths separately from proportional or normalized values. Use supported native shape/style tokens and verify their rendered result; valid XML can still contain an ignored style. |

An illustrative ordinary child vertex (not a layout template):

```xml
<mxCell id="label-a" value="Input" vertex="1" parent="group-a">
  <mxGeometry x="16" y="24" width="60" height="24" as="geometry"/>
</mxCell>
```

When authoring XML in Python, use an explicit attribute dictionary for reserved keywords, e.g. `ET.SubElement(cell, 'mxGeometry', {'x': '16', 'y': '24', 'width': '60', 'height': '24', 'as': 'geometry'})`. This prevents one class of serialization error; it does not verify appearance.

If objects jump after reparenting, compare their previous and new coordinate systems. In a simple unrotated group, a child's ordinary position is relative to the parent origin; moving the parent and adding that same delta to every child moves them twice. Relative ports, rotated groups, swimlane headers and other special cases need native graph transformations or specific validation, not this simplified arithmetic.

## Connections and occupied space

Connect to the actual participant or meaningful port. Inspect starts and tips against the visible scope, since a whole-object return can look like a transfer between individual members. For a correspondence guide that should follow movable objects, attach it to the selected range, operation or detail boundary through native anchors or an equivalent edit unit. Give it a style distinct from runtime arrows and recheck the association when a participant moves. Fixed points can serve stationary references.

Treat a phrase assembled from text, formulas or markers as one visual unit, even across separate native objects/fonts. Reconcile rendered extents, baselines and gaps; common parents or nominal text rectangles do not establish fit. Count the full rendered area, including overhangs, when placing nearby annotations and routes. Keep necessary conditions and links clear, and inspect stacking for hidden cues. Reflow the affected unit under the [annotation policy](annotation-policy.md#native-reconstruction) instead of masking a conflict with an opaque patch.

Routing follows the [selected relational organization](structural-expression.md#claim-to-witness-pass). Inspect the rendered ports, shaft, markers, bends and labels as one connection: waypoints and valid IDs do not prove a readable endpoint.[1] Reserve arrowhead and shaft clearance so marker setback cannot reverse a short segment or leave a detached-looking tip. Check joins, crossings and stroke/marker continuity after the unit changes.

For a straight connection, align its facing ports and remove stale intermediate points. For ordinary multi-segment flow and association guides, use the [whole-route horizontal/vertical default and exceptions](native-polish.md#simplify-the-actual-routes) already during construction. Necessary orthogonal routes use purposeful waypoints with valid serialization (`<Array as="points">` inside edge geometry). A router-created dogleg is a reason to inspect local alignment and occupied space, not an inevitable feature to preserve.

During the third production step, apply [route polishing](native-polish.md#simplify-the-actual-routes) before adding more bends or curve controls. Keep the scientific endpoints and reconcile moved bodies/labels/ports as one edit unit; re-render rather than inferring a smoother route from source points alone.

## Narrow mechanical check

For generated or substantially edited XML, run the following check. For smaller expression-preserving edits or direct GUI maintenance it is optional unless the task requires it.

```text
python -B "<SKILL_DIR>/scripts/check_drawio.py" "<candidate-native-path>"
```

The bundled checker is read-only and standard-library-only. It handles native XML pages, user-object wrappers and common compressed draw.io pages. It detects a limited set of mechanical defects: malformed documents, duplicate IDs, missing parent/terminal references, cyclic parentage, missing/misnamed geometry and invalid numeric values. An unconnected edge with explicit terminal points can be valid.

It does **not** compute a layout, detect line/text overlap, measure text, inspect fonts, prove correct scientific scope, or produce a render. Warnings for unusual relative vertices need interpretation. Use `--json` only for tooling; do not burden ordinary users with its internal output. Exit codes: 0 = no detected structural errors (warnings possible); 1 = detected structural errors; 2 = unreadable/unsupported input. A 0 is not visual acceptance.

## Optional presentation-constraint audit

If using the optional `audit_drawio.py`, consult [audit guidance](audit-drawio.md); native construction alone does not require it. Without a contract it reports label-length hints and explicit color inventory. With a contract it checks selected same-parent alignments, equal sizes/gaps and explicit style-token bindings. It does not render, detect crossings, infer the right layout, measure text bounds or judge semantic color. Unsupported cases are reported as unverified, not silently passed.

## Diagnose before more coordinates

Distinguish coordinate/serialization defects from expression defects. Compare the former with the last readable source using the geometry distinctions above. For the latter, revisit the connected organization and annotation within the approved scope, then inspect the actual render. The [repair protocol](quality-and-delivery.md#repair-and-maintenance) owns the review handoff, priorities and before/after judgment; adding coordinate compensations is not a substitute for diagnosing the defect.

## Final source/export relationship

Keep candidate source and candidate exports together. Promote a result as expression-ready only after semantic and visual review; label an unresolved scope/prerequisite/explicit-limit delivery under the [quality statuses](quality-and-delivery.md#blocking-defects-and-statuses). The exporter refuses existing output names: use a new attempt name and promote later rather than deleting a known result to make the command succeed. Source changes between export and promotion require re-evaluation, not attaching an old image to a new source.

[1]: https://jgraph.github.io/mxgraph/docs/js-api/files/model/mxGeometry-js.html

## Preserve semantic structure in native construction

For architecture-related work, retain the approved canonical resources/scopes and recognizable peers at their chosen scale, so local mapping detail does not displace the required structural answer. Reconstruct their real labels/routes without adding a separate native design experiment. Editor grouping (`parent`) helps maintenance but is not visible proof of ownership; preserve the selected visual scope relation. Conversely, a meaningful enclosure can use same-parent cells when editability and geometry remain correct.

Do not create phantom hardware merely to give every pipeline stage a box. Implement the fill, stroke, type and content cues selected in the approved expression; construction does not add a major-carrier fill requirement. Keep production notes out of source-visible labels.

The optional audit can check declared required IDs, rectangular containment, explicit token bindings and annotation/color hints. Its source geometry does not establish physical containment or rendered visibility. Real image review remains required.
