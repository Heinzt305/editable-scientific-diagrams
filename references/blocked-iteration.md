# Blocked iteration

**Use when:** traversal of a partitioned domain, reuse and a current active subset explain the computation.

## Roles and distinctions

Logical domain; active selections; fixed/reused portion; advancing portion; accumulated state. Logical extent is not necessarily physical allocation. Iteration direction is not necessarily data movement. Local temporary results are not persistent state.

## Starting organization

Use the varying coordinates to organize the domain. Show fixed and advancing selections through coverage and traceable position rather than a “reuse” label alone. Keep active participants visibly related and retained state near its update. A small selection detail can support a working-set view without dragging dataflow routes across every subdivision.

## Composition interface

Reuse the active subset as the participant in a transformation or resource view. Keep the logical-domain reference sufficient to locate it, without duplicating an entire matrix for every iteration. If exact storage/lane mapping is unknown, do not create one from a schematic subdivision.

## Failure and repair

Use only supplied traversal order and dependencies. Show state continuity when it affects correctness; move detailed derivation to the caption when it is not the main subject. If several snapshots differ only in labels, a shared domain with an explicit advancing selection may communicate more directly.

## Review

Can readers identify what is fixed, what advances and where the active portions meet? Is accumulation continuous instead of independent local results? Are logical extent, physical storage and illustrative counts distinguished? No partition size or speedup is supplied by this card.

## Layout and color contract

Keep the same domain coordinate across iteration views. Color or selection markers may identify fixed/advancing roles, but do not silently change meaning between iterations. A reuse sentence is not a substitute for visible state continuity; do not add unsupported traversal or timing to achieve that visibility.
