# Configuration, public defaults, and user/project preferences

Use this guide when interpreting defaults, applying user or project preferences, resolving conflicts, or handling natural-language preference commands. Keep preferences strictly separate from environment cache files (`environment.json`, `hosts/*.json`).

## 1. Five configurable setting categories

| Category | Configurable fields |
|---|---|
| 1. Document purpose & physical/text specs | `purpose` (e.g., research paper, technical report, slides), `figure_language`, `conversation_language`, `font_family`, `cjk_font_family`, `column_layout` (`single` / `double` / `auto`), `width_mm`, `height_mode`, `dpi`, `background`, `output_formats` |
| 2. Visual evidence, style, layout, color & gallery | `evidence_approach` (`representative_instance` / `abstract_relationships` / `combined` / `delegate`), `palette_id`, `color_mode`, `layout_ownership`, `native_editor`, `gallery_mode` (`builtin` / `combined` / `exclusive`), `external_galleries` |
| 3. Roles, models, rounds & execution scope | `agent_mode` (`multi-agent` / `single-agent`), `model_policy` (inheritance/sharing vs exact model/tier/reasoning/separation), `max_rounds_per_step`, `stop_early_on_quality`, `require_draft_approval`, `web_access_default` |
| 4. Deliverables, retention & output location | `output_dir`, `intermediates_dir` (`work`), `deliverables` (requested final deliverable filenames, distinct from `output_formats`), `preserve_intermediates`, `record_depth` |
| 5. Tool & font paths | `drawio_executable`, `font_dir`, `xelatex_executable`, `dvisvgm_executable` (advisory local path hints only; never override live existence/permission checks) |

**Hard truthfulness boundary:** configuration may **never** fabricate scientific facts, fabricate execution or inspection results, claim independent review in single-agent mode, claim editability for a flattened raster, overwrite existing sources, or widen host/tool permissions.

## 2. Built-in public defaults

When neither the task nor preferences override a setting, apply these public defaults:

| Setting | Built-in public default |
|---|---|
| Purpose | Research paper (`research_paper`) |
| Figure text language & font | English (`en`), **Arial**; for Chinese figure labels use an available sans-serif font; conversation follows the user's language (`match_user`) |
| Dimensions & resolution | Choose single-column or double-column adaptively by purpose and complexity (`85 mm` is a common single-column reference, not a hard requirement); adaptive height; `300 dpi`; white background (`#FFFFFF`) |
| Color, layout & editor | `p02` semantic role palette (`assets/palettes.json`), controller-planned layout, **draw.io** for new figures; maintenance preserves the existing native format |
| Gallery | Built-in starter gallery (`assets/examples/index.md`), `builtin` mode |
| Roles, models & rounds | **Multi-agent** default; host-available models (inheritance/sharing allowed unless constrained); max **2 rounds** per production step; stop early when quality is met; require explicit **draft direction approval**; **no unsolicited web access** |
| Output layout | Separate task deliverables from `work/` intermediates in the authorized output directory |

## 3. User-level and project-level preferences

Optional JSON files stored separately from environment caches:

- **User-level preferences:** `<approved-user-config-dir>/preferences.json`
- **Project-level preferences:** `<workspace>/.scientific-figure/preferences.json`

Manage preferences through natural language or via `scripts/manage_preferences.py` (which only writes to a `preferences.json` outside the read-only Skill installation directory and refuses to overwrite unrelated files):

- **View active resolved settings (read-only):**
  `python -B "<SKILL_DIR>/scripts/manage_preferences.py" show --user-prefs "<user-config-dir>/preferences.json" --project-prefs "<workspace>/.scientific-figure/preferences.json"`
- **Explicitly save or update keys:**
  `python -B "<SKILL_DIR>/scripts/manage_preferences.py" save --file "<path-to-preferences.json>" --set dpi=600 --set column_layout=single`
- **Remove specific saved keys:**
  `python -B "<SKILL_DIR>/scripts/manage_preferences.py" save --file "<path-to-preferences.json>" --unset dpi`
- **Reset all saved keys in a verified `preferences.json`:**
  `python -B "<SKILL_DIR>/scripts/manage_preferences.py" save --file "<path-to-preferences.json>" --reset`

**Non-persistence & non-inheritance rules:**
- **Never** write `preferences.json` unless the user explicitly asks to persist preferences.
- The following items are **rejected from persistence and never auto-inherited** across tasks:
  - Single-figure visual feedback or local tweaks;
  - Scientific facts, claims, or meaning content;
  - Temporary web lookup authorization;
  - Temporary outside-sandbox command authorization (e.g., draw.io/TeX escalation);
  - Release, Git commit/push, or publication authorization.

## 4. Precedence, conflicts, and external task exclusion

Resolve settings strictly in this order:

1. **Non-overridable layer (highest):** host/system permissions, truthfulness invariants, and mandatory/frozen task boundaries.
2. **Current explicit request** (user's live instruction in this session, within layer 1).
3. **Scoped task file** (e.g., supplied TASK/brief constraints).
4. **Project-level preferences** (`<workspace>/.scientific-figure/preferences.json`), unless excluded by the task.
5. **User-level preferences** (`<user-config-dir>/preferences.json`), unless excluded by the task.
6. **Built-in public defaults** (lowest).

**Conflict and exclusion rules:**
- **Conflict with mandatory/frozen task constraints:** if a current request or any non-excluded active preference layer (user preferences, project preferences, or task file) conflicts with a mandatory/frozen task constraint (for example, `agent_mode=single-agent` when the task mandates `multi-agent` isolation, or `max_rounds_per_step` exceeding a frozen cap), `manage_preferences.py` reports `status="conflict"` with the conflicting layer and key (while never relaxing the mandatory value), and the agent must **stop the affected part and escalate to the authorizing party**. Passing `--ignore-user-prefs` and/or `--ignore-project-prefs` excludes those preference layers before conflict resolution.
- **External task exclusion:** an external task invocation may explicitly exclude user preferences (`--ignore-user-prefs`) and/or project preferences (`--ignore-project-prefs`) so controlled runs are unaffected by personal defaults.
- **No privilege escalation from configuration:** a saved preference (such as `web_access_default`, `drawio_executable`, or `agent_mode`) can never grant permission to bypass sandboxes, search the web without live task authorization, install tools, or weaken mandatory task rules.
