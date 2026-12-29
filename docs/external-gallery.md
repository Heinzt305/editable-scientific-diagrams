# Use a local external gallery

[简体中文](external-gallery.zh-CN.md) · [Home](../README.md)

Create the gallery in your authorized workspace outside the installed Skill. Keep each index, case record, and figure together under its gallery root. Keep the exact relative record link in the index, including a neutral view if provided. Use stable case IDs, unique across the chosen pool, and declare the revision in the index header. Increase it when you change the accepted inventory, and update it in future tasks.

| Mode | What is searched |
| --- | --- |
| `builtin` | The bundled starter gallery. |
| `combined` | The bundled starter gallery plus the listed local indexes. |
| `exclusive` | Only the listed local indexes. |

In a request, say “Use `combined` with `example-gallery/index.md`, revision `local-demo-1`” or specify `exclusive`. Resolve paths relative to the task file or active working directory. Ask before saving an index selection as a preference.

## Minimal index and case template

You can exercise the following templates locally using the existing Apache-2.0 closed-loop figure. This copy is for learning how index resolution works. For your own gallery, use an authorized image and update its reader question, expression, scope, and attribution. Add an optional target-size preview or editable source as separate relative links.

```text
workspace/
  .agents/skills/editable-scientific-diagrams/
  example-gallery/
    index.md
    local-loop-demo/
      case.md
      figure.png
      LICENSE
```

Put this in `example-gallery/index.md`:

```markdown
# Local gallery

Revision `local-demo-1`.

| Case ID | Reader question | Expression focus |
| --- | --- | --- |
| [local-loop-demo](local-loop-demo/case.md) | When does calibration repeat or stop? | Return path and explicit stop condition |
```

Put this in `example-gallery/local-loop-demo/case.md`:

```markdown
# local-loop-demo

Origin: Unmodified copy of the original Closed-loop Feedback figure from
Editable Scientific Diagrams, starter-8-standalone. Apache-2.0. See [license](LICENSE).

Reader question: When does calibration repeat or stop?
Scientific scope: An illustrative setup. Above tolerance, adjust the same
setup and remeasure. At or below tolerance, accept and stop.
Expression: The branch labels mark disjoint conditions. The return path
re-enters measurement, and the other branch ends at acceptance.
Use and limits: Transfer the readable return/exit distinction. Establish the
measurement, target, tolerance, and adjustment from the current task.

[Full figure](figure.png)
```

After creating the directories and saving both Markdown files as UTF-8, run these commands from the workspace. Set `$skill` to your actual installation directory.

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
Copy-Item -LiteralPath "$skill/assets/examples/closed-loop-feedback/figure.png" -Destination 'example-gallery/local-loop-demo/figure.png'
Copy-Item -LiteralPath "$skill/LICENSE" -Destination 'example-gallery/local-loop-demo/LICENSE'
python -B "$skill/scripts/resolve_gallery.py" --mode builtin --builtin-version starter-8-standalone
python -B "$skill/scripts/resolve_gallery.py" --mode combined --builtin-version starter-8-standalone --external "example-gallery/index.md::local-demo-1"
python -B "$skill/scripts/resolve_gallery.py" --mode exclusive --external "example-gallery/index.md::local-demo-1"
```

The commands should resolve 8, 9, and 1 unique records respectively in this example. Add `--case-id local-loop-demo` to select just the demo in combined or exclusive mode. Open the resolved PNG to verify that the asset is readable and relevant. The resolver checks paths, revisions, IDs, and image file presence. The Skill still needs to inspect the pixels for the reader question.

A missing or mismatched revision, duplicate case ID, or missing relevant image must be resolved within the authorized gallery before drafting. The Skill reports the gap and stops if a suitable image remains unavailable. Declare any replacement local index before using it. [Example-use rules](../references/example-use.md#gallery-inputs)
