# Settings and preferences

[简体中文](configuration.zh-CN.md) · [Home](../README.md)

Say “For this figure, use 85 mm, English labels, and 300 dpi” for a one-time setting. Say “Save 85 mm and 300 dpi as preferences for this project” to persist them. You can also ask to view active settings and their sources, remove an individual preference, or reset preferences for the chosen scope.

| Setting | Default and allowed choices |
| --- | --- |
| Purpose, language, and fonts | Research paper, English labels, Arial, and conversation in the user's language. Choose a figure language and fonts available on the machine. |
| Column and width | `column_layout` is `auto` by default and also accepts `single` or `double`. `width_mm` is a positive number or `null` for adaptive width. 85 mm is a common single-column request. `height_mode` accepts `adaptive` or `fixed`. |
| Output | `dpi` is an integer from 72 to 2400, default 300. `background` is a six-digit hex color, default `#FFFFFF`. `output_formats` is a list of strings, default `drawio`, `svg`, and `png`. Use `deliverables` for requested artifact filenames and specify a writable task output directory. |
| Expression and color | Choose `representative_instance`, `abstract_relationships`, `combined`, or `delegate` for the task. The default `ask_or_delegate` handles unresolved consequential choices. The built-in palette is `p02-role-separated-1`, with `semantic_color` or `monochrome` as color modes. |
| Gallery | `builtin` by default, with `combined` and `exclusive` available for declared local indexes. See [external galleries](external-gallery.md). |
| Roles and rounds | `multi-agent` by default. An explicit `single-agent` request is allowed when the task permits it and comes with staged self-checks. The round setting is an integer from 1 to 10, default 2 per production step, subject to task limits. Draft approval is required before native reconstruction. |
| Tool paths | Local draw.io, font, and TeX path hints are advisory and remain subject to live permission and availability checks. |

Settings resolve in this order, from highest to lowest: host permissions and mandatory task constraints, current request, scoped task settings, project preferences, user preferences, built-in defaults. A controlled task can exclude user or project preferences. A conflict with a mandatory constraint pauses the affected action. [Full parameter reference](../references/configuration-and-preferences.md)

Project preferences are stored in `.scientific-figure/preferences.json` in your workspace. User preferences use a separate `preferences.json` in an approved user configuration directory. Both are distinct from the local environment inspection records `environment.json` and `hosts/*.json`. Save reusable settings only. Scientific facts, figure-specific feedback, and temporary permissions belong to the task.

## Local preference commands

Run from your workspace with the Skill installed at the following example location. Set `$skill` to your actual Skill location and run one command at a time. The save, unset, and reset commands write only the specified preferences file. To view user preferences as well, add `--user-prefs` with that file's path.

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
$prefs = '.scientific-figure/preferences.json'
python -B "$skill/scripts/manage_preferences.py" show --project-prefs "$prefs"
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --set dpi=600 --set width_mm=85
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --unset width_mm
python -B "$skill/scripts/manage_preferences.py" save --file "$prefs" --reset
```
