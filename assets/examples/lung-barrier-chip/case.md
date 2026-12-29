# Lung barrier chip

This worked example shows how an editable methods schematic can locate a structure in a device and explain it at a larger scale. It follows the actual layout guide, approved image draft, early draw.io check and reviewed final export. The diagram and its working assets are original and covered by the [repository license](../../../LICENSE).

![Final lung barrier chip at the 170 mm reading width](target-size-preview.png)

[Editable draw.io](figure.drawio) · [SVG](figure.svg) · [Full PNG](figure.png) · [Caption](caption.md)

## 1. Define what the figure should explain

The reader needs to locate the barrier inside the chip and see how a single porous membrane, the two cell layers and their respective channel spaces meet. The scientific brief describes the simplified two-channel barrier and the air–liquid condition. Repeated motifs show qualitative anatomy within one representative device. Cell counts, pore counts and dimensions are schematic. [Scientific brief](meaning.md)

The drawing uses a compact longitudinal cutaway to locate the barrier and a co-oriented detail to show contact and porosity. The reference pass looked at a common enclosure, a local enlargement reached by dashed guides and a visibly selected subset within a larger structure. Those devices informed the spatial correspondence here. [Shared calibration](../shared-calibration/case.md) · [Gamma, Fig. 8](https://people.csail.mit.edu/sanchez/papers/2021.gamma.asplos.pdf#page=6) · [VENOM, Fig. 2](https://arxiv.org/pdf/2310.02065v1#page=3)

## 2. Reserve space and pass the layout guide

The blank layout reserves separate areas for the chip, enlarged section and callouts. At a 643 px reading width, the proposed first line of the endothelial label measured about 148 px against a 161 px label reserve. The layout also set aside space for leader lines, paired zoom guides and the thin interfaces in the detail. [Layout plan](layout-plan.json) · [Blank SVG](layout-reference.svg) · [Blank PNG](layout-reference.png)

The producer viewed the 1286 × 680 PNG and supplied it as the sole entry in the built-in ImageGen tool's `referenced_image_paths` argument. The submitted prompt identified its role as a guide to the space and relative sizes. The call used an opaque background and returned the 1725 × 912 raster. The exact model and seed are unknown. [Exact submitted prompt](draft-prompt.txt) · [Original v01 draft](draft-v01.png)

## 3. Review v01 and confirm the direction

![Approved v01 draft shown at a nominal 170 mm width](draft-v01-preview.png)

Independent science and visual reviewers answered the same three questions from the 643 px preview before checking the full draft and the scientific brief. The overview and detail already worked together. The exact selected span and the lower zoom endpoint differed between views, the pore marks could read as closed voids, and small wedges weakened the epithelial contact. The longest endothelial line had about 3 px of right clearance in the preview.

The user approved the direction of v01 for draw.io reconstruction with four local repairs. Align the selected extent, detail and guide ends. Make the pore openings and both cell contacts clear. Give the full endothelial label more room. The original raster remains the approved direction and comparison baseline.

## 4. Check the hardest native relation early

![Early integrated draw.io export at 643 px](native-early-e01-preview.png)

The early integrated draw.io export tested the same-span crop, the attached upper and lower guides, and the opposing cell contacts together. Both views repeated the same four illustrative cell motifs in the selected span. Each guide joined the corresponding inner roof or floor. The early bright through-slots made the membrane look like several blocks, so the first native candidate added shaded pore walls and rims. At 643 px, independent review still found that the thin, straight marks could look like seams. The straight face line also appeared to cap the pore mouths at full size. [Early editable snapshot](native-early-e01.drawio) · [First native review image](native-v01-preview.png)

The final source widens and curves the pore lips, offsets the throats and removes the face lines across the mouths. The membrane remains one continuous band, with both cell sheets flush against it. Five horizontal label leaders identify the spaces, layers and membrane. The longest label now has about 30 px of right clearance in the reading preview.

## 5. Reuse the same three reader questions

Independent science and visual reviews used the same questions on the draft, first native candidate and final render. At each checkpoint the reviewers started at the intended width, then checked the full image and the relevant scientific and native evidence.

| Reader question | Draft v01 at 643 px | First native at 643 px | Final at 643 px |
| --- | --- | --- | --- |
| Where inside the chip is the barrier, and which part of the chip is shown enlarged? | Dashed guides and repeating layer order identify the region. Motif counts and the lower landing leave the exact extent ambiguous. | The selected anatomy repeats at the larger scale. Both guides meet matching interior boundaries. | A reader can trace the selected span in either direction using the dashed corners, recurring layer order and corresponding motifs. |
| How many membranes separate the two channel spaces in that region, and what makes the separator identifiable as porous? | One shared strip is visible. Closed oval marks and the membrane label imply porosity. | The slots reach both faces. Their narrow profiles can read as joins between blocks. | One continuous band separates the layers. Shaded throats and curved rims mark its openings in the enlarged section. Individual pore details are clearer in the full PNG. |
| Which cells touch each face of the membrane, and what channel space faces the exposed side of each layer? | The named rows and spaces show the correct order. Small gaps appear at some upper cell seams in the full draft. | Both rows visibly meet the membrane, and their tissue labels point into the rows. | The alveolar epithelial sheet touches the air-side face. The pulmonary microvascular endothelial sheet touches the other face and borders the culture-medium channel. The five direct labels stay readable at this width. |

The enlarged detail carries the pore evidence. The overview's tiny marks can still resemble seams at a glance. The user accepted the delivered figure.

## 6. Inspect and replay the source and exports

The final draw.io file contains editable text, cell and pore objects, and groups for both views. Guides attach to the selected extent and detail, and the callout starts attach to their local layer or channel groups. Custom vector contours are stored as draw.io stencils. Their path geometry is editable through the shape editor. In a disposable copy of the first native source, moving the detail and reopening it for export moved both guide ends and all five callout starts with it. This was a saved-copy check. The final source retains the same attachment structure.

Draw.io Desktop 31.4.4 on Windows exported the final PNG and SVG. The PNG is 2008 × 1032 px at 300 ppi. The SVG is 170 mm wide, with live Arial text, flat light paint and embedded draw.io data. A separate SVG render verified the dashed guides, color roles and text positions. The final target preview is a 643 × 330 px reading copy. The drawing uses flat peach for epithelium, teal for endothelium, lilac for the membrane and plum for the zoom cues. [Palette guidance](../../../references/semantic-color.md) · [Export details](../../../references/drawio-execution.md)

To replay the deterministic steps from the repository root, create a scratch directory named `tmp` and use fresh output names. The layout command uses Pillow. The export commands use an existing draw.io Desktop installation.

```sh
python -B scripts/make_layout_reference.py --layout assets/examples/lung-barrier-chip/layout-plan.json --svg tmp/chip-layout.svg --png tmp/chip-layout.png
python -B scripts/check_drawio.py assets/examples/lung-barrier-chip/figure.drawio
python -B scripts/export_drawio.py --source assets/examples/lung-barrier-chip/native-early-e01.drawio --output tmp/chip-early.png --width 643
python -B scripts/export_drawio.py --source assets/examples/lung-barrier-chip/figure.drawio --output tmp/chip-export.svg
python -B scripts/export_drawio.py --source assets/examples/lung-barrier-chip/figure.drawio --output tmp/chip-export.png --width 2008
```

The replay produces raw Desktop exports. The supplied publication files also set SVG physical dimensions, PNG density and explicit light SVG styling. Use the saved v01 PNG as the fixed draft when replaying the comparisons.
