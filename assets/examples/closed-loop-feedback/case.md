# Closed-loop calibration

This original, synthetic teaching figure is covered by the [repository license](../../../LICENSE).

![Closed-loop calibration at nominal 85 mm width](target-size-preview.png)

[Full PNG](figure.png) · [Editable draw.io](figure.drawio) · [SVG](figure.svg) · [Caption](caption.md)

## Reader question

Which result determines whether to adjust and measure again or accept the result and stop? The target and tolerance stay fixed. The current measurement supplies the absolute deviation. A deviation greater than tolerance triggers adjustment of the same setup and a new measurement. A deviation at or below tolerance ends the procedure.

## Expression choices

The comparison has two mutually exclusive paths. Write each condition next to its own route, return the adjustment path to measurement, and terminate the acceptance path. Those endpoints make the loop and the stopping condition readable at single-column width. Use this pattern for a decision that genuinely repeats measurement or evaluation. The synthetic setup establishes no adjustment rule, iteration count, or convergence speed.

## Worked example

The [layout guide](layout-reference.png) ([editable SVG](layout-reference.svg)) reserved the measurement, comparison, adjustment and exit areas. It was the sole visual reference supplied to ImageGen with the [draft prompt](draft-prompt.txt). The user approved the [draft](draft-v01.png) and asked for larger formula and condition labels while retaining both paths and the layout. The editable figure preserves the two conditions and all arrow endpoints. The PNG and SVG derive from that source. Final figure and caption received scientific review and the candidate example was approved after the user saw the final image.
