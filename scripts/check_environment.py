"""Read-only local environment inspection and versioned cache (Python 3.8+, stdlib only).

Separates device facts (environment.json) from device-bound host capability records (hosts/<host>.json).
Never installs software, launches external drawing/TeX apps, accesses the network,
writes into the read-only Skill installation directory, or stores credentials/tokens.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import sys
import tempfile

CHECK_SPEC_VERSION = 1
APP_DIR_NAME = "editable-scientific-diagrams"
SKILL_ROOT = Path(__file__).resolve().parent.parent.resolve()
SUPPORTED_HOSTS = ("codex", "antigravity")
VALID_STATUSES = ("verified", "detected", "available", "missing", "blocked", "unknown")
CHECKABLE_ITEMS = ("python", "pillow", "pymupdf", "drawio", "fonts", "xelatex", "dvisvgm")

CACHE_NOTICE = (
    "Cache records local inspection facts only and never replaces live pre-invocation "
    "verification of host permissions, tool interfaces, model requirements, or input/output paths."
)

SECRET_KEY_WORDS = (
    r"api[_-]?key|access[_-]?token|refresh[_-]?token|auth[_-]?token|id[_-]?token|"
    r"token|secret|password|passwd|pwd|credential|cookie|authorization|bearer|"
    r"private[_-]?key|access[_-]?key|session[_-]?id"
)

FORBIDDEN_SECRET_KEY_RE = re.compile(rf"({SECRET_KEY_WORDS})", re.IGNORECASE)

FORBIDDEN_SECRET_VALUE_PATTERNS = (
    # Matches bare, prefixed/suffixed, or quoted key/value assignments such as
    # api_key=X, OPENAI_API_KEY=X, GITHUB_TOKEN=Y, "api_key":"X", 'token': 'Y'
    re.compile(
        rf"""(?:["'`])?[A-Za-z0-9_.-]*(?:{SECRET_KEY_WORDS})[A-Za-z0-9_.-]*(?:["'`])?\s*[:=]\s*(?:["'`])?\S+""",
        re.IGNORECASE,
    ),
    re.compile(r"\b(?:Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{6,}", re.IGNORECASE),
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{10,}|AIza[A-Za-z0-9_-]{10,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"https?://[^/\s:@]+:[^/\s@]+@"),
)

HOST_CAPABILITY_KEYS = (
    "image_viewer",
    "image_generation",
    "subagents",
    "outside_sandbox_export",
    "web_access",
)

MAX_SUMMARY_LEN = 200
_LAST_SAVED_AT = ""


class EnvironmentError(ValueError):
    """Invalid argument, schema violation, or forbidden secret input."""


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso_timestamp(value):
    if not isinstance(value, str) or not value.strip():
        return None
    s = value.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None


def _iso_to_micros(value):
    dt = _parse_iso_timestamp(value)
    return int(round(dt.timestamp() * 1_000_000)) if dt is not None else 0


def utc_now_precise(min_after=None):
    """Return a strictly monotonic UTC timestamp string with microsecond precision.

    Honors simulated utc_now() clocks when monkeypatched away from wall clock,
    and guarantees strict monotonicity over min_after (and same-clock-domain calls).
    """
    global _LAST_SAVED_AT
    wall_us = int(round(datetime.now(timezone.utc).timestamp() * 1_000_000))
    sim_us = _iso_to_micros(utc_now())
    if sim_us and abs(sim_us - wall_us) > 2_000_000:
        now_us = sim_us
    else:
        now_us = max(wall_us, sim_us)

    last_us = _iso_to_micros(_LAST_SAVED_AT)
    floor_us = last_us if (last_us and abs(now_us - last_us) <= 2_000_000) else 0
    if min_after:
        for item in (min_after if isinstance(min_after, (list, tuple)) else [min_after]):
            floor_us = max(floor_us, _iso_to_micros(item))
    if now_us <= floor_us:
        now_us = floor_us + 1
    dt = datetime.fromtimestamp(now_us / 1_000_000, tz=timezone.utc)
    stamp = dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    _LAST_SAVED_AT = stamp
    return stamp


def _inside(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _is_inside_skill(path, skill_root=SKILL_ROOT):
    """Check whether a path (both resolved and parent-resolved) falls inside the read-only Skill dir."""
    skill_resolved = Path(skill_root).expanduser().resolve()
    raw = Path(path).expanduser()
    resolved = raw.resolve()
    if _inside(resolved, skill_resolved):
        return True
    # Check existing ancestor resolution as well in case leaf does not exist yet
    for parent in raw.parents:
        try:
            if parent.exists():
                if _inside(parent.resolve(), skill_resolved):
                    return True
                break
        except OSError:
            break
    return False


def _scan_embedded_json_secrets(text, path):
    """If free text contains embedded JSON objects/arrays, parse and inspect their keys too."""
    for idx, ch in enumerate(text):
        if ch in "{[":
            try:
                obj, _end = json.JSONDecoder().raw_decode(text[idx:])
            except json.JSONDecodeError:
                continue
            reject_secrets(obj, f"{path}<embedded-json>")


def reject_secrets(obj, path="root"):
    """Reject credential/token keys or secret-bearing string values before writing cache files."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if FORBIDDEN_SECRET_KEY_RE.search(str(k)):
                raise EnvironmentError(f"Refusing to store sensitive key '{k}' at {path}.")
            reject_secrets(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            reject_secrets(item, f"{path}[{i}]")
    elif isinstance(obj, str):
        for pat in FORBIDDEN_SECRET_VALUE_PATTERNS:
            if pat.search(obj):
                raise EnvironmentError(f"Refusing to store credential-like value at {path}.")
        if "{" in obj or "[" in obj:
            _scan_embedded_json_secrets(obj, path)


def sanitize_summary(text, field_name):
    """Validate free text contains no secrets and normalize to a short single-line summary."""
    if text is None:
        return ""
    s = " ".join(str(text).split())
    reject_secrets(s, field_name)
    if len(s) > MAX_SUMMARY_LEN:
        s = s[: MAX_SUMMARY_LEN - 3].rstrip() + "..."
    return s


def compute_device_id(override=None):
    """Return a non-sensitive device fingerprint based on OS, arch, and host identity."""
    if override:
        return str(override)
    raw = "|".join([
        platform.system(),
        platform.machine(),
        socket.gethostname(),
    ])
    return "dev-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def default_user_config_dir():
    """Return the conventional user-level config directory without creating it."""
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if base:
            return Path(base) / APP_DIR_NAME
        return Path.home() / "AppData" / "Local" / APP_DIR_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_DIR_NAME
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg) / APP_DIR_NAME
    return Path.home() / ".config" / APP_DIR_NAME


def _is_dir_writable(directory, skill_root=SKILL_ROOT):
    """Test whether a resolved directory (verified outside SKILL_ROOT) can be written."""
    try:
        target = Path(directory).expanduser().resolve()
        if _is_inside_skill(target, skill_root):
            return False, f"Refused to probe inside read-only Skill directory ({target})"
        existed = target.exists()
        target.mkdir(parents=True, exist_ok=True)
        # Re-check resolved path after creation in case of link/junction redirection
        target_after = target.resolve()
        if _is_inside_skill(target_after, skill_root):
            return False, f"Resolved target lies inside read-only Skill directory ({target_after})"
        fd, probe = tempfile.mkstemp(prefix=".esd-probe-", dir=str(target_after))
        os.close(fd)
        Path(probe).unlink()
        if not existed:
            try:
                target_after.rmdir()
            except OSError:
                pass
        return True, None
    except OSError as exc:
        return False, str(exc)


def _candidate_storage_dirs(user_config_dir=None, workspace=None, skill_root=SKILL_ROOT):
    """Return ordered resolved storage candidates and any pre-rejected reasons (never touching skill_root)."""
    candidates = []
    rejected = []

    primary_raw = Path(user_config_dir).expanduser() if user_config_dir else default_user_config_dir().expanduser()
    primary = primary_raw.resolve()
    if _is_inside_skill(primary_raw, skill_root) or _is_inside_skill(primary, skill_root):
        rejected.append(f"user_config refused inside read-only Skill directory ({primary})")
    else:
        candidates.append(("user_config", primary))

    if workspace:
        ws_raw = Path(workspace).expanduser()
        ws_resolved = ws_raw.resolve()
        fallback_raw = ws_resolved / ".scientific-figure"
        fallback_resolved = fallback_raw.resolve()
        if (
            _is_inside_skill(ws_raw, skill_root)
            or _is_inside_skill(ws_resolved, skill_root)
            or _is_inside_skill(fallback_raw, skill_root)
            or _is_inside_skill(fallback_resolved, skill_root)
        ):
            rejected.append(f"workspace_fallback refused inside read-only Skill directory ({fallback_resolved})")
        else:
            candidates.append(("workspace_fallback", fallback_resolved))

    return candidates, rejected


def _check_python():
    ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    ok = sys.version_info >= (3, 8)
    return {
        "status": "verified" if ok else "blocked",
        "version": ver,
        "executable": sys.executable,
        "basis": "Running Python interpreter verified >= 3.8" if ok else "Python < 3.8 is unsupported",
        "checked_at": utc_now(),
    }


def _check_package(import_name, dist_names, label):
    try:
        spec = importlib.util.find_spec(import_name)
    except (ImportError, ValueError, OSError) as exc:
        return {"status": "blocked", "basis": str(exc), "checked_at": utc_now()}
    if spec is None:
        return {"status": "missing", "basis": f"{label} not found in active Python environment", "checked_at": utc_now()}
    version = None
    for dist in dist_names:
        try:
            version = importlib.metadata.version(dist)
            break
        except importlib.metadata.PackageNotFoundError:
            continue
    return {
        "status": "available",
        "version": version or "unknown",
        "basis": f"importlib.util.find_spec('{import_name}') found package",
        "checked_at": utc_now(),
    }


def _check_executable(names, extra_candidates=None, label="tool"):
    candidates = list(extra_candidates or [])
    for n in names:
        found = shutil.which(n)
        if found:
            candidates.insert(0, found)
    blocked_err = None
    for cand in candidates:
        p = Path(cand).expanduser()
        try:
            if p.suffix.lower() == ".app" and p.is_dir():
                inner = p / "Contents" / "MacOS" / "draw.io"
                if inner.is_file():
                    return {
                        "status": "detected",
                        "path": str(inner.resolve()),
                        "basis": f"Detected {label} app bundle on disk (not launched)",
                        "checked_at": utc_now(),
                    }
            elif p.is_file():
                return {
                    "status": "detected",
                    "path": str(p.resolve()),
                    "basis": f"Detected {label} executable on disk (not launched)",
                    "checked_at": utc_now(),
                }
        except PermissionError as exc:
            blocked_err = str(exc)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 5 or getattr(exc, "errno", None) == 13:
                blocked_err = str(exc)
    if blocked_err:
        return {
            "status": "blocked",
            "basis": f"Access denied while probing {label}: {blocked_err}",
            "checked_at": utc_now(),
        }
    return {
        "status": "missing",
        "basis": f"{label} not found in PATH or standard installation paths (not launched)",
        "checked_at": utc_now(),
    }


def _check_drawio(hint=None):
    extras = []
    if hint:
        extras.append(hint)
    env_bin = os.environ.get("DRAWIO_EXECUTABLE")
    if env_bin:
        extras.append(env_bin)
    if sys.platform == "darwin":
        extras += ["/Applications/draw.io.app", str(Path.home() / "Applications" / "draw.io.app")]
    elif os.name == "nt":
        for key in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(key)
            if base:
                extras += [
                    str(Path(base) / "draw.io" / "draw.io.exe"),
                    str(Path(base) / "Programs" / "draw.io" / "draw.io.exe"),
                ]
    return _check_executable(["drawio", "draw.io"], extras, label="draw.io Desktop")


def _check_fonts(font_dir=None):
    dirs = []
    if font_dir:
        dirs.append(Path(font_dir))
    elif os.name == "nt":
        windir = os.environ.get("WINDIR", r"C:\Windows")
        dirs.append(Path(windir) / "Fonts")
    elif sys.platform == "darwin":
        dirs += [Path("/System/Library/Fonts"), Path("/Library/Fonts"), Path.home() / "Library" / "Fonts"]
    else:
        dirs += [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".local" / "share" / "fonts"]

    arial_found = False
    tnr_files = {"times.ttf": False, "timesi.ttf": False, "timesbd.ttf": False, "timesbi.ttf": False}
    blocked_err = None
    checked_dirs = []
    for d in dirs:
        try:
            if not d.is_dir():
                continue
            checked_dirs.append(str(d))
            for entry in d.iterdir():
                low = entry.name.lower()
                if low in ("arial.ttf", "arialbd.ttf", "liberation-sans-regular.ttf", "dejavusans.ttf"):
                    arial_found = True
                if low in tnr_files:
                    tnr_files[low] = True
        except PermissionError as exc:
            blocked_err = str(exc)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 5 or getattr(exc, "errno", None) == 13:
                blocked_err = str(exc)

    tnr_complete = all(tnr_files.values())
    if arial_found or tnr_complete:
        return {
            "status": "detected",
            "sans_serif_detected": arial_found,
            "times_new_roman_complete": tnr_complete,
            "checked_dirs": checked_dirs,
            "basis": "Detected font files by read-only directory inspection",
            "checked_at": utc_now(),
        }
    if blocked_err:
        return {
            "status": "blocked",
            "sans_serif_detected": False,
            "times_new_roman_complete": False,
            "basis": f"Access denied reading font directory: {blocked_err}",
            "checked_at": utc_now(),
        }
    return {
        "status": "missing",
        "sans_serif_detected": False,
        "times_new_roman_complete": False,
        "checked_dirs": checked_dirs,
        "basis": "Standard Arial/sans-serif or Times New Roman font files not detected in checked directories",
        "checked_at": utc_now(),
    }


def default_probes(drawio_hint=None, font_dir=None, xelatex_hint=None, dvisvgm_hint=None):
    return {
        "python": _check_python,
        "pillow": lambda: _check_package("PIL", ["Pillow", "pillow"], "Pillow"),
        "pymupdf": lambda: _check_package("pymupdf", ["PyMuPDF", "pymupdf"], "PyMuPDF"),
        "drawio": lambda: _check_drawio(drawio_hint),
        "fonts": lambda: _check_fonts(font_dir),
        "xelatex": lambda: _check_executable(["xelatex"], [xelatex_hint] if xelatex_hint else None, "XeLaTeX"),
        "dvisvgm": lambda: _check_executable(["dvisvgm"], [dvisvgm_hint] if dvisvgm_hint else None, "dvisvgm"),
    }


def _check_workspace_access(workspace, skill_root=SKILL_ROOT, probe_writable=_is_dir_writable):
    if not workspace:
        return {"status": "unknown", "path": None, "basis": "No workspace path provided"}
    p = Path(workspace).expanduser()
    try:
        resolved = p.resolve()
        if _is_inside_skill(p, skill_root) or _is_inside_skill(resolved, skill_root):
            return {
                "status": "blocked",
                "path": str(resolved),
                "writable": False,
                "basis": "Workspace lies inside read-only Skill installation directory (not probed)",
            }
        if not resolved.exists():
            return {"status": "missing", "path": str(resolved), "basis": "Workspace directory does not exist"}
        if not resolved.is_dir():
            return {"status": "blocked", "path": str(resolved), "basis": "Workspace path is not a directory"}
        ok, err = probe_writable(resolved)
        if ok:
            return {"status": "verified", "path": str(resolved), "writable": True, "basis": "Read/write verified on workspace"}
        return {"status": "blocked", "path": str(resolved), "writable": False, "basis": f"Workspace not writable: {err}"}
    except OSError as exc:
        return {"status": "blocked", "path": str(p), "writable": False, "basis": str(exc)}


def _is_nonempty_str(value):
    return isinstance(value, str) and bool(value.strip())


def _validate_env_schema(data):
    if not isinstance(data, dict):
        return False
    sv = data.get("check_spec_version")
    if isinstance(sv, bool) or not isinstance(sv, int):
        return False
    if not _is_nonempty_str(data.get("device_id")) or not _is_nonempty_str(data.get("checked_at")):
        return False
    if "saved_at" in data and not _is_nonempty_str(data["saved_at"]):
        return False
    plat = data.get("platform")
    if not isinstance(plat, dict) or not all(isinstance(plat.get(k), str) for k in ("system", "release", "machine")):
        return False
    if "last_seen_skill_version" in data and not isinstance(data["last_seen_skill_version"], str):
        return False
    checks = data.get("checks")
    if not isinstance(checks, dict):
        return False
    for item in CHECKABLE_ITEMS:
        entry = checks.get(item)
        if not isinstance(entry, dict):
            return False
        if entry.get("status") not in VALID_STATUSES:
            return False
        if not isinstance(entry.get("basis"), str):
            return False
        if "stale" in entry and not isinstance(entry["stale"], bool):
            return False
        if "checked_at" in entry and not _is_nonempty_str(entry["checked_at"]):
            return False
        if "invalidated_at" in entry and not _is_nonempty_str(entry["invalidated_at"]):
            return False
    return True


def _validate_host_schema(data, host):
    if not isinstance(data, dict):
        return False
    sv = data.get("check_spec_version")
    if isinstance(sv, bool) or not isinstance(sv, int):
        return False
    if data.get("host") != host:
        return False
    if not _is_nonempty_str(data.get("device_id")) or not _is_nonempty_str(data.get("updated_at")):
        return False
    if "saved_at" in data and not _is_nonempty_str(data["saved_at"]):
        return False
    if "initialized_at" in data and not _is_nonempty_str(data["initialized_at"]):
        return False
    caps = data.get("capabilities")
    if not isinstance(caps, dict):
        return False
    for key in HOST_CAPABILITY_KEYS:
        entry = caps.get(key)
        if not isinstance(entry, dict):
            return False
        if entry.get("status") not in VALID_STATUSES:
            return False
        if not isinstance(entry.get("basis"), str):
            return False
        if not isinstance(entry.get("requires_live_verification"), bool):
            return False
        if "recorded_at" in entry and not _is_nonempty_str(entry["recorded_at"]):
            return False
    return True


def _new_host_record(host, spec_version, device_id, stamp=None):
    init_ts = stamp or utc_now_precise()
    return {
        "check_spec_version": spec_version,
        "device_id": device_id,
        "host": host,
        "initialized_at": init_ts,
        "updated_at": init_ts,
        "saved_at": init_ts,
        "capabilities": {
            key: {
                "status": "unknown",
                "basis": "Must be verified by the live host agent; script cannot inspect host runtime.",
                "requires_live_verification": True,
                "recorded_at": init_ts,
            }
            for key in HOST_CAPABILITY_KEYS
        },
        "cache_notice": CACHE_NOTICE,
    }


def _summarize_tiers(checks):
    ok_states = {"verified", "detected", "available"}
    py_ok = checks["python"]["status"] in ok_states
    pillow_ok = checks["pillow"]["status"] in ok_states
    drawio_ok = checks["drawio"]["status"] in ok_states
    fonts_ok = checks["fonts"]["status"] in ok_states
    tnr_ok = bool(checks["fonts"].get("times_new_roman_complete"))
    tex_ok = checks["xelatex"]["status"] in ok_states and checks["dvisvgm"]["status"] in ok_states and tnr_ok

    missing = [k for k in CHECKABLE_ITEMS if checks[k]["status"] == "missing"]
    blocked = [k for k in CHECKABLE_ITEMS if checks[k]["status"] == "blocked"]

    can_continue = ["review_only", "content_planning"]
    if py_ok:
        can_continue += ["xml_structure_check", "optional_contract_audit"]
    if py_ok and pillow_ok:
        can_continue += ["blank_layout_reference"]
    if py_ok and pillow_ok and drawio_ok:
        can_continue += ["drawio_export_after_host_route_verification"]
    if py_ok and tex_ok:
        can_continue += ["strict_tnr_latex_math"]

    install_hints = {}
    if not py_ok:
        install_hints["python"] = "Install Python 3.8+ (standard library required for scripts)."
    if not pillow_ok:
        install_hints["pillow"] = "Install Pillow (e.g., pip install Pillow) for layout-reference PNGs and previews."
    if not drawio_ok:
        install_hints["drawio"] = "Install draw.io Desktop or supply --executable / DRAWIO_EXECUTABLE for SVG/PNG export."
    if checks["pymupdf"]["status"] == "missing":
        install_hints["pymupdf"] = "Optional: install PyMuPDF only if needed for local SVG rasterization helpers."
    if not tex_ok:
        install_hints["strict_tnr_math"] = "Conditional: existing MiKTeX XeLaTeX, dvisvgm, and Times New Roman TTF files are needed only for strict TNR LaTeX formulas."

    return {
        "basic": "ready" if py_ok else "host_only",
        "full_drawing": "local_prereqs_present" if (py_ok and pillow_ok and drawio_ok and fonts_ok) else "incomplete",
        "conditional_tnr_math": "local_prereqs_present" if (py_ok and tex_ok) else "incomplete",
        "missing_items": missing,
        "blocked_items": blocked,
        "can_continue_with": can_continue,
        "install_hints": install_hints,
    }


def _atomic_write_json(path, payload, skill_root=SKILL_ROOT):
    reject_secrets(payload)
    target = Path(path).expanduser()
    resolved_target = target.resolve()
    resolved_parent = target.parent.resolve()
    if (
        target.is_symlink()
        or _is_inside_skill(target, skill_root)
        or _is_inside_skill(resolved_target, skill_root)
        or _is_inside_skill(resolved_parent, skill_root)
    ):
        raise PermissionError(f"Refusing to write inside read-only Skill directory or symlink: {resolved_target}")
    resolved_parent.mkdir(parents=True, exist_ok=True)
    tmp = resolved_target.with_suffix(resolved_target.suffix + ".tmp")
    if _is_inside_skill(tmp, skill_root):
        raise PermissionError(f"Refusing to stage temp file inside read-only Skill directory: {tmp}")
    try:
        tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(resolved_target)
    except OSError:
        try:
            if tmp.exists():
                tmp.unlink()
        except OSError:
            pass
        raise


def _recency_key(record, path, fallback_field):
    ts = _iso_to_micros(record.get("saved_at")) or _iso_to_micros(record.get(fallback_field))
    try:
        mtime = path.stat().st_mtime_ns
    except OSError:
        mtime = 0
    return (ts, mtime)


def _check_entry_recency(entry, record, path):
    item_ts = max(
        _iso_to_micros(entry.get("invalidated_at")),
        _iso_to_micros(entry.get("checked_at")),
    )
    if item_ts == 0:
        item_ts = _iso_to_micros(record.get("saved_at")) or _iso_to_micros(record.get("checked_at"))
    rec_ts = _iso_to_micros(record.get("saved_at")) or _iso_to_micros(record.get("checked_at"))
    try:
        mtime = path.stat().st_mtime_ns
    except OSError:
        mtime = 0
    return (item_ts, rec_ts, mtime)


def _host_cap_recency(entry, record, path):
    cap_ts = _iso_to_micros(entry.get("recorded_at"))
    if cap_ts == 0:
        cap_ts = (
            _iso_to_micros(record.get("initialized_at"))
            or _iso_to_micros(record.get("updated_at"))
            or _iso_to_micros(record.get("saved_at"))
        )
    rec_ts = _iso_to_micros(record.get("saved_at")) or _iso_to_micros(record.get("updated_at"))
    try:
        mtime = path.stat().st_mtime_ns
    except OSError:
        mtime = 0
    return (cap_ts, rec_ts, mtime)


def _merge_compatible_envs(records_with_paths):
    """Merge compatible environment records (same device_id & spec_version) per tool by each tool's timestamp."""
    ordered = sorted(records_with_paths, key=lambda rp: _recency_key(rp[0], rp[1], "checked_at"))
    newest_rec, _newest_path = ordered[-1]
    merged = dict(newest_rec)
    merged_checks = {}
    for item in CHECKABLE_ITEMS:
        best_entry = None
        best_key = None
        for rec, path in records_with_paths:
            entry = rec["checks"][item]
            key = _check_entry_recency(entry, rec, path)
            if best_key is None or key > best_key:
                best_entry = dict(entry)
                best_key = key
        merged_checks[item] = best_entry
    merged["checks"] = merged_checks
    return merged


def _merge_compatible_hosts(records_with_paths):
    """Merge compatible host records (same device_id, spec_version & host) per capability by recorded_at."""
    ordered = sorted(records_with_paths, key=lambda rp: _recency_key(rp[0], rp[1], "updated_at"))
    newest_rec, _newest_path = ordered[-1]
    merged = dict(newest_rec)
    merged_caps = {}
    for key_name in HOST_CAPABILITY_KEYS:
        best_entry = None
        best_key = None
        for rec, path in records_with_paths:
            entry = rec["capabilities"][key_name]
            key = _host_cap_recency(entry, rec, path)
            if best_key is None or key > best_key:
                best_entry = dict(entry)
                best_key = key
        merged_caps[key_name] = best_entry
    merged["capabilities"] = merged_caps
    return merged


def _read_existing_records(candidates, host, device_id=None, spec_version=CHECK_SPEC_VERSION, skill_root=SKILL_ROOT):
    """Read and merge compatible environment.json and hosts/<host>.json across candidates by per-item recency."""
    compat_envs = []
    incompat_envs = []
    saw_corrupt_env = False

    compat_hosts = []
    incompat_hosts = []
    saw_corrupt_host = False

    for _label, directory in candidates:
        env_path = directory / "environment.json"
        if not _is_inside_skill(env_path, skill_root) and env_path.is_file():
            try:
                loaded = json.loads(env_path.read_text(encoding="utf-8"))
                if _validate_env_schema(loaded):
                    if (
                        (device_id is None or loaded["device_id"] == device_id)
                        and loaded["check_spec_version"] == spec_version
                    ):
                        compat_envs.append((loaded, env_path))
                    else:
                        incompat_envs.append((loaded, env_path))
                else:
                    saw_corrupt_env = True
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
                saw_corrupt_env = True

        if host:
            hosts_dir = directory / "hosts"
            host_path = hosts_dir / f"{host}.json"
            if (
                not _is_inside_skill(hosts_dir, skill_root)
                and not _is_inside_skill(host_path, skill_root)
                and host_path.is_file()
            ):
                try:
                    loaded_h = json.loads(host_path.read_text(encoding="utf-8"))
                    if _validate_host_schema(loaded_h, host):
                        if (
                            (device_id is None or loaded_h["device_id"] == device_id)
                            and loaded_h["check_spec_version"] == spec_version
                            and loaded_h["host"] == host
                        ):
                            compat_hosts.append((loaded_h, host_path))
                        else:
                            incompat_hosts.append((loaded_h, host_path))
                    else:
                        saw_corrupt_host = True
                except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
                    saw_corrupt_host = True

    if compat_envs:
        best_env = _merge_compatible_envs(compat_envs)
    elif incompat_envs:
        best_env = max(incompat_envs, key=lambda rp: _recency_key(rp[0], rp[1], "checked_at"))[0]
    else:
        best_env = None

    if compat_hosts:
        best_host = _merge_compatible_hosts(compat_hosts)
    elif incompat_hosts:
        best_host = max(incompat_hosts, key=lambda rp: _recency_key(rp[0], rp[1], "updated_at"))[0]
    else:
        best_host = None

    env_corrupt = (best_env is None) and saw_corrupt_env
    host_corrupt = (best_host is None) and saw_corrupt_host
    return best_env, env_corrupt, best_host, host_corrupt


def _validate_candidate_targets(directory, host, skill_root=SKILL_ROOT):
    """Resolve candidate dir, hosts/ subdir, and target files BEFORE probing or writing."""
    dir_resolved = Path(directory).expanduser().resolve()
    if _is_inside_skill(dir_resolved, skill_root):
        return False, f"directory resolves inside read-only Skill directory ({dir_resolved})", None, None
    env_path = dir_resolved / "environment.json"
    if _is_inside_skill(env_path, skill_root):
        return False, f"environment.json resolves inside read-only Skill directory ({env_path.resolve()})", None, None
    if env_path.is_symlink():
        return False, f"environment.json is a symlink ({env_path})", None, None

    host_path = None
    if host:
        hosts_dir = dir_resolved / "hosts"
        hosts_resolved = hosts_dir.resolve()
        if _is_inside_skill(hosts_dir, skill_root) or _is_inside_skill(hosts_resolved, skill_root):
            return False, f"hosts directory resolves inside read-only Skill directory ({hosts_resolved})", None, None
        if hosts_dir.is_symlink():
            return False, f"hosts directory is a symlink ({hosts_dir})", None, None
        host_path = hosts_resolved / f"{host}.json"
        if _is_inside_skill(host_path, skill_root):
            return False, f"host cache resolves inside read-only Skill directory ({host_path.resolve()})", None, None
        if host_path.is_symlink():
            return False, f"host cache is a symlink ({host_path})", None, None

    return True, None, env_path.resolve(), (host_path.resolve() if host_path else None)


def _persist_records(
    candidates,
    rejected_reasons,
    env_record,
    host,
    host_record,
    probe_writable=_is_dir_writable,
    skill_root=SKILL_ROOT,
):
    """Verify resolved target locations before probing, then actually write with write-failure fallback.

    Preserves each record's own fact-update saved_at timestamp (never bumping recency on pure reuse).
    """
    errors = list(rejected_reasons)
    for label, directory in candidates:
        safe, safe_err, env_path, host_path = _validate_candidate_targets(directory, host, skill_root=skill_root)
        if not safe:
            errors.append(f"{label} refused: {safe_err}")
            continue
        ok, err = probe_writable(directory)
        if not ok:
            errors.append(f"{label} unavailable: {err}")
            continue

        try:
            # Re-verify resolved targets right before each write (guards against pre-existing subdir links)
            if host_path is not None:
                hosts_parent = host_path.parent
                hosts_parent.mkdir(parents=True, exist_ok=True)
                if _is_inside_skill(hosts_parent.resolve(), skill_root) or _is_inside_skill(host_path.resolve(), skill_root):
                    raise PermissionError(f"Refusing to write host record inside read-only Skill directory ({host_path.resolve()})")
                # Write host record first when requested so a host write failure never leaves a newer env file behind
                _atomic_write_json(host_path, host_record, skill_root=skill_root)
            _atomic_write_json(env_path, env_record, skill_root=skill_root)

            persistence = {
                "status": "persisted",
                "location": label,
                "directory": str(Path(directory).resolve()),
            }
            if errors:
                persistence["fallback_reason"] = "; ".join(errors)
            return persistence, str(env_path), (str(host_path) if host_path else None)
        except OSError as exc:
            errors.append(f"{label} write failed: {exc}")
            continue

    return (
        {
            "status": "unpersisted",
            "location": "none",
            "reason": "; ".join(errors) if errors else "No writable cache directory available.",
        },
        None,
        None,
    )


def run_check(
    host=None,
    workspace=None,
    user_config_dir=None,
    refresh=False,
    check_items=None,
    invalidate_items=None,
    invalidate_reason=None,
    record_host_caps=None,
    skill_version=None,
    spec_version=CHECK_SPEC_VERSION,
    device_id_override=None,
    probes=None,
    probe_writable=_is_dir_writable,
    skill_root=SKILL_ROOT,
):
    if host is not None and host not in SUPPORTED_HOSTS:
        raise EnvironmentError(f"Unsupported host '{host}'. Choose from {SUPPORTED_HOSTS}.")
    check_items = list(check_items or [])
    invalidate_items = list(invalidate_items or [])
    for item in check_items + invalidate_items:
        if item not in CHECKABLE_ITEMS:
            raise EnvironmentError(f"Unknown check item '{item}'. Choose from {CHECKABLE_ITEMS}.")

    clean_invalidate_reason = sanitize_summary(invalidate_reason, "invalidate.reason") if invalidate_reason else None

    parsed_host_caps = []
    for raw in (record_host_caps or []):
        if "=" not in raw:
            raise EnvironmentError(f"Invalid --record-host-cap '{raw}'; expected key=status[:basis].")
        key, rest = raw.split("=", 1)
        if key not in HOST_CAPABILITY_KEYS:
            raise EnvironmentError(f"Unknown host capability '{key}'. Choose from {HOST_CAPABILITY_KEYS}.")
        status, _, basis = rest.partition(":")
        if status not in VALID_STATUSES:
            raise EnvironmentError(f"Invalid status '{status}'. Choose from {VALID_STATUSES}.")
        clean_basis = sanitize_summary(basis, f"host.{key}.basis") if basis else "Recorded from live host check"
        parsed_host_caps.append((key, status, clean_basis))

    probes = probes or default_probes()
    device_id = compute_device_id(device_id_override)
    candidates, rejected_reasons = _candidate_storage_dirs(user_config_dir, workspace, skill_root=skill_root)
    existing, corrupt_detected, existing_host, host_corrupt = _read_existing_records(
        candidates, host, device_id=device_id, spec_version=spec_version, skill_root=skill_root,
    )

    def _run_stamped_probe(item, prev_entry=None, batch_stamp=None):
        entry = dict(probes[item]())
        entry.pop("stale", None)
        entry.pop("invalidated_at", None)
        entry.pop("invalidation_reason", None)
        min_after = []
        if prev_entry:
            min_after.extend([prev_entry.get("checked_at"), prev_entry.get("invalidated_at")])
        floor_us = max((_iso_to_micros(x) for x in min_after), default=0)
        if batch_stamp and _iso_to_micros(batch_stamp) > floor_us:
            entry["checked_at"] = batch_stamp
        else:
            entry["checked_at"] = utc_now_precise(min_after=min_after)
        return entry

    def _all_env_stamps(rec):
        if not rec:
            return []
        stamps = [rec.get("saved_at"), rec.get("checked_at")]
        for v in rec.get("checks", {}).values():
            stamps.extend([v.get("checked_at"), v.get("invalidated_at")])
        return stamps

    rechecked = []
    env_update_stamp = None
    if invalidate_items:
        if existing is None or existing["check_spec_version"] != spec_version or existing["device_id"] != device_id:
            init_stamp = utc_now_precise(min_after=_all_env_stamps(existing))
            checks = {item: _run_stamped_probe(item, batch_stamp=init_stamp) for item in CHECKABLE_ITEMS}
            rechecked = list(CHECKABLE_ITEMS)
            env_action = "initialized_then_invalidated"
            env_reason = "No valid prior cache; initialized then marked invalidated items."
        else:
            checks = {k: dict(v) for k, v in existing["checks"].items()}
            env_action = "invalidated"
            env_reason = clean_invalidate_reason or "Marked stale after runtime failure."
        inv_min = []
        for item in invalidate_items:
            inv_min.extend([checks[item].get("checked_at"), checks[item].get("invalidated_at")])
        inv_stamp = utc_now_precise(min_after=inv_min)
        for item in invalidate_items:
            entry = dict(checks[item])
            entry["stale"] = True
            entry["status"] = "blocked" if entry["status"] in ("verified", "detected", "available") else entry["status"]
            entry["invalidated_at"] = inv_stamp
            entry["invalidation_reason"] = clean_invalidate_reason or "Runtime invocation failed"
            checks[item] = entry
        env_update_stamp = inv_stamp
    elif existing is None:
        env_update_stamp = utc_now_precise()
        checks = {item: _run_stamped_probe(item, batch_stamp=env_update_stamp) for item in CHECKABLE_ITEMS}
        rechecked = list(CHECKABLE_ITEMS)
        env_action = "rebuilt" if corrupt_detected else "initialized"
        env_reason = "corrupt_cache" if corrupt_detected else "first_run"
    elif existing["check_spec_version"] != spec_version:
        env_update_stamp = utc_now_precise(min_after=_all_env_stamps(existing))
        checks = {item: _run_stamped_probe(item, batch_stamp=env_update_stamp) for item in CHECKABLE_ITEMS}
        rechecked = list(CHECKABLE_ITEMS)
        env_action = "rebuilt"
        env_reason = f"spec_version_changed ({existing['check_spec_version']} -> {spec_version})"
    elif existing["device_id"] != device_id:
        env_update_stamp = utc_now_precise(min_after=_all_env_stamps(existing))
        checks = {item: _run_stamped_probe(item, batch_stamp=env_update_stamp) for item in CHECKABLE_ITEMS}
        rechecked = list(CHECKABLE_ITEMS)
        env_action = "reinitialized"
        env_reason = "device_changed"
    elif refresh:
        env_update_stamp = utc_now_precise(min_after=_all_env_stamps(existing))
        checks = {item: _run_stamped_probe(item, prev_entry=existing["checks"].get(item), batch_stamp=env_update_stamp) for item in CHECKABLE_ITEMS}
        rechecked = list(CHECKABLE_ITEMS)
        env_action = "refreshed"
        env_reason = "manual_refresh"
    else:
        checks = {k: dict(v) for k, v in existing["checks"].items()}
        legacy_env_ts = existing.get("checked_at") or existing.get("saved_at")
        if legacy_env_ts:
            for item in CHECKABLE_ITEMS:
                if "checked_at" not in checks[item] and "invalidated_at" not in checks[item]:
                    checks[item]["checked_at"] = legacy_env_ts
        stale_items = [k for k in CHECKABLE_ITEMS if checks[k].get("stale")]
        targets = []
        for k in check_items + stale_items:
            if k not in targets:
                targets.append(k)
        if targets:
            target_min = []
            for item in targets:
                target_min.extend([checks[item].get("checked_at"), checks[item].get("invalidated_at")])
            env_update_stamp = utc_now_precise(min_after=target_min)
            for item in targets:
                checks[item] = _run_stamped_probe(item, prev_entry=checks[item], batch_stamp=env_update_stamp)
                rechecked.append(item)
            env_action = "incremental_recheck"
            env_reason = "targeted_or_stale_items"
        else:
            env_action = "reused"
            env_reason = "valid_cache"

    if env_action == "reused" and existing:
        env_saved_at = existing.get("saved_at") or existing.get("checked_at")
    else:
        env_min_after = [existing.get("saved_at"), existing.get("checked_at")] if existing else []
        if env_update_stamp:
            env_min_after.append(env_update_stamp)
        env_saved_at = env_update_stamp if (env_update_stamp and _iso_to_micros(env_update_stamp) >= max((_iso_to_micros(x) for x in env_min_after), default=0)) else utc_now_precise(min_after=env_min_after)

    env_record = {
        "check_spec_version": spec_version,
        "device_id": device_id,
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "checked_at": existing["checked_at"] if env_action == "reused" and existing else (env_update_stamp or utc_now_precise()),
        "saved_at": env_saved_at,
        "last_seen_skill_version": skill_version or (existing.get("last_seen_skill_version") if existing else "unassigned"),
        "checks": checks,
        "summary": _summarize_tiers(checks),
        "cache_notice": CACHE_NOTICE,
    }

    def _all_host_stamps(rec):
        if not rec:
            return []
        stamps = [rec.get("saved_at"), rec.get("updated_at"), rec.get("initialized_at")]
        for v in rec.get("capabilities", {}).values():
            stamps.append(v.get("recorded_at"))
        return stamps

    host_record = None
    host_action = "skipped"
    if host:
        if existing_host is None:
            host_stamp = utc_now_precise()
            host_record = _new_host_record(host, spec_version, device_id, stamp=host_stamp)
            host_action = "rebuilt" if host_corrupt else "initialized"
        elif existing_host["check_spec_version"] != spec_version:
            host_stamp = utc_now_precise(min_after=_all_host_stamps(existing_host))
            host_record = _new_host_record(host, spec_version, device_id, stamp=host_stamp)
            host_action = "rebuilt"
        elif existing_host["device_id"] != device_id:
            host_stamp = utc_now_precise(min_after=_all_host_stamps(existing_host))
            host_record = _new_host_record(host, spec_version, device_id, stamp=host_stamp)
            host_action = "reinitialized"
        elif refresh:
            host_stamp = utc_now_precise(min_after=_all_host_stamps(existing_host))
            host_record = _new_host_record(host, spec_version, device_id, stamp=host_stamp)
            host_action = "refreshed"
        else:
            host_record = dict(existing_host)
            host_record["capabilities"] = {k: dict(v) for k, v in existing_host["capabilities"].items()}
            host_action = "reused"

        if parsed_host_caps:
            legacy_host_ts = (
                host_record.get("initialized_at")
                or host_record.get("updated_at")
                or host_record.get("saved_at")
            )
            if legacy_host_ts:
                host_record.setdefault("initialized_at", legacy_host_ts)
                for cap_entry in host_record["capabilities"].values():
                    cap_entry.setdefault("recorded_at", legacy_host_ts)
            cap_min = [
                host_record["capabilities"][key].get("recorded_at")
                for key, _status, _basis in parsed_host_caps
            ]
            cap_min.extend([host_record.get("initialized_at"), host_record.get("updated_at")])
            cap_stamp = utc_now_precise(min_after=cap_min)
            for key, status, clean_basis in parsed_host_caps:
                entry = {
                    "status": status,
                    "basis": clean_basis,
                    "requires_live_verification": True,
                    "recorded_at": cap_stamp,
                }
                reject_secrets(entry, f"host.{key}")
                host_record["capabilities"][key] = entry
            host_record["updated_at"] = cap_stamp
            host_record["saved_at"] = cap_stamp
            host_action = "updated"
        elif host_action == "reused" and existing_host:
            host_record["saved_at"] = existing_host.get("saved_at") or existing_host.get("updated_at")

    persistence, env_file, host_file = _persist_records(
        candidates, rejected_reasons, env_record, host, host_record,
        probe_writable=probe_writable, skill_root=skill_root,
    )
    workspace_status = _check_workspace_access(workspace, skill_root=skill_root, probe_writable=probe_writable)

    return {
        "check_spec_version": spec_version,
        "persistence": persistence,
        "environment_action": env_action,
        "environment_reason": env_reason,
        "rechecked_items": rechecked,
        "environment_file": env_file,
        "environment": env_record,
        "host_action": host_action,
        "host_file": host_file,
        "host": host_record,
        "workspace": workspace_status,
        "cache_notice": CACHE_NOTICE,
    }


def build_parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--host", choices=SUPPORTED_HOSTS, help="Active host name (codex or antigravity).")
    p.add_argument("--workspace", help="Authorized workspace directory for fallback cache and permission checks.")
    p.add_argument("--config-dir", help="Explicit user-level local configuration directory (overrides OS default).")
    p.add_argument("--refresh", action="store_true", help="Force a full recheck of local device dependencies.")
    p.add_argument("--check", dest="check_items", action="append", choices=CHECKABLE_ITEMS,
                   help="Incrementally recheck only the specified dependency item(s).")
    p.add_argument("--invalidate", dest="invalidate_items", action="append", choices=CHECKABLE_ITEMS,
                   help="Mark specified item(s) stale after a runtime invocation failure.")
    p.add_argument("--reason", help="Short non-sensitive diagnostic summary recorded when invalidating cached item(s).")
    p.add_argument("--record-host-cap", dest="record_host_caps", action="append",
                   help="Record an Agent-verified host capability as key=status[:non-sensitive-summary].")
    p.add_argument("--drawio-hint", help="Optional explicit draw.io executable path to check (read-only).")
    p.add_argument("--font-dir", help="Optional font directory to inspect (read-only).")
    p.add_argument("--xelatex-hint", help="Optional XeLaTeX path hint (read-only).")
    p.add_argument("--dvisvgm-hint", help="Optional dvisvgm path hint (read-only).")
    p.add_argument("--skill-version", help="Optional Skill version metadata (does not trigger full recheck).")
    p.add_argument("--spec-version", type=int, default=CHECK_SPEC_VERSION, help="Check specification version.")
    p.add_argument("--json", action="store_true", help="Emit JSON output.")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        probes = default_probes(args.drawio_hint, args.font_dir, args.xelatex_hint, args.dvisvgm_hint)
        result = run_check(
            host=args.host,
            workspace=args.workspace,
            user_config_dir=args.config_dir,
            refresh=args.refresh,
            check_items=args.check_items,
            invalidate_items=args.invalidate_items,
            invalidate_reason=args.reason,
            record_host_caps=args.record_host_caps,
            skill_version=args.skill_version,
            spec_version=args.spec_version,
            probes=probes,
        )
    except EnvironmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        summary = result["environment"]["summary"]
        print(f"Environment action: {result['environment_action']} ({result['environment_reason']})")
        print(f"Persistence: {result['persistence']['status']} ({result['persistence']['location']})")
        if result["host"]:
            print(f"Host ({result['host']['host']}): {result['host_action']}")
        print(f"Tiers: basic={summary['basic']}, full_drawing={summary['full_drawing']}, tnr_math={summary['conditional_tnr_math']}")
        if summary["missing_items"]:
            print("Missing: " + ", ".join(summary["missing_items"]))
        if summary["blocked_items"]:
            print("Blocked: " + ", ".join(summary["blocked_items"]))
        print("Notice: " + result["cache_notice"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
