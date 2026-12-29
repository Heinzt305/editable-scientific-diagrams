# Visual examples: select, actually view, transfer carefully

**Use when:** entering stage 2 for a new drawing, redesign, or expression restructuring; or maintaining a local teaching gallery in an authorized task. Sections 1–3 govern diagram production. Section 4 governs adding or updating local gallery cases.

## 1. Scope and selection

For new or restructured expression, the controller (or single agent when explicitly selected) must select, actually view, and compare matched accepted cases before drafting, writing figure-building code, or changing native expression. Follow [revision scope](../workflows/revise.md#1-resolve-source-and-scope) for an approved continuation, review-only, export-only, or wording/technical maintenance preserving expression. Content planning stops before case viewing.

Start from the reader questions. Discover cases strictly within the authorized gallery pool below. Read each selected case record for its scope and non-transfer limits. Choose cases for unresolved decisions—such as whole-figure organization, shared vs. local scope, cross-scale correspondence, temporal overlap, or reading-size emphasis. A case from another scientific field can solve the same visual reading problem.

Continue selecting and viewing cases until the viewed evidence addresses the main organization and consequential reading difficulties; there is no fixed quota or upper limit. Provenance URLs inside case notes never authorize fetching external papers or unapproved galleries.

<a id="gallery-inputs"></a>
### Gallery inputs (built-in, external, combined, and exclusive)

- **Built-in starter gallery (default):** [assets/examples/index.md](../assets/examples/index.md) (original Apache-2.0 cases, with neutral teaching views where listed).
- **External local galleries:** a user or task may declare one or more local Markdown gallery indexes with a revision/version identifier (for example `Gallery: path/to/gallery/index.md (rev 1)`). Resolve relative index paths against the task file directory or the active working directory.
- **Discovery modes:**
  - `builtin` (default): use only the bundled starter gallery.
  - `combined`: search both the bundled starter gallery and declared external local galleries.
  - `exclusive`: search **only** the declared external or named gallery index (for example, using only a task-supplied gallery).
- **Exact index-link resolution:** always follow the **exact relative link target** listed in the gallery index (do not hardcode `case.md`—when an index entry points to a neutral teaching view such as `shared-calibration/neutral.md` or `lung-barrier-chip/neutral.md`, open that record first). Resolve every relative image link inside the opened record relative to that record's directory, keeping all resolved paths inside the gallery root.
- **Helper script:** `python -B "<SKILL_DIR>/scripts/resolve_gallery.py"` validates gallery indexes and revision headers, resolves exact record and image paths across `builtin` / `combined` / `exclusive` modes, and stops without unauthorized fallback when the authorized pool contains duplicate case IDs, a gallery lacks required revision metadata or fails a version check (`--external "<path/to/index.md>::<expected-revision>"` or `--builtin-version "<expected-revision>"`), or no matching case has a viewable image.

## 2. Actually view before drawing

Resolve each selected case's local image path relative to its record and inspect the full PNG/JPEG image using the host's image-viewing capability (pass resolved absolute paths). View a supplied crop or target-size preview as well when reading scale matters. Opening a filename, XML/SVG source, prose summary, or script output is **not** viewing the image.

Trace the relevant relationship directly in the pixels: locate counterparts, boundaries, actions, or state changes and observe how grouping, proportion, spacing, or contrast makes them readable—and what they cost elsewhere in the figure.

If a task explicitly authorizes a specific local reference image or read-only external lookup for an expression problem, inspect it separately and distinguish viewed pixels from captions or descriptions. Neither replaces required viewing of accepted cases or authorizes mutating the gallery.

**Missing-match stop rule:** count only relevant accepted cases actually viewed. If the authorized gallery pool (including an exclusive gallery) has no matching case for a consequential expression problem, or if the referenced image is missing, unreadable, or fails to open:
1. Record the gallery index path(s), revision(s), case ID(s) checked, and the missing expression relation or viewing obstacle.
2. **Stop before drafting or editing native source** and report the gap to the user or task caller.
3. **Never** fall back to an unauthorized gallery, download replacements, search the web without authorization, use an unrelated filler image, or substitute native construction for a visual draft.

Reuse a viewed case within the same valid context. Reopen the image after a known change, or after a restart/compaction when visual evidence is no longer in context.

## 3. Bound the transfer and record it once

Adapt the useful visual relationship to the current task's science and explicit constraints. Leave the case's own science, counts, sequence, layout geometry, and palette with the case unless independently supported. When consulting a counterexample, state what failure to avoid.

In `semantic-plan.md`, record the case ID, actually viewed image path, concrete visual observation, current relation it informs, and what is borrowed versus excluded. Briefly explain why expression coverage is sufficient or what gap stopped execution.

## 4. Maintain or add local gallery cases (authorized tasks only)

In a separately authorized gallery-maintenance task, prepare a case directory under `<gallery>/<case-id>/` with a case record (such as `case.md` and optional `neutral.md`) and a local PNG/JPEG full image (plus optional preview/crop/editable source). Use relative paths, verify licensing/redistribution terms, retain provenance, and distinguish originals from prepared neutral views or previews.

Each case record should document:

| Field | Content |
|---|---|
| Identity and provenance | Stable case ID; author/source/license, redistribution terms, and whether original or prepared view |
| Reader question | What the reader needs to understand; role as positive example, contrast, or counterexample |
| Internal scientific facts | Supported identities, relations, quantities, and unknowns within this example only |
| Expression choices | Selected carriers, grouping, emphasis, and visible reading benefit or limit |
| Applicability and non-transfer | Which visual relation transfers and what case-specific facts/layout must not be imported |
| Viewable artifacts | Relative full-image path and any optional preview/editable source paths |

Actually view the full image and confirm the record distinguishes facts from expression choices before registering it in the gallery's `index.md` with an updated revision identifier. Never mutate an active diagram run's gallery inputs mid-run.
