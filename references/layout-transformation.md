# Layout transformation

**Use when:** related data is selected, reordered, grouped, interleaved, packed or converted between representations.

## Roles and distinctions

Data identity; before/after representations; transformation; selected subset; downstream consumer. Preserve only supported invariants, including set membership/grouping, count, order, precision, container width or value. Mathematical equivalence establishes neither execution order nor an unspecified element assignment.

## Starting organization

Choose a comparison frame that makes the before/after roles and their correspondence easy to recover at delivered size. A shared coordinate system, stable identities or associated state views can support that lookup; adjacency is useful when it fits the host structure, not a required composition. Let supported ordering, grouping and boundaries show the change. Use a shared output representation to explain both its structure and later use when the same coordinate system suffices.

## Composition interface

A representation may be stored in a resource or consumed by a mechanism, but it is not itself that physical resource. A selected subset belongs to the representation; its supply link must not become a link from the whole container by accident. Use indexing or hierarchy cards only for genuinely additional duties.

## Failure and repair

Add another view only for a meaningful change or scale. Equal group counts do not establish one-to-one placement. Unknown exact mappings stay collective or partial while known group identities/correspondence remain usable; if these too are unknown, report the scientific gap. Packing need not change precision; compaction does not establish total storage savings. Remove obsolete duplicate explanations when adding a shared reference.

## Review

Can identity and the claimed invariants be traced? Does a wider container imply unsupported higher precision? Is preprocessing distinct from runtime use when necessary? Has any newly aligned structure asserted an unknown exact assignment?

## Structural and color contract

Show the supported change in arrangement/occupancy, beyond differently named boxes. Keep a meaningful item or supported set identifiable across the boundaries claimed by the explanation. A local scalar copy cannot stand in for a collection-level change. Decide whether color tracks data identity or representation; do not independently encode both with the same fill. Distinguish an absent entry from an explicitly stored zero.

Distinguish stored fields/entries from explanatory coordinates or state annotations. An address label beside a destination should not look like another stored metadata field unless that is its supplied meaning. The encoding can vary; the reader must be able to tell which marks are contents and which locate or explain them.

## Sparse encoding to materialized dense storage

Use this section when the representation difference is itself a claim. First select its explanatory depth: a supporting format change in a mechanism or tiling overview does not automatically require an address schema or an indexed-decoding walkthrough. A storage/encoding explanation may need that greater precision. Keep the visible difference and correspondence correct at the chosen scope. Separate mathematical sparsity (which values are zero) from storage representation (which entries and metadata are stored). Densifying a representation can preserve every mathematical value, including zeros; it is not pruning, filling every cell with a nonzero, or multiplying data.

A useful witness lets the reader identify:

- **Encoded contents:** the retained payloads and the position metadata needed to locate them, at the fidelity supplied by the task. Do not substitute a full sparse matrix with empty cells for a compressed record layout when the storage distinction matters.
- **Materialized domain:** distinguishable destination positions holding the corresponding values and explicit zero positions. Establish whether a pale/empty glyph means zero, absence, unused space or unknown; appearance alone does not define it.
- **Correspondence:** keep the payload recognizable across the displayed change. At an overview/example scale, simple values, stable marks, a shared coordinate frame or direct selection can make the relevant association legible. When the question is indexed placement or decoding, the supplied metadata/coordinates must identify the destination independently; do not substitute matching names or a generic arrow for that mechanism. Do not require an exact field/address system merely to illustrate a supporting format change.
- **Necessary condition:** initialization before writing stays explicit when required. Result zeros alone do not establish that order.

## Choose evidence for the actual claim

| Reader needs to understand | Evidence the chosen witness must carry |
|---|---|
| Supporting format change in a mechanism/tiling overview | Recognizable encoded versus materialized contents, correct zero/absence semantics, and an association to the shared result/consumer at the chosen scale; a complete metadata schema is not compulsory. |
| One indexed write or selection | Which displayed metadata identifies which destination, and which payload arrives there. One record may suffice. |
| Encoded versus materialized storage | What the encoded collection stores, what the destination domain materializes, and how corresponding payloads and zero/absence states differ across those representations. A highlighted scalar copy alone does not establish this distinction. |
| Reordering or packing without materialization | The supported identity/order/grouping change across the relevant representations and, when central, why the result fits its consumer. Keep unknown exact assignments partial; do not import zero filling, sparsity or precision changes from a case. |

At the chosen explanatory depth, use enough distinguishable content to expose the representation difference and check the displayed correspondence; a precise collection/field layout is needed when that is the question, not as a default for every overview. A single item is sufficient only when the surrounding representation already makes that claim visible. There is no compulsory entry count, matrix, panel split or orientation. A record collection can be partial, and a materialized domain need not be a rectangular grid. Keep the local witness subordinate to an architecture main view when both are requested.

Choose the evidence level deliberately under the [illustrative-instance policy](meaning-contract.md#illustrative-instances). A simple constructed numerical instance can be clearer than arbitrary symbolic addresses; a partial symbolic span is also valid. Neither asserts measured dimensions, density, bitwidth, banking or physical allocation. Preserve a consequential unknown mapping instead of fabricating an implementation, and respect explicit task restrictions.

## Read the change at delivered size

**Representation recognition.** Read how the contents, grouping, positions and occupied or absent entries change. When both item identity and collection structure matter, trace the example and ask what the surrounding marks establish about the collection's extent, order or grouping. Use a second visible member or the shared boundaries to test the pattern beyond the highlight. For an access claim, locate the relevant unit before and after and check how its known arrangement supports access by the consumer. Evidence might show the access unit while a label gives a supported outcome whose physical details are unknown.

**Two-way correspondence.** For an indexed-write or decoding claim, use a displayed field and the destination's position cues to identify its intended location, then check that the same payload arrives there. Reverse the check for the selected destinations. Arrows can assist lookup but should not be the only definition of an otherwise unidentified position. For a broader mechanism/tiling overview, inspect the association and payload/state continuity at its selected scale rather than demanding an address-decoding proof. Check that shown zero positions have no corresponding nonzero entry within the represented extent; partial views cannot prove facts about omitted records. Keep identities stable and avoid extra/duplicate values unless the transformation calls for them.

**Reading effort.** Check how many lookups the reader needs and what the grouping or alignment already establishes. A partial symbolic view can support the required correspondence at its stated scope. If matching small labels carries most of the work, revisit the comparison frame or strengthen the visible association.

## Preserve the host and the requested view

A format transformation can be the local mechanism in a larger architecture. Keep its supported host, executor and consumer identifiable rather than expanding the transformation into the whole figure. Stage views are representations, not proof of new physical resources. Main-view responsibility comes from the reader question, not from the detail this card makes easiest to draw.
