# Create or plan a scientific figure

Use the authorized scope established at [Start from the request](../SKILL.md#start-from-the-request). Run the startup [environment check](../references/environment-and-workspace.md) and load active [configuration and preferences](../references/configuration-and-preferences.md) first.

By default, the controller decides, production builds each candidate, and science checks claims under [agent runtime](../references/agent-runtime.md). When the user explicitly selects single-agent mode and the task permits it, execute the same stages sequentially as self-checks under [single-agent mode](../references/single-agent.md). Keep final deliverables in the task output root and intermediate artifacts under `work/`.

## 1. Understand and select content

Use the authorized inputs (text, reference figure, paper/document, sketch, existing native file, or `meaning`) and valid prior decisions to establish the reader question(s), knowledge priorities, supported answer, and unknowns. Apply the [meaning contract](../references/meaning-contract.md) proportionately: keep simple briefs in conversation, or save a standalone `meaning.md` for complex or resumable tasks, and in both cases run the meaning-only reader-question coverage and knowledge-priority check before visual choices. Separately establish [explanation responsibilities and evidence approach](../references/expression-methods.md) (representative instance, abstract relationships, explicit combination, or user-delegated choice for this task).

Science checks the supported answer (or single agent performs a dedicated scientific check pass). The controller decides and records emphasis and depth under [visual structure](../references/visual-structure.md). Ask only about consequential gaps that authorized materials cannot resolve. **Content planning only stops here, before visual choices.**

## 2. Develop and approve the visual draft — production step 1

Select, actually view, and compare matched accepted cases from the authorized gallery pool under [example use](../references/example-use.md) (following exact index links such as `neutral.md` or `case.md` and relative image paths). Stop before drafting if no authorized case fits or can be viewed.

Choose the visual concept, including [semantic color roles](../references/semantic-color.md) where relevant. Production creates and views the [blank SVG/PNG layout reference](../references/layout-reference.md) and generates one complete raster draft under [expression mode](../roles/expression.md) using the verified host image capability. Science checks visible claims. The controller applies [direction review](../references/visual-draft.md#review-before-asking-for-approval) (and matched-width [source comparison](../references/quality-and-delivery.md#compare-with-the-source-at-reading-size) when a reference figure applies) to decide whether to revise within step limits, present the identified draft for explicit user direction approval, or stop. **Native work does not begin without explicit user approval.**

## 3. Reconstruct and export — production step 2

After receiving explicit user approval (or reusing a valid approved draft within its scope), production builds and exports the editable `.drawio` source under [native mode](../roles/native.md), including the [early native preflight](../references/drawio-construction.md#first-native-structure), structural check (`scripts/check_drawio.py`), and verified [required host execution route](../references/drawio-execution.md#required-host-execution-route). The controller inspects target-size then full renders using [native comparison](../references/quality-and-delivery.md#native-comparison), and science checks actual visible claims. A conflict that would change the main explanation or a user-fixed requirement stops for a new decision.

## 4. Tune routes, palette, and appearance; deliver — production step 3

Production refines positions, ports, routes, typography, and local `p02` semantic color within the approved direction under [polish mode](../roles/polish.md). The controller applies [native comparison](../references/quality-and-delivery.md#native-comparison), [color validation](../references/semantic-color.md#legends-and-validation), and [blocking-defect checks](../references/quality-and-delivery.md#blocking-defects-and-statuses), and science rechecks any affected claims.

Assemble the requested deliverables (`figure.drawio`, `figure.svg`, `figure.png`, `target-size-preview.png`, `caption-and-text.md`, `semantic-plan.md`) from the adopted candidate while preserving `work/` intermediates (layout guide, prompts/drafts, approvals, candidates, and runtime logs). Stop at quality or the step limit; keep execution completion, expression readiness, and final user evaluation distinct.
