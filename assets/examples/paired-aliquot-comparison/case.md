# Paired aliquot comparison

This original hypothetical example follows one diagram from a blank layout guide through a user-approved ImageGen draft to an editable draw.io figure. The example is covered by the [repository license](../../../LICENSE).

![Final paired aliquot comparison at nominal 120 mm width](target-size-preview.png)

[Editable draw.io](figure.drawio) · [SVG](figure.svg) · [Full PNG](figure.png)

## 1. Define the reader question

Use the [scientific brief](meaning.md) to ask which samples supply the two readings and why those readings form a pair. One well-mixed sample supplies equal-volume control and treated aliquots. Each aliquot yields its own readout using the same type of assay under matched conditions.

The [shared-calibration case](../shared-calibration/case.md) informed the common origin and peer branches. The [baseline-correction case](../baseline-correction/case.md) informed the traceable arrow terminals and comparable readout shapes. Here, a fork shows the common sample and a bracket groups the two readings while leaving their routes distinct.

## 2. Render and pass the layout guide

The [layout plan](layout-plan.json) reserves a centered source, two condition areas, two readout areas, and space below for the comparison. The [SVG](layout-reference.svg) and [PNG](layout-reference.png) contain empty rectangles on a neutral background. The guide's positions and sizes are layout reserves. The scientific relationships come from the brief and prompt.

From the repository root, create a scratch directory with `mkdir tmp` if needed. Run this command with Python and Pillow, using fresh output filenames:

```sh
python -B scripts/make_layout_reference.py --layout assets/examples/paired-aliquot-comparison/layout-plan.json --svg tmp/aliquot-layout.svg --png tmp/aliquot-layout.png
```

Open the resulting PNG. In the actual run, the built-in ImageGen tool received the viewed PNG as its sole `referenced_image_paths` entry, with the [exact submitted prompt](draft-prompt.txt) identifying it as the layout-only image to transform. The call returned the [full draft v01](draft-v01.png) at 1536 × 1024 px. The [120 mm draft preview](draft-v01-preview.png) is 454 × 303 px. The tool did not report the exact model or seed. The saved draft supplies a fixed baseline for replaying the approval and reconstruction steps.

## 3. Review and confirm v01

![ImageGen draft v01 at nominal 120 mm width](draft-v01-preview.png)

The science and visual reviews started with the reading-size preview, then checked the full image. Either readout could be traced through its own condition back to the same sample. The bracket grouped the readings, and the draft retained the centered source, two columns, and bottom comparison reserve from the guide.

The central assay note relied on placement to suggest both-branch scope. The split label interrupted the stem, the two fork arms changed color at different points, and the arrow tips stopped short of the receiving boxes. The user approved the direction of draft v01 for draw.io reconstruction and asked for explicit shared assay conditions, consistent fork color, and attached arrow tips. That decision identified the draft and authorized the local changes.

## 4. Rebuild, polish, and export

The [native source](figure.drawio) implements the approved layout with editable labels, shapes, and connected arrows. The annotation names both aliquots and their matched assay conditions. The fork uses one charcoal stroke, and both measurement arrows keep their branch colors and attach to their own readout. The polish pass improved qualifier padding and reduced the split label's weight. The [caption](caption.md) states the supported comparison.

Draw.io Desktop 31.4.4 on Windows exported the [SVG](figure.svg) and [PNG](figure.png) from the polished source. The supplied SVG has a 120 mm width and a portable light presentation with embedded draw.io data. The PNG is 1417 × 946 px at nominal 300 ppi. To test the exporter with fresh files from the repository root:

```sh
python -B scripts/check_drawio.py assets/examples/paired-aliquot-comparison/figure.drawio
python -B scripts/export_drawio.py --source assets/examples/paired-aliquot-comparison/figure.drawio --output tmp/aliquot-export.svg
python -B scripts/export_drawio.py --source assets/examples/paired-aliquot-comparison/figure.drawio --output tmp/aliquot-export.png --width 1417
```

The exporter checks the files and saves the raw exports. The supplied example also sets physical dimensions and PNG density, and normalizes inherited SVG styling. See [export details](../../../references/drawio-execution.md) for executable discovery and physical-size handling.

The final science and visual reviews verified the two independent readout routes and the paired comparison at [120 mm](target-size-preview.png) and full size. A saved-copy move of the control card in the first native version confirmed that its label and attached arrows followed it when draw.io reopened and rendered the copy. The independent comparison bracket has editable free endpoints. Align its ends if a readout moves. The user accepted the delivered figure.
