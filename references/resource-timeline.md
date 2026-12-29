# Resource timeline

**Use when:** overlapping operations, resource occupancy and reuse dependencies explain the mechanism.

## Roles and distinctions

Resource; operation interval; access mode; dependency event; repeated use. Distinguish occupancy from dependency, read from write, completion from coordination and schematic from measured duration. One operation may occupy several resources without being duplicated work.

## Starting organization

Apply the [relation-encoding choice](structural-expression.md#claim-to-witness-pass) on a shared time coordinate. Place work on the resource actually used and let supported ordering/completion relations inform relative placement before routing. Interval endpoints, aligned references or a shared event boundary can carry a relation when its meaning is clear; add explicit dependencies where those cues leave prerequisites ambiguous. A common boundary must not imply unsupported simultaneity. Reserve room for necessary conditions and joins under [annotation policy](annotation-policy.md).

Keep buffer identity traceable across role changes. Duration, dependency and read/write mode are separate channels; operation/access colors retain their meaning across intervals.

## Composition interface

Link to an existing resource or buffer identity rather than inventing another copy. A hierarchy and a timeline have different coordinates. Use a shared timeline for the work whose overlap must be compared; neither a separate panel per step nor a particular lane order follows from the facts.

## Failure and repair

If detours, crossings or crowded joins hinder the answer, reconsider the related intervals, events, lane positions and labels together within the actual approval boundary. Additional waypoints, jump arcs or repeated labels are useful only when the resulting lookup becomes clearer. A necessary return can remain when its identity and endpoints are easy to follow; there is no bend quota. Preserve supplied order and reuse conditions without inventing startup/drain timing or measured durations.

## Review

Use the [target-image lookup](quality-and-delivery.md#read-the-image-before-its-explanation) to check readiness before consumption, completion before reuse and the supported overlap. Separate broader coordination boundaries from local completion where science requires it, and check that interval widths do not imply unavailable measurements.
