# Semantic color: roles before hues

At the draft stage, decide what the reader should recognize and which evidence should draw attention. At native polish, choose and test the actual color combination within the approved direction and any user or venue requirements.

## Declare a small role table

| Scientific/reading role | What color can carry | Other visible evidence |
|---|---|---|
| Resource, participant or category | Stable family identity across views | Name, symbol and membership |
| Selection or emphasis on a resource or payload | Local focus within its existing family | Selected range, outline or texture |
| An operation or change worth highlighting | Focus on its own mark or route | Endpoints, line style or short action label |
| Payload or metadata | A traceable identity, separately scoped from hardware families | Value/index, field or counterpart |
| Supporting context | Reduced salience | Spatial hierarchy and necessary labels |

Choose hues for supported identities and contrasts that matter to the reading. Keep each selected object's fill in its own family. Apply emphasis through its outline, tone or texture, or accent a distinct operation on its own mark. Pair important color cues with a boundary, shape, position, line style or direct label. Preserve unknown assignments and use actual categories for qualitative keys. Use sequential scales for ordered quantities and diverging scales for ordered departures from a meaningful reference value.

## Choose hue relationships and visual weight

Use the color wheel to compare plausible hue relationships for the figure's jobs:

| Reading job | Hue choice to consider |
|---|---|
| Follow one identity across views, or read a single main mechanism | One hue family with a tonal range and neutral context. |
| Distinguish related groups while keeping their affiliation visible | Neighboring hues. Check the distinction on the actual marks at reading size. |
| Contrast distinct roles or draw attention to a focal step | Contrasting hues, such as a warm–cool or near-complementary pair. Give each hue a clear role and control the emphasis with its area and weight. |
| Recognize several distinct, repeated categories | A qualitative set with visibly separated hues, supported by labels or other cues. A split-complementary or triadic grouping can be considered if it serves those categories. |

Use hue to distinguish roles. Order emphasis with lightness and contour contrast, and tune chroma to the area and weight of the actual marks. Repeated fills can outweigh a thin route or a small decisive comparison. Give the main evidence sufficient weight through its own accent, boundary, route or internal detail while keeping scientific peers comparable.

## Separate fill, stroke and accent

The [p02 library](../assets/palettes.json) gives every color four fields:

| Field | Apply it to | Reading purpose |
|---|---|---|
| `fill` | Regular labelled body or data tile | Form visible group/state areas and visual weight while keeping text readable. |
| `stroke` | Object outlines, normal connectors, arrowheads and essential selection boundaries | Keep relationships visible against both the body and white canvas. |
| `accent` | A local active area, header strip, short badge or selected cell | Draw attention without changing family identity. Keep its `stroke` boundary when needed. |
| `on_accent` | Text directly on the accent surface | Use the supplied light or dark foreground; do not assume white text. |

Use shared `text` on regular fills and the selected `on_accent` on accent surfaces. Use a contrasting `stroke` for thin lines and arrowheads. Light yellow/gold works as a bounded accent area. Emphasize a route with a clear marker or deliberate weight where needed.

Use shared `neutral.fill` for supporting context, `neutral.stroke` for meaningful neutral boundaries/flows and `neutral.guide` only for nonessential grid/reference strokes. Keep the canvas white unless the user requires otherwise. Avoid transparent nested fills that unintentionally mix category colors.

## Select a local combination — not universal meanings

Actually view the [role swatch sheet](../assets/palettes.png) and choose a family/subset for the relations in the figure:

| Palette | Useful expression responsibility |
|---|---|
| `ibm-structure` | Clear resource/mechanism families with light content, strong outlines and local colored emphasis. |
| `tol-soft` | Labelled blocks, matrices or buffers whose content needs a more visible fill while keeping dark text. |
| `tol-contrast` | A few main participants or mechanisms needing an emphatic contrast; colors do not mean good/bad by default. |
| `categorical-eight` | Repeated category identities across related views. Use the needed subset and retain direct labels/position cues for close hues. |

Choose a coherent subset for the intended relationships and visual weights. A tonal or monochrome approach is suitable when it serves the reading or a delivery requirement.

## Legends and validation

Follow [annotation policy](annotation-policy.md): use direct labels where they explain the encoding, and a compact key when a repeated non-obvious mapping needs one. Palette selection alone does not require a legend.

Read the complete target-size color render. Check what attracts attention first, where color leads next, and whether the main evidence stands out alongside peer groups and context. For a consequential choice within the approved scope, compare a plausible local alternative at the same width and layout. A prior render can serve when it isolates the color choice. Check contrast on the actual fills, text, thin lines and markers. Make this comparison within the existing assignment.

When color carries an important identity or priority, or similar lightness leaves the hierarchy uncertain, view an actual grayscale conversion at that size. Answer two questions separately:

1. Can the reader still recover the necessary identities, selections and correspondences through position, boundaries, line styles or labels?
2. Where does attention go first, and does that area contain the main evidence? For balanced comparisons, check that comparable roles retain their intended weight.

Rework a weak distinction or priority within the approved scope. In the existing plan record the swatch subset and role mapping, why the hue and weight suit the task, and the observed target-size result or tradeoff. Include the alternative's effect when compared. Use the [native comparison](quality-and-delivery.md#native-comparison) to judge the whole candidate.

## Sources and palette maintenance

- [IBM technical diagrams — Color](https://www.ibm.com/design/language/infographics/technical-diagrams/design/#color): separate content fills from outlines, connectors and emphasis.
- [IBM color specifications](https://www.ibm.com/design/language/color/): published tonal values and neutrals.
- [Paul Tol's Notes](https://sronpersonalpages.nl/~pault/): labelled-area fills, line colors and qualitative contrast sets.
- [Okabe–Ito Color Universal Design](https://jfly.uni-koeln.de/color/): categorical colors and small-mark/readability considerations.

These references inform color use only; they do not impose another source's layout, font, icon or legend rules. Production uses the frozen local library without fetching these pages.

Maintain values in `assets/palettes.json`; regenerate the matching SVG/PNG with [render_palette_sheet.py](../scripts/render_palette_sheet.py) using an existing suitable font, then actually view the sheet. Its contrast screening serves palette maintenance and is not a required extra step for each figure.
