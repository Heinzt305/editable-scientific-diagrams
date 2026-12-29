# Request examples

[简体中文](requests.zh-CN.md) · [Home](../README.md)

Start with “Use Editable Scientific Diagrams” and attach the authorized inputs named in your request. A short request can stay in conversation. In a detailed request, add the intended reader, what they should be able to trace, evidence and its limits, figure specifications, and the step at which to stop. For proposed new expression, you can specify a representative instance or abstract relationships, combine them with distinct roles, or delegate the evidence choice explicitly.

| Task | Short request | Detailed request |
| --- | --- | --- |
| Draw from text | Draw how two channels share a calibration reference. | Draw two independent measurement channels with one common calibration unit described below. Let the reader distinguish common from channel-local components. Use an abstract schematic, English labels, and an 85 mm target width. Show the draft for approval. |
| Redraw a reference | Redraw my attached timing figure as an editable diagram. | Redraw the attached timing figure. Show whether acquisition of B overlaps analysis of A. Use the supplied intervals and show the draft first. Preserve any unknown timing gaps in the source. |
| Extract from a paper | Make a diagram from the paper excerpt and table I attached. | Extract the object identities and supported relations from the supplied text and table. Note their locations, flag ambiguous values, and build a draft for the supported relation after checking meaning. Use an abstract schematic. |
| Work from a sketch | Turn my annotated sketch into an editable figure. | Use the attached annotated sketch. The two cuts run in the same viewing direction. Show which passes through the cavity and flag any unclear notes before preparing a draft. |
| Meaning only | Organize the scientific meaning and stop. | Write a `meaning.md` from my notes. Record the reader question, supported relations, main and supporting knowledge, uncertain details, and my choice of an abstract schematic. Check whether the record answers each reader question and stop at intake. |
| Review only | Review this figure at its intended width. | Inspect the supplied final figure at 85 mm and at full resolution. Check the reader's ability to follow the feedback and stop branches. Report concrete problems and leave the files intact. |
| Modify | Fix these two labels in my draw.io figure. | Update only the spelling of the two supplied labels in the maintained `.drawio`. Preserve the relationships and attached connectors, use a new output path, and provide a fresh render. |
| Polish | Improve label and line readability in this draw.io figure. | Polish the approved layout at its target width. Check label spacing, routes, and contrast, then show the current and revised figures at the same width. Preserve the existing science and explanation order. |
| Export only | Export this draw.io source to SVG and PNG. | Export the supplied `.drawio` to a fresh directory, 85 mm wide and 300 dpi for PNG. Verify the source-matched SVG and PNG and keep the source unchanged. |
| Resume | Continue from the approved draft and the run record. | Resume the approved draft in the attached plan and approval record. Check the latest source, remaining issues, and confirmed approvals before continuing the authorized native edit. |

## Optional request outline

```text
Use Editable Scientific Diagrams.
Operation and stop point:
Authorized inputs and what each supports:
Reader question and main relation:
Evidence approach (my choice, or delegated):
Width, language, font, formats, and output location:
Approved version and remaining issues, if resuming:
```

For reusable records, the optional [scientific meaning](../templates/meaning.md) and [semantic plan](../templates/semantic-plan.md) templates keep the scientific input and visual decisions separate. [Configuration](configuration.md)
