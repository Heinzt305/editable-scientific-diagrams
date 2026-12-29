# Plan and render the layout reference

**Use when:** stage 2 begins a new drawing or expression redesign. Production makes this working layout from the controller's concept after content selection and case viewing.

## Choose the organization before image generation

After case viewing, connect the [chosen evidence](structural-expression.md#choose-a-visual-vocabulary-for-the-answer) for each main question. Locate the entry cue, the decisive relationship and the counterpart or result. For a comparison, test whether corresponding features can be found in both directions. For a process, trace any branch or return through to its next use.

If that reading requires a search across disconnected regions, compare another grouping or route before fixing the reserves. Consider which placement preserves the other main answers at the intended width. Make this comparison conceptually and render only the selected guide.

Allocate space for [evidence depth](visual-structure.md#choose-evidence-depth), [shared anchors](visual-structure.md#coordinate-multiple-views), true endpoints and their labels. Nest reserves where internal alignment or handoff matters. Align [comparable bodies](structural-expression.md#comparable-objects-across-views) while preserving differences of scope and scale. Carry consequential choices and [boundary roles](structural-expression.md#choose-boundaries-by-role) into the plan or prompt.

## Render the blank guide

Render the selected whole arrangement as one SVG/PNG pair. Use neutral rectangles and blank space to reserve areas, including nested reserves. Keep labels, arrows, scientific data and detailed drawings in the concept or actual draft. Region IDs can link to responsibilities in the plan without appearing on the image. The artwork uses the selected boundary cues from the concept.

The helper accepts canvas `width`, `height` and a `regions` array. Each region defines `id`, `x`, `y`, `width`, `height`, with optional `parent_id` for a child. Coordinates are absolute in the canvas. A child lies within its named parent and has a smaller extent. Parents can appear anywhere in the list and render before their descendants. For instance, the following declares one child inside a group:

```json
{"width": 1000, "height": 700, "regions": [
  {"id": "group", "x": 40, "y": 40, "width": 920, "height": 620},
  {"id": "detail", "parent_id": "group", "x": 560, "y": 120, "width": 330, "height": 430}
]}
```

```text
python -B "<SKILL_DIR>/scripts/make_layout_reference.py" --layout "<assigned-output-dir>/layout-plan.json" --svg "<assigned-output-dir>/layout-reference.svg" --png "<assigned-output-dir>/layout-reference.png"
```

The helper rasterizes its SVG rectangles with existing Pillow. Output paths stay within the assigned output directory. Use distinct paths for a revised guide.

## Inspect and pass it as a reference

View the blank PNG at target width. Check the [distribution of space](quality-and-delivery.md#composition-and-aesthetic-judgment) and mentally trace the planned connections. Adjust reserves and clearances before the image call. Only the populated draft can establish the actual reading effect under [direction review](visual-draft.md#review-before-asking-for-approval).

Provide the viewed PNG as a **layout-only guide** through a supported image parameter, an attachment or an authorized path in the drawing brief. For a path, verify that the recipient can read the PNG. Pair it with the selected visual encodings and scientific constraints in the [actual prompt](visual-draft.md#develop-expression-before-fixing-geometry). Explain which reserves and relationships guide the composition and leave incidental geometry open to refinement.

Keep `layout-plan.json`, SVG and PNG with the draft. If an authorized draft revision changes the organization, update the whole guide, including affected child reserves. The [draft protocol](visual-draft.md) governs candidate review and approval.
