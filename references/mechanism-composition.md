# Mechanism composition

**Use when:** a method/architecture overview must show what the proposed mechanism changes, the objects it acts on, and how complementary mechanisms cooperate. This complements the six other relationship cards without turning all scientific drawings into dataflow diagrams.

## Roles and relationships

Identify the common input/output or baseline object, changed component(s), essential intermediate representation, and any bypass/shared path. Use only supplied order, dependency and merge semantics. A conceptual decomposition does not prove an execution schedule or physical implementation.

## Starting organization

Let the shared object carry context once. Put the principal change where its effect is visible: a modified representation, selected region, alternative path or operation. Complementary regions should explain different mechanisms, not duplicate the same input/output sequence with longer labels.

For model compression, a structured weight/state view may carry the change more directly than a “prune → compensate” pair of text boxes. For a hardware change, the altered resource/connection should dominate rather than a full chip overview. These are choices, not required drawing instructions for planning-only tasks.

## Composition interface

Share an object only when it is the same instance and compatible state. A changed representation is traceable to the original, not automatically identical to it. Use the other cards for precise indexing, partitioning, residency or timing; they need not become separate panels.

Keep runtime behavior distinct from mathematical equivalence. Unknown element assignments stay collective. Proposed hardware is labeled as a proposal, not a fact about an existing device.

## Failure and repair

If every region is a title and an explanatory sentence, bring the mechanism itself into the structure. If the figure is overloaded, remove duplicated background before dropping necessary invariants. If a baseline comparison duplicates everything, reuse its common reference and keep the meaningful differences visible.

## Review and evidence

Can a reader identify the shared object, changed mechanism and effect without reading the full caption? Are the region relationships scientific, rather than just left-to-right ordering? This is a new expression card in this update, not a benchmark-proven recipe; validate on actual task figures.

## Layout and color contract

Use each core claim's visible witness and a deliberate spatial grammar, not simply equal cards. Shared objects, local differences and direct correspondence should make the method visible. Keep method-variant color distinct from data-format and resource-type color; define scope explicitly when several channels coexist. See [structural expression](structural-expression.md) and [semantic color](semantic-color.md).

## View-role safeguard

Choose the main view from the requested explanatory job. For hardware-aware mechanisms, preserve the supported architecture and anchor local mechanisms within it; use [architecture topology](architecture-topology.md). For algorithmic overviews, do not force hardware boxes, serial steps or a separate overview panel. New detail should replace redundant explanation, not accumulate beside it.
