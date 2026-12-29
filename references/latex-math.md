# Strict Times New Roman math assets

Read at stage 3 only when the task explicitly requires LaTeX math in Times New Roman. The [renderer](../scripts/render_tnr_math.py) accepts an ID-to-LaTeX JSON object and uses existing **MiKTeX XeLaTeX**, **dvisvgm** and Times New Roman font files. It is independent of any target figure or layout. Other font requirements keep their task-authorized route.

## Inputs and invocation

Classify labels by their supplied semantic/typographic role before selecting formulas. Braces or digits alone do not make an identifier a mathematical expression; ordinary labels follow the task's ordinary-text font. Explicit notation/font requirements prevail, and a genuine expression must not be reclassified to evade a failure. Keep selection/JSON inside output, supply math without dollar delimiters and preserve its source in the manifest. A minimal input is:

```json
{"symbol": "x_{i}", "relation": "u+v=w"}
```

```text
python -B "<SKILL_DIR>/scripts/render_tnr_math.py" --input "<assigned-output-dir>/formulas.json" --output-dir "<assigned-output-dir>/math-v01" --workspace "<assigned-output-dir>" --font-dir "<confirmed-existing-font-directory>" --xelatex "<confirmed-existing-xelatex>" --dvisvgm "<confirmed-existing-dvisvgm>"
```

The font directory supplies times.ttf, timesi.ttf, timesbd.ttf and timesbi.ttf. The tool checks the family names and copies the files into its new output directory. Record host tool paths in the applicable [tooling record](agent-runtime.md#task-tooling-and-environment-records). Reuse confirmed paths and configuration after a read-only existence check. Rediscover them when the environment changes or a failure requires it. When confirmed TeX/dvisvgm binaries, fonts or TeX auxiliary databases lie outside the agent's default terminal sandbox boundary, run `render_tnr_math.py` as a standalone command via the host-authorized execution route recorded in `tooling.md`, scoped to the confirmed binaries and the task-local output directory; keep ordinary permissions whenever the default sandbox permits execution and for all unrelated work.

This route covers the tested Latin/digit math, subscripts/superscripts, parentheses, commas, basic arithmetic/equality/times and roman/italic/bold alphabets. It is not a complete Unicode math engine. Unsupported symbols, missing glyphs or a detected font fallback fail the attempt; retain its diagnostics rather than accepting Computer/Latin Modern or changing the task's font. Constructs outside this helper's coverage keep the task-authorized existing technical route and font requirement; do not force every LaTeX task through this helper. Use trusted formula sources: neither TeX nor the workspace path check is an OS sandbox.

## Outputs and failure boundary

- A new output directory is required; existing destinations are refused. Once work starts, the attempt retains input.json, math-labels.tex, local font files, .runtime logs/XDV/raw SVG, and result.json as reached. Precondition failures do not create an output directory. There is no automatic retry, installation or cleanup.
- MiKTeX configuration, data, install, log, temp and cache overrides are child-process-only and remain inside that directory. Installer, maintenance, diagnosis and write18 are disabled. Parent settings and system files are not changed.
- On success, manifest.json maps input IDs to relative assets/formula-NNN.svg paths, dimensions, LaTeX and font/base size. Actual dvisvgm page filenames are mapped numerically, including zero padding; callers do not guess their names.
- SVGs must be nonempty vector outlines without text/image nodes. XDV font filenames and known CM/LM fallback names are checked against the supplied TNR route, and the tool reports the actual font family in result.json. Use that result for font issues; do not create a second font/payload audit.

Place each formula as a separate native object, keep its source metadata and group it with its host. Use its manifest dimensions and original base size to preserve natural proportions at the actual target size; the renderer's default 32 bp is not the intended drawing size. Cropped SVG bounds vary with the glyph, so do not fit every crop independently to equal dimensions. Apply the shared [type, fit and collision check](annotation-policy.md#type-hierarchy-and-local-consistency), including the host and neighboring rows. The helper does not alter draw.io, choose content/geometry, enforce final reading size or establish visual acceptance. Maintain the current native source; regenerating an asset does not authorize rerunning an old figure builder. Follow [construction](drawio-construction.md), then the actual target/full and source/export checks in [quality and delivery](quality-and-delivery.md).
