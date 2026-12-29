# Optional source-level presentation audit

`audit_drawio.py` is an optional read-only diagnostic for a concrete source-level question, not a routine production step. Do not create a contract/audit package merely to prove that normal drawing work occurred. It is not a renderer or architecture evaluator. The short human-readable plan remains sufficient; a JSON contract is optional. Extended opt-in declarations (`view_kind`, `required_ids`, `containments`, `annotation_exceptions`, `color_policy`) preserve the version-1 contract and `color_policy.reason` is optional for both color modes. These declarations are not a mandatory scientific graph.

## Invocation and interpretation

```text
python -B "<SKILL_DIR>/scripts/audit_drawio.py" "<authorized-native-path>"
python -B "<SKILL_DIR>/scripts/audit_drawio.py" "<authorized-native-path>" --contract "<authorized-contract-path>" --json
```

Exit 0 means no detected errors, **including results with warnings/skips**; 1 means declared/structural violations; 2 means invalid or unreadable input. Read `status`, `issues`, `coverage` and `limitation`, not only the exit code. Warnings can identify important work even with exit 0. No source is edited and no application/network is launched.

Python 3.8+ standard library plus the local unchanged `check_drawio.py` parser. Use `-B` to avoid bytecode caches. Source/decoded XML limit 16 MiB; contract limit 1 MiB. Do not run the full test suite in every drawing task.

## Original version-1 declarations

| Field | Contract |
|---|---|
| `version`, `page` | Integer 1; selected page is 1-based, default 1. IDs are local to that page. |
| `palette` | Tokens with nonempty `meaning` and explicit `fillColor`, `strokeColor` and/or `fontColor`; hex `#RGB` / `#RRGGBB` or `none`. |
| `style_bindings` | Cell `id`, `token`, `keys`. Each `(cell, key)` has one binding; different channels can use distinct tokens. |
| `alignments` | `axis`: left/right/top/bottom/center_x/center_y; two or more unique `ids`; optional `tolerance`. |
| `same_sizes` | `dimension`: width/height; two or more unique `ids`; optional `tolerance`. |
| `distributions` | `axis`: x/y; three or more unique `ids`; adjacent bounding-interval gaps are compared after sorting. Negative gaps flagged. |
| `label_policy` | Optional positive `max_words` (default 6) / `max_cjk_chars` (default 12). Review heuristics, not scientific word limits. |
| `allowed_long_labels` | Map from real cell ID to a nonempty scientific justification. Does not suppress annotation-review hints. |

Geometry tolerance defaults to 0.5 **native draw.io units**, not pixels or millimeters. This is a rounding tolerance, not a publication standard. Unknown fields, duplicate JSON keys, ambiguous bindings and invalid numeric values are rejected.

## Extended optional declarations

| Field | What it does and does not do |
|---|---|
| `view_kind` | One of `architecture`, `architecture_dataflow`, `dataflow`, `mapping`, `timeline`, `mechanism`. Recorded in coverage only. It does not certify that the figure has that genre. |
| `required_ids` | Nonempty list of unique graphic-cell IDs whose source presence is asserted. Missing IDs, layer/root IDs and explicitly hidden/zero-opacity views or descendants of collapsed groups are errors. No occlusion, legibility or semantic-role judgment. |
| `containments` | Entries with `container`, nonempty unique child `ids`, optional nonnegative `tolerance`. Checks whether native rectangular extents fit within the declared host bounds. No assertion of physical ownership or accurate custom-shape interiors. |
| `annotation_exceptions` | Cell-ID → nonempty necessity justification. Suppresses only the annotation heuristic for that ID on the selected page. Missing IDs are errors. |
| `color_policy` | `mode`: `semantic_color` or `monochrome`; nonempty unique `overview_ids` naming actual carriers; optional nonempty `reason` for either mode. Only inventories selected explicit fills and emits review hints. Neither mode needs special permission. |

The [template](../templates/visual-contract.json) uses **generic placeholder IDs** and example semantic roles. Replace them with the actual source IDs and meanings; remove inapplicable fields. Its containers, peer count, palette and declared color mode are illustrative, not task defaults or scientific facts.

## New review heuristics

The label scan flags a few recognizable forms even when short: written `Solid:` / `Dashed:` keys, dimension/schematic disclaimers and “two/multiple use stages” notes. These are **possible** annotation problems, not proof that a legend or condition should be deleted. A direct scientific condition such as “Initially zero-filled” is not on the pattern list. Legitimate exceptions should explain the actual ambiguity resolved. Other unnecessary prose can go undetected.

Overview color uses only the declared major carrier IDs. Explicit hex fills with RGB channel spread greater than 12 are reported as chromatic; near-neutral/`none` fills are counted separately. If semantic-color mode has no detected chromatic fill, a review warning is emitted. The numerical threshold is a simple source heuristic, not color science or a salience standard. A tiny colored child or colored connector does not count unless wrongly declared as an overview carrier; the script cannot judge that declaration. Select an actual header ID if the design colors headers rather than bodies.

Implicit/default fills, HTML color overrides, missing/nonvertex/hidden carriers and zero fill opacity remain unverified. Nonzero transparency, gradients, stylesheets, stencils and render effects are not fully resolved. Monochrome mode with explicit chromatic overview fills prompts review. These color hints do **not** increment formal geometric assertion counts and do not certify contrast, visual prominence or accessibility.

## Geometry and coverage limits

The structural checker runs on all pages; structural errors stop presentation evaluation. Label/annotation hints scan all pages. Exceptions, token bindings and geometry/color declarations apply only to the selected page.

Existing alignment/size/gap checks remain restricted to ordinary explicit-size **same-parent** vertices. Relative/offset/transformed geometry, swimlanes, hidden/collapsed views and different-parent families are skipped with warnings.

New containment checks additionally resolve simple parent translations to a common native coordinate space. They skip unsupported relative/offset/transformed/swimlane geometry and nonrectangular or unresolved named host shapes. These are bounding-rectangle checks, not label containment, edge routing, rounded-corner geometry or physical-scope proof. A visible enclosure does not have to be the child's XML parent; editor grouping and scientific ownership are not equated.

Style checks still compare explicit native values, normalizing hex case; the last duplicate style key wins. Default/inherited styling is not inferred. HTML overrides and placeholders remain limited warnings. Unbound explicit colors prompt review, not a claim that the color has no meaning.

## Mandatory human review

The author can declare a perfectly consistent but scientifically wrong contract. Required IDs can name meaningless boxes. Enclosing a chain in a large rectangle can satisfy every containment assertion while failing an architecture request. One colored carrier can suppress a color warning while the rendered figure is still visually weak.

A source audit does not complete stage 4. At actual review, [quality and delivery](quality-and-delivery.md) governs full/target-size images, main-view/topology, mechanism, annotations, layout and overview color; do not preload that manual merely to invoke this optional checker in stage 3. Never translate a passing audit into “architecture approved”, “paper-quality figure” or user acceptance. The audit cannot expand task scope or override an explicit user limit.
