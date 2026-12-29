# Indexed encoding

**Use when:** source positions, identifiers, offsets, selected ranges and encoded records must be traced.

## Roles and distinctions

Source item; index/identifier; selected range; encoded record; fields. Check relevant index origin, address units, endpoint convention, absence versus stored zero, logical significance versus byte order, element precision versus container width.

## Starting organization

Use the encoded record or selected range as a shared reference for index interpretation and subsequent use. Preserve item identity across the views. Place field labels/widths at the fields, and range endpoints at the boundaries they select. A representative record can explain repetition without repeating the entire field description.

## Composition interface

The record can also be a layout-transformation destination or a dataflow source. Reuse its identity and required coordinates; do not create another container only to repeat a storage name. A collection-level access does not authorize inventing per-field consumers.

## Failure and repair

Do not fill unknown entries to make the pattern regular. A schema can show a field width without claiming occupancy or endianness. Avoid displaying a formula, banner and record that all restate the same fact. If a range guide crosses labels, reorganize the shared reference and its nearby annotations.

## Review

At intended size, trace one known item through the visible field or selector to its actual counterpart. Check the mapping and its reading cost separately. Use a simpler instance, shared anchor or distinguishable paired cue if a central correspondence requires too much lookup. Then check affected boundary cases, including units, endpoints, container totals and absence versus stored zero.

## Structural and color contract

For an encoding-centered figure, a field layout or traceable example must carry the claim; “values + positions” alone is a description, not the encoding mechanism. Align comparable field boundaries when widths/coordinates are known. Do not let field-color classes collide with per-item identity colors. Apply the [illustrative-instance policy](meaning-contract.md#illustrative-instances); select any scope/illustration wording through [annotation policy](annotation-policy.md#avoid-defensive-qualifiers), rather than automatically adding a non-measured-status label.

When indexed decoding is the explanatory job, retain a visible identifier for the position field and its destination, rather than only two generic field names. A supporting reconstruction in a broader mechanism overview uses the depth selected in [layout transformation](layout-transformation.md#choose-evidence-for-the-actual-claim), without automatically opening a detailed encoding view. Follow [layout transformation](layout-transformation.md) for the additional storage/zero witness: tracing one field proves neither the complete representation difference nor an unknown addressing scheme. Do not infer an index origin, linearization order or field width from convenient geometry.

## Keep a local encoding view local when required

An architecture-with-dataflow task may need this card as an embedded or anchored witness rather than the main figure. A correct nonzero-record-to-array mapping does not replace resource ownership or executor placement. Choose its responsibility after the main-view decision; do not let field detail erase the system. Apply [annotation policy](annotation-policy.md): direct identity/selection can avoid a one-off linestyle legend, but preserve any necessary key and initial-state condition.
