"""User/project preferences validation, precedence resolution, and explicit persistence (Python 3.8+, stdlib only).

Keeps preferences strictly separate from environment cache files.
Never writes files unless an explicit save/reset command is invoked.
Refuses targets inside the read-only Skill installation directory or non-preferences existing files.
Rejects non-inheritable feedback, scientific facts, credentials, and privilege escalations.
"""
import argparse
import json
from pathlib import Path
import re
import sys

PREFS_SCHEMA_VERSION = 1
SKILL_ROOT = Path(__file__).resolve().parent.parent.resolve()
ALLOWED_PREFS_FILENAME = "preferences.json"

PUBLIC_DEFAULTS = {
    # 1. Purpose, language, font, size, format
    "purpose": "research_paper",
    "figure_language": "en",
    "conversation_language": "match_user",
    "font_family": "Arial",
    "cjk_font_family": "auto_sans_serif",
    "column_layout": "auto",
    "width_mm": None,  # adaptive; 85 mm is a common single-column reference
    "height_mode": "adaptive",
    "dpi": 300,
    "background": "#FFFFFF",
    "output_formats": ["drawio", "svg", "png"],
    # 2. Evidence, style, layout, color, gallery
    "evidence_approach": "ask_or_delegate",
    "palette_id": "p02-role-separated-1",
    "color_mode": "semantic_color",
    "layout_ownership": "controller",
    "native_editor": "drawio",
    "gallery_mode": "builtin",
    "external_galleries": [],
    # 3. Roles, models, rounds, execution scope
    "agent_mode": "multi-agent",
    "model_policy": "host_inherit_allow_sharing",
    "max_rounds_per_step": 2,
    "stop_early_on_quality": True,
    "require_draft_approval": True,
    "web_access_default": "disabled",
    # 4. Deliverables, retention, output layout
    "output_dir": None,
    "intermediates_dir": "work",
    "deliverables": [
        "figure.drawio",
        "figure.svg",
        "figure.png",
        "target-size-preview.png",
        "caption-and-text.md",
        "semantic-plan.md",
    ],
    "preserve_intermediates": True,
    "record_depth": "standard",
    # 5. Advisory local tool/font path hints (never bypass live checks)
    "drawio_executable": None,
    "font_dir": None,
    "xelatex_executable": None,
    "dvisvgm_executable": None,
}

FORBIDDEN_KEYS = {
    "single_figure_feedback",
    "feedback",
    "scientific_facts",
    "meaning",
    "web_authorized",
    "command_authorized",
    "bypass_sandbox",
    "require_escalated",
    "release_authorized",
    "git_authorized",
    "skip_scientific_check",
    "claim_independent_review",
    "overwrite_existing_source",
    "embed_raster_as_editable",
}

SECRET_KEY_RE = re.compile(r"(token|secret|password|passwd|api[_-]?key|credential|cookie|authorization)", re.IGNORECASE)

ENUM_VALIDATORS = {
    "column_layout": {"single", "double", "auto"},
    "height_mode": {"adaptive", "fixed"},
    "evidence_approach": {"representative_instance", "abstract_relationships", "combined", "delegate", "ask_or_delegate"},
    "color_mode": {"semantic_color", "monochrome"},
    "layout_ownership": {"controller", "user_fixed"},
    "native_editor": {"drawio", "keep_existing"},
    "gallery_mode": {"builtin", "combined", "exclusive"},
    "agent_mode": {"multi-agent", "single-agent"},
    "web_access_default": {"disabled", "ask"},  # Never auto-authorize web access via config
    "record_depth": {"concise", "standard", "full"},
}


class PreferenceError(ValueError):
    """Invalid preference key, value, target file, schema, or forbidden persistence attempt."""


