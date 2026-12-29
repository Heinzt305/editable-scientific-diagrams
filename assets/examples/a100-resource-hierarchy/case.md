# A100 resource hierarchy

This original illustration and its case materials are covered by the [repository license](../../../LICENSE). The linked publications document the hardware or provide examples of general visual methods and retain their own terms.

![A100 resource hierarchy at nominal 85 mm width](target-size-preview.png)

[Full PNG](figure.png) · [Editable draw.io](figure.drawio) · [SVG](figure.svg) · [Caption](caption.md) · [Scientific basis](meaning.md)

## Reader question

Which resources belong to the GPU, which are shared within one streaming multiprocessor (SM), and which recur inside each of its four partitions? Start with HBM2 outside the die and L2 inside it, then follow the two dashed guides from a selected SM to its enlargement.

## Expression choices

Enclose the four aligned partitions within the enlarged SM. Place the shared L1 resources across their full span and keep the texture units inside the SM, outside the partition frames. Put full local names in Partition 0 and align their counterparts in P1–P3 so a reader can scan across each row. Partition 0 uses extra width for names. The execution marks identify resource types. Use shared span, a representative enlargement, and repeated positions to explain scope in other systems. A separate diagram is useful for exact wiring, execution counts, or the route of a particular memory access.

## Worked example

The original [layout guide](layout-reference.png) ([SVG](layout-reference.svg), [geometry](layout-plan.json)) was the sole image input for the [draft prompt](draft-prompt.txt). It reserves space for the GPU overview, the SM enlargement, the two shared resource bands, the four partitions, and the texture units. [DCP Figure 2](https://arxiv.org/pdf/2410.06553#page=3), [Gemmini Figure 1](https://people.eecs.berkeley.edu/~ysshao/assets/papers/genc2021-dac.pdf#page=1), and [MAESTRO Figure 2](https://arxiv.org/pdf/1805.02566#page=3) provided examples of repetition, hierarchy, and compact labels through visual study.

The user confirmed [draft D4](draft-v04.png) after the four partitions and the SM-level resources became distinguishable at reading width. Editable reconstruction carried the hierarchy into native shapes and attached guides. Later revisions deepened the palette, increased the differences between title and label sizes, and aligned the local rectangles. The approved F4 revision numbers the partitions from 0 to 3, spells out Partition 0, and brings the SM enlargement closer to the overview. The original draft and prompt record the earlier labels and colors. The final figure and caption received scientific review before the user approved the case for this gallery.