def _inside(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def validate_target_path(path, skill_root=SKILL_ROOT):
    """Verify target path is a preferences.json outside the read-only Skill installation directory."""
    raw = Path(path).expanduser()
    resolved = raw.resolve()
    skill_resolved = Path(skill_root).resolve()

    if raw.is_symlink():
        raise PreferenceError(f"Refusing to write preferences through symlink: {raw}")
    if _inside(resolved, skill_resolved):
        raise PreferenceError(f"Refusing to write preferences inside read-only Skill directory: {resolved}")
    if raw.name != ALLOWED_PREFS_FILENAME or resolved.name != ALLOWED_PREFS_FILENAME:
        raise PreferenceError(
            f"Preferences target must be named '{ALLOWED_PREFS_FILENAME}', refusing to touch: {resolved}"
        )
    if resolved.exists() and not resolved.is_file():
        raise PreferenceError(f"Preferences target exists and is not a regular file: {resolved}")
    return resolved


def validate_setting(key, value):
    if key in FORBIDDEN_KEYS or SECRET_KEY_RE.search(key):
        raise PreferenceError(f"Key '{key}' is forbidden in preferences (non-inheritable or sensitive).")
    if key not in PUBLIC_DEFAULTS:
        raise PreferenceError(f"Unknown preference key '{key}'.")
    if key in ENUM_VALIDATORS:
        if value not in ENUM_VALIDATORS[key]:
            raise PreferenceError(f"Invalid value '{value}' for '{key}'; allowed: {sorted(ENUM_VALIDATORS[key])}.")
    elif key == "dpi":
        if isinstance(value, bool) or not isinstance(value, int) or value < 72 or value > 2400:
            raise PreferenceError("'dpi' must be an integer between 72 and 2400.")
    elif key == "max_rounds_per_step":
        if isinstance(value, bool) or not isinstance(value, int) or value < 1 or value > 10:
            raise PreferenceError("'max_rounds_per_step' must be an integer between 1 and 10.")
    elif key == "width_mm":
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0):
            raise PreferenceError("'width_mm' must be a positive number or null.")
    elif key in ("stop_early_on_quality", "require_draft_approval", "preserve_intermediates"):
        if not isinstance(value, bool):
            raise PreferenceError(f"'{key}' must be a boolean.")
        if key == "require_draft_approval" and value is False:
            raise PreferenceError("Preferences cannot disable draft direction approval globally.")
    elif key in ("output_formats", "external_galleries", "deliverables"):
        if not isinstance(value, list) or not all(isinstance(x, str) and x.strip() for x in value):
            raise PreferenceError(f"'{key}' must be a list of non-empty strings.")
    elif key == "background":
        if not isinstance(value, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", value):
            raise PreferenceError("'background' must be a 6-digit hex color such as '#FFFFFF'.")
    else:
        if value is not None and not isinstance(value, str):
            raise PreferenceError(f"'{key}' must be a string or null.")
    return value


def validate_preferences_dict(data, require_schema_wrapper=False):
    if not isinstance(data, dict):
        raise PreferenceError("Preferences payload must be a JSON object.")
    if require_schema_wrapper:
        if set(data.keys()) - {"schema_version", "settings"}:
            raise PreferenceError("Existing file has unexpected top-level keys; refusing to treat as preferences.json.")
        sv = data.get("schema_version")
        if isinstance(sv, bool) or not isinstance(sv, int) or "settings" not in data:
            raise PreferenceError("Existing file is missing a valid preferences schema_version/settings structure.")
        settings = data["settings"]
    else:
        if "settings" in data and set(data.keys()) <= {"schema_version", "settings"}:
            settings = data["settings"]
        else:
            settings = data
    if not isinstance(settings, dict):
        raise PreferenceError("'settings' must be a JSON object.")
    validated = {}
    for k, v in settings.items():
        validated[k] = validate_setting(k, v)
    return validated


def load_preferences_file(path, require_schema_wrapper=False):
    if not path:
        return {}
    p = Path(path).expanduser()
    if not p.is_file():
        return {}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PreferenceError(f"Failed to read preferences file {p}: {exc}") from exc
    return validate_preferences_dict(raw, require_schema_wrapper=require_schema_wrapper)


def save_preferences_file(path, updates, unset=None, reset_all=False, skill_root=SKILL_ROOT):
    """Explicitly persist validated preference changes after verifying the target path and any existing file."""
    p = validate_target_path(path, skill_root=skill_root)
    # Even on --reset, verify any existing file is a valid preferences file before replacing it.
    existing = load_preferences_file(p, require_schema_wrapper=True) if p.is_file() else {}
    current = {} if reset_all else existing
    for key in (unset or []):
        current.pop(key, None)
    for k, v in (updates or {}).items():
        current[k] = validate_setting(k, v)
    payload = {
        "schema_version": PREFS_SCHEMA_VERSION,
        "settings": current,
    }
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(p)
    return payload


def resolve_preferences(
    user_prefs_path=None,
    project_prefs_path=None,
    task_constraints=None,
    mandatory_task_constraints=None,
    current_request=None,
    ignore_user_prefs=False,
    ignore_project_prefs=False,
):
    """Resolve effective settings with strict precedence and conflict reporting across all active layers."""
    user_prefs = {} if ignore_user_prefs else load_preferences_file(user_prefs_path)
    project_prefs = {} if ignore_project_prefs else load_preferences_file(project_prefs_path)
    task_prefs = validate_preferences_dict(task_constraints or {})
    mandatory = validate_preferences_dict(mandatory_task_constraints or {})
    live_req = validate_preferences_dict(current_request or {})

    effective = dict(PUBLIC_DEFAULTS)
    sources = {k: "builtin_default" for k in PUBLIC_DEFAULTS}

    layers = [
        ("user_preferences", user_prefs),
        ("project_preferences", project_prefs),
        ("task_file", task_prefs),
        ("current_request", live_req),
    ]
    for layer_name, layer_values in layers:
        for k, v in layer_values.items():
            effective[k] = v
            sources[k] = layer_name

    # Report conflicts from ANY non-excluded active layer against mandatory task constraints,
    # while keeping mandatory constraints intact in effective output.
    conflicts = []
    for k, required_val in mandatory.items():
        for layer_name, layer_values in layers:
            if k in layer_values and layer_values[k] != required_val:
                conflicts.append({
                    "key": k,
                    "source": layer_name,
                    "requested": layer_values[k],
                    "mandatory": required_val,
                    "action": "stop_and_escalate_to_authorizing_party",
                })
        effective[k] = required_val
        sources[k] = "mandatory_task_constraint"

    return {
        "status": "conflict" if conflicts else "ok",
        "conflicts": conflicts,
        "excluded": {
            "user_preferences": bool(ignore_user_prefs),
            "project_preferences": bool(ignore_project_prefs),
        },
        "effective": effective,
        "sources": sources,
    }


def _parse_kv(items):
    parsed = {}
    for raw in (items or []):
        if "=" not in raw:
            raise PreferenceError(f"Expected key=value, got '{raw}'.")
        key, val_str = raw.split("=", 1)
        try:
            val = json.loads(val_str)
        except json.JSONDecodeError:
            val = val_str
        parsed[key.strip()] = val
    return parsed


def build_parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    p_show = sub.add_parser("show", help="Resolve and show effective settings (read-only).")
    p_show.add_argument("--user-prefs")
    p_show.add_argument("--project-prefs")
    p_show.add_argument("--task-json", help="Optional JSON string or file path with task settings.")
    p_show.add_argument("--mandatory-json", help="Optional JSON string or file path with mandatory constraints.")
    p_show.add_argument("--request", action="append", help="Current request override as key=value.")
    p_show.add_argument("--ignore-user-prefs", action="store_true")
    p_show.add_argument("--ignore-project-prefs", action="store_true")
    p_show.add_argument("--json", action="store_true")

    p_save = sub.add_parser("save", help="Explicitly save preference keys to a user or project preferences.json file.")
    p_save.add_argument("--file", required=True, help="Target preferences.json path (outside the Skill install dir).")
    p_save.add_argument("--set", dest="set_items", action="append", help="key=value (JSON value or string).")
    p_save.add_argument("--unset", action="append", help="Key to remove from the preferences file.")
    p_save.add_argument("--reset", action="store_true", help="Clear all keys before applying --set.")
    p_save.add_argument("--json", action="store_true")
    return p


def _load_json_arg(raw):
    if not raw:
        return {}
    p = Path(raw)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(raw)


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "show":
            res = resolve_preferences(
                user_prefs_path=args.user_prefs,
                project_prefs_path=args.project_prefs,
                task_constraints=_load_json_arg(args.task_json),
                mandatory_task_constraints=_load_json_arg(args.mandatory_json),
                current_request=_parse_kv(args.request),
                ignore_user_prefs=args.ignore_user_prefs,
                ignore_project_prefs=args.ignore_project_prefs,
            )
            print(json.dumps(res, indent=2, ensure_ascii=False))
            return 1 if res["status"] == "conflict" else 0
        if args.cmd == "save":
            saved = save_preferences_file(
                args.file,
                updates=_parse_kv(args.set_items),
                unset=args.unset,
                reset_all=args.reset,
            )
            print(json.dumps(saved, indent=2, ensure_ascii=False))
            return 0
    except (PreferenceError, json.JSONDecodeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
