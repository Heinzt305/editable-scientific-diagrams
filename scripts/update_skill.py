"""Check, install, update, or restore an explicitly selected Skill installation."""

import argparse
from contextlib import contextmanager
import hashlib
import io
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import stat
import sys
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4
import zipfile
import zlib


PRODUCT = "editable-scientific-diagrams"
PLATFORM = "windows"
MANIFEST = "release.json"
INSTALL_RECORD = "installed.json"
SCHEMA = 1
MAX_BYTES = 256 * 1024 * 1024
MAX_JSON = 1024 * 1024
MAX_FILES = 5000
REQUIRED = {
    "SKILL.md", "LICENSE", "NOTICE.md", "assets/examples/index.md", "assets/palettes.json",
    "scripts/update_skill.py", "scripts/resolve_gallery.py", "docs/install.md", "docs/upgrade.md",
    "workflows/create.md", "workflows/revise.md",
    "references/agent-runtime.md", "references/meaning-contract.md", "references/example-use.md",
    "references/layout-reference.md", "references/visual-draft.md", "references/drawio-construction.md",
    "references/drawio-execution.md", "references/native-polish.md", "references/quality-and-delivery.md",
    "references/configuration-and-preferences.md", "references/environment-and-workspace.md",
    "references/hosts/codex.md", "references/hosts/antigravity.md", "references/single-agent.md",
    "roles/visual.md", "roles/drawing.md", "roles/science.md",
    "templates/meaning.md", "templates/semantic-plan.md", "templates/role-task.md", "templates/role-entry.txt",
    "scripts/check_environment.py", "scripts/manage_preferences.py", "scripts/make_layout_reference.py",
    "scripts/check_drawio.py", "scripts/export_drawio.py",
}
FENCED_BLOCK = re.compile(r"^\s{0,3}(```+|~~~+)[^\n]*\n.*?^\s{0,3}\1[ \t]*$", re.MULTILINE | re.DOTALL)
INLINE_LINK = re.compile(r"\]\(([^\s()]+)\)")
RESERVED = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³]|CONIN\$|CONOUT\$)(?:\.|$)", re.I)
VERSION = re.compile(r"(0|[1-9][0-9]{0,7})\.(0|[1-9][0-9]{0,7})\.(0|[1-9][0-9]{0,7})")
DIGEST = re.compile(r"[0-9a-f]{64}")
TRANSACTION = re.compile(r"[0-9a-f]{32}")
OFFICIAL_REPOSITORY = "Heinzt305/editable-scientific-diagrams"
OFFICIAL_API = "https://api.github.com/repos/" + OFFICIAL_REPOSITORY + "/releases/"
OFFICIAL_WEB = "https://github.com/" + OFFICIAL_REPOSITORY + "/releases/download/"


class UpdateError(Exception):
    """The operation could not be safely completed."""


def version_key(value):
    match = VERSION.fullmatch(value) if isinstance(value, str) else None
    if not match:
        raise UpdateError("Expected a stable version in X.Y.Z form.")
    return tuple(map(int, match.groups()))


def safe_parts(relative):
    if not isinstance(relative, str):
        raise UpdateError("Package paths must be strings.")
    parts = relative.split("/")
    for part in parts:
        if (not part or part in (".", "..") or part[-1] in " ."
                or RESERVED.match(part) or re.search(r'[<>:"\\|?*\x00-\x1f]', part)):
            raise UpdateError(f"Unsafe package path: {relative!r}")
    return parts


def check_real(path):
    """Reject link/junction traversal through an existing component."""
    for entry in reversed((path, *path.parents)):
        try:
            info = entry.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise UpdateError(f"Symbolic links and reparse points are unsupported: {entry}")


def sha256(path):
    with path.open("rb") as stream:
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise UpdateError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(stream):
    raw = stream.read(MAX_JSON + 1)
    if len(raw) > MAX_JSON:
        raise UpdateError("Release metadata exceeds the size limit.")
    data = json.loads(raw, object_pairs_hook=unique_object)
    if not isinstance(data, dict):
        raise UpdateError("Expected a JSON object.")
    return data


def read_metadata(path):
    check_real(path)
    with path.open("rb") as stream:
        return read_json(stream)


def json_bytes(data):
    return (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_atomic(path, data):
    temp = path.with_name(f"{path.name}.{uuid4().hex}.tmp")
    with temp.open("xb") as stream:
        stream.write(json_bytes(data))
        stream.flush()
        os.fsync(stream.fileno())
    temp.replace(path)


def product_metadata(data):
    if (data.get("schema") != SCHEMA or data.get("product") != PRODUCT
            or data.get("platform") != PLATFORM):
        raise UpdateError("Unsupported package or catalog product, schema, or platform.")


def register_path(relative, entries, is_dir):
    parts = safe_parts(relative)
    for size in range(1, len(parts) + 1):
        name = "/".join(parts[:size])
        expected = (name, size < len(parts) or is_dir)
        if entries.setdefault(name.casefold(), expected) != expected:
            raise UpdateError(f"Conflicting package path: {relative}")


def check_required(files):
    missing = REQUIRED - files
    if missing:
        raise UpdateError(f"Missing required Skill files: {', '.join(sorted(missing))}")


def check_runtime(directory, files):
    """Check packaged workflow resources independently of the archive's hashes."""
    check_required(files)
    directories = {p.as_posix() for name in files for p in Path(name).parents if p != Path(".")}
    for name in sorted(files):
        path = directory / name
        check_real(path)
        if not path.is_file():
            raise UpdateError(f"Missing installation file: {name}")
        if not name.endswith(".md"):
            continue
        text = FENCED_BLOCK.sub("", path.read_text(encoding="utf-8-sig"))
        for link in INLINE_LINK.findall(text):
            uri = urlsplit(link)
            if uri.scheme in ("https", "http", "mailto") and (uri.netloc or uri.scheme == "mailto"):
                continue
            if not uri.path and not uri.scheme and not uri.netloc:
                continue
            relative = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(uri.path)))
            if uri.scheme or uri.netloc or relative not in files and relative not in directories and relative != ".":
                raise UpdateError(f"Invalid installation resource link in {name}: {link}")


def manifest_data(data):
    product_metadata(data)
    version_key(data.get("version"))
    if data.get("kind") not in ("release", "preview"):
        raise UpdateError("Unknown release kind.")
    files = data.get("files")
    if not isinstance(files, dict) or len(files) > MAX_FILES:
        raise UpdateError("Invalid manifest file inventory or size.")
    check_required(files.keys())
    entries = {}
    register_path(MANIFEST, entries, False)
    for name, digest in files.items():
        if (name.casefold() == MANIFEST.casefold() or not isinstance(digest, str)
                or not DIGEST.fullmatch(digest)):
            raise UpdateError("Invalid manifest file or digest.")
        register_path(name, entries, False)
    return data


def inspect_install(directory):
    check_real(directory)
    marker = directory / MANIFEST
    if not marker.is_file():
        raise UpdateError("Installation lacks a release manifest. Use the source/Git installation procedure.")
    data = manifest_data(read_metadata(marker))
    expected = data["files"]
    directories = {p.as_posix() for name in expected for p in Path(name).parents if p != Path(".")}
    actual = set()
    for parent, dirs, files in os.walk(directory, followlinks=False, onerror=raise_walk_error):
        base = Path(parent)
        for name in dirs:
            child = base / name
            check_real(child)
            if child.relative_to(directory).as_posix() not in directories:
                raise UpdateError(f"Local directory outside the release inventory: {child.name}")
        for name in files:
            child = base / name
            check_real(child)
            relative = child.relative_to(directory).as_posix()
            if relative == MANIFEST:
                continue
            if relative not in expected or not child.is_file() or sha256(child) != expected[relative]:
                raise UpdateError(f"Local file differs from the release inventory: {relative}")
            actual.add(relative)
    if actual != expected.keys():
        raise UpdateError(f"Missing installed files: {', '.join(sorted(expected.keys() - actual))}")
    check_runtime(directory, actual)
    return data


def raise_walk_error(error):
    raise error


def identity(directory):
    if not directory.exists():
        return None
    marker = directory / MANIFEST
    check_real(marker)
    if not marker.is_file():
        raise UpdateError("Installation lacks a release manifest. Use the source/Git installation procedure.")
    digest = sha256(marker)
    data = inspect_install(directory)
    if sha256(marker) != digest:
        raise UpdateError("The release manifest changed while checking the installation.")
    if data["kind"] != "release":
        raise UpdateError("This is a preview installation. Use a separate destination for stable releases.")
    return {"version": data["version"], "manifest_sha256": digest}


def unpack(archive, output, version, kind):
    """Validate the archive and extract files into a new, empty staging directory."""
    with zipfile.ZipFile(archive) as package:
        members = package.infolist()
        if not members or len(members) > MAX_FILES + 1 or sum(x.file_size for x in members) > MAX_BYTES:
            raise UpdateError("Archive inventory exceeds size limits or is empty.")
        entries = {}
        file_entries = {}
        for member in members:
            parts = safe_parts(member.orig_filename)
            mode = stat.S_IFMT(member.external_attr >> 16)
            if (parts[0] != PRODUCT or len(parts) < 2 or member.is_dir()
                    or mode not in (0, stat.S_IFREG) or member.flag_bits & 1
                    or member.external_attr & (0x400 | 0x10)):
                raise UpdateError(f"Expected only regular files under {PRODUCT}/.")
            relative = "/".join(parts[1:])
            register_path(relative, entries, False)
            if relative in file_entries:
                raise UpdateError(f"Duplicate archive file: {relative}")
            file_entries[relative] = member
        if MANIFEST not in file_entries:
            raise UpdateError("Archive lacks a release manifest.")
        with package.open(file_entries[MANIFEST]) as metadata:
            data = manifest_data(read_json(metadata))
        if data["version"] != version or data["kind"] != kind:
            raise UpdateError("Archive version or release kind differs from the requested package.")
        if file_entries.keys() != (data["files"].keys() | {MANIFEST}):
            raise UpdateError("Archive and manifest file lists differ.")
        output.mkdir()
        for name, member in file_entries.items():
            target = output.joinpath(*safe_parts(name))
            target.parent.mkdir(parents=True, exist_ok=True)
            with package.open(member) as source, target.open("xb") as destination:
                shutil.copyfileobj(source, destination)
    return inspect_install(output)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "Redirects are not accepted for this release source.", headers, fp)


class ReleaseSource:
    """An explicitly supplied local or HTTPS catalog, with sibling ZIP assets."""

    def __init__(self, value):
        if value.startswith("https://"):
            url = urlsplit(value)
            if not url.hostname or url.username or url.password or url.query or url.fragment or url.path.endswith("/"):
                raise UpdateError("Use a direct HTTPS catalog URL without credentials, query, or fragment.")
            self.catalog = value
            self.open = build_opener(NoRedirect()).open
        elif "://" in value:
            raise UpdateError("Use a local catalog path or a trusted HTTPS catalog URL.")
        else:
            self.catalog = Path(os.path.abspath(value))
            self.open = self.open_local

    @staticmethod
    def open_local(path):
        check_real(path)
        if not path.is_file():
            raise UpdateError(f"Release source is not a regular file: {path}")
        return path.open("rb")

    def open_catalog(self):
        if isinstance(self.catalog, Path):
            return self.open(self.catalog)
        return self.open(self.catalog, timeout=30)

    def select(self, version):
        with self.open_catalog() as stream:
            data = read_json(stream)
        product_metadata(data)
        releases = data.get("releases")
        if not isinstance(releases, dict) or not releases:
            raise UpdateError("The catalog contains no stable releases.")
        for key in releases:
            version_key(key)
        latest = max(releases, key=version_key)
        selected = version or latest
        version_key(selected)
        entry = releases.get(selected)
        if not isinstance(entry, dict):
            raise UpdateError(f"Version is absent from the catalog: {selected}")
        asset = entry.get("file")
        if (not isinstance(asset, str) or not re.fullmatch(r"[a-zA-Z0-9_.-]+\.zip", asset)
                or len(safe_parts(asset)) != 1):
            raise UpdateError("The catalog asset must be a sibling ZIP filename.")
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not DIGEST.fullmatch(digest):
            raise UpdateError("The catalog asset requires a SHA-256 digest.")
        return selected, asset, digest

    def download(self, asset, digest, path):
        if isinstance(self.catalog, Path):
            stream = self.open(self.catalog.parent / asset)
        else:
            stream = self.open(self.catalog.rsplit("/", 1)[0] + "/" + asset, timeout=30)
        size = 0
        with stream, path.open("xb") as output:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                size += len(block)
                if size > MAX_BYTES:
                    raise UpdateError("Release ZIP exceeds the size limit.")
                output.write(block)
        if sha256(path) != digest:
            raise UpdateError("Release ZIP SHA-256 differs from the trusted catalog.")


class GitHubReleaseSource:
    """Pin metadata and all three attachments to one public official stable Release."""

    def __init__(self):
        self.open = build_opener(NoRedirect()).open
        self.assets = {}

    @staticmethod
    def asset_url(url, original):
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.username or parsed.password or parsed.fragment
                or parsed.netloc not in {"github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"}):
            raise UpdateError("Unapproved official asset download destination.")
        if parsed.netloc == "github.com":
            if url != original:
                raise UpdateError("Official asset redirected outside its pinned Release.")
        elif not parsed.path.startswith("/github-production-release-asset"):
            raise UpdateError("Unapproved official asset CDN path.")

    def stream(self, url, *, asset=False):
        original, seen = url, set()
        for _ in range(6):
            if url in seen:
                raise UpdateError("Official asset redirect loop.")
            seen.add(url)
            if asset:
                self.asset_url(url, original)
            elif not url.startswith(OFFICIAL_API):
                raise UpdateError("Unapproved official Release metadata URL.")
            request = Request(url, headers={"Accept": "application/octet-stream" if asset else "application/vnd.github+json",
                              "User-Agent": PRODUCT, "X-GitHub-Api-Version": "2022-11-28"})
            try:
                response = self.open(request, timeout=30)
                if getattr(response, "status", 200) != 200:
                    response.close()
                    raise UpdateError("Unexpected official download response.")
                return response
            except HTTPError as exc:
                location = exc.headers.get("Location") if exc.headers else None
                code = exc.code
                exc.close()
                if asset and code in {301, 302, 303, 307, 308} and location:
                    url = urljoin(url, location)
                    continue
                raise UpdateError("Official GitHub Release request failed (HTTP %s)." % code) from None
            except OSError:
                raise UpdateError("Official GitHub Release is unavailable; no installation changed.") from None
        raise UpdateError("Official asset redirect limit exceeded.")

    def attachment(self, name, limit):
        row = self.assets[name]
        with self.stream(row["browser_download_url"], asset=True) as response:
            raw = response.read(limit + 1)
        if len(raw) > limit or len(raw) != row["size"]:
            raise UpdateError("Official attachment size mismatch.")
        supplied = row.get("digest")
        if supplied is not None and supplied != "sha256:" + hashlib.sha256(raw).hexdigest():
            raise UpdateError("Official attachment digest mismatch.")
        return raw

    def select(self, version):
        if version is not None:
            version_key(version)
        endpoint = "tags/v" + version if version else "latest"
        with self.stream(OFFICIAL_API + endpoint) as response:
            release = read_json(response)
        tag = release.get("tag_name", "")
        if not isinstance(tag, str):
            raise UpdateError("Invalid official Release tag.")
        selected = tag[1:] if tag.startswith("v") else ""
        version_key(selected)
        if (release.get("draft") is not False or release.get("prerelease") is not False
                or not isinstance(release.get("published_at"), str) or not release["published_at"]
                or version is not None and version != selected):
            raise UpdateError("Expected the selected published ordinary stable GitHub Release.")
        archive = PRODUCT + "-" + selected + ".zip"
        expected = {"catalog.json", "SHA256SUMS.txt", archive}
        assets = release.get("assets")
        if not isinstance(assets, list) or len(assets) != 3:
            raise UpdateError("Official Release must have exactly three matching attachments.")
        self.assets = {}
        for row in assets:
            if not isinstance(row, dict):
                raise UpdateError("Invalid official asset metadata.")
            name = row.get("name")
            limit = MAX_BYTES if name == archive else MAX_JSON
            if (not isinstance(name, str) or name not in expected or name in self.assets or row.get("state") != "uploaded"
                    or type(row.get("size")) is not int or not 0 < row["size"] <= limit
                    or row.get("browser_download_url") != OFFICIAL_WEB + tag + "/" + name):
                raise UpdateError("Official asset name, location, size, or state mismatch.")
            self.assets[name] = row
        raw = self.attachment("catalog.json", MAX_JSON)
        data = read_json(io.BytesIO(raw))
        product_metadata(data)
        if not isinstance(data.get("releases"), dict) or set(data["releases"]) != {selected}:
            raise UpdateError("Official catalog must describe this Release only.")
        entry = data["releases"][selected]
        if (not isinstance(entry, dict) or entry.get("file") != archive or not isinstance(entry.get("sha256"), str)
                or not DIGEST.fullmatch(entry["sha256"]) or type(entry.get("size")) is not int
                or entry["size"] != self.assets[archive]["size"]):
            raise UpdateError("Official catalog and ZIP metadata differ.")
        supplied_digest = self.assets[archive].get("digest")
        if supplied_digest is not None and supplied_digest != "sha256:" + entry["sha256"]:
            raise UpdateError("Official ZIP metadata digest conflicts with the catalog.")
        try:
            lines = self.attachment("SHA256SUMS.txt", MAX_JSON).decode("ascii").splitlines()
            sums = {}
            for line in lines:
                match = re.fullmatch(r"([0-9a-f]{64})  ([A-Za-z0-9_.-]+)", line)
                if not match or match[2] in sums:
                    raise ValueError()
                sums[match[2]] = match[1]
        except (UnicodeError, ValueError):
            raise UpdateError("Invalid official checksum list.") from None
        if sums != {archive: entry["sha256"], "catalog.json": hashlib.sha256(raw).hexdigest()}:
            raise UpdateError("Official checksum list and catalog differ.")
        self.selected = (selected, archive, entry["sha256"])
        return self.selected

    def download(self, asset, digest, path):
        if not hasattr(self, "selected") or (self.selected[1], self.selected[2]) != (asset, digest):
            raise UpdateError("Download does not match the selected official Release.")
        raw = self.attachment(asset, MAX_BYTES)
        if hashlib.sha256(raw).hexdigest() != digest:
            raise UpdateError("Official ZIP differs from its pinned catalog.")
        with path.open("xb") as output:
            output.write(raw)


def target_path(value):
    target = Path(os.path.abspath(value))
    check_real(target)
    if target.name != PRODUCT or not target.parent.is_dir():
        raise UpdateError(f"Use a {PRODUCT} directory under an existing parent directory.")
    if any((entry / ".git").exists() or (entry / ".git").is_symlink()
           for entry in (target, *target.parents)):
        raise UpdateError("This is a Git worktree. Use your normal Git workflow.")
    return target


@contextmanager
def update_lock(state):
    check_real(state)
    state.mkdir(exist_ok=True)
    lock = state / "lock"
    check_real(lock)
    with lock.open("a+b") as handle:
        try:
            if os.name == "nt":
                import msvcrt
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise UpdateError("Another updater is using this installation.") from exc
        yield  # Closing the file releases the OS lock, including after process termination.


def transaction_path(state, key):
    if not isinstance(key, str) or not TRANSACTION.fullmatch(key):
        raise UpdateError("Invalid transaction identifier.")
    directory = state / key
    check_real(directory)
    return directory


def installation_record(state):
    path = state / INSTALL_RECORD
    check_real(path)
    return read_metadata(path) if path.exists() else None


def managed_identity(target, state):
    installed = identity(target)
    record = installation_record(state)
    if record is None:
        if installed is not None:
            raise UpdateError("Unregistered ZIP installation. Use adopt with its trusted release catalog first.")
    elif installed is None or installed != record.get("current"):
        raise UpdateError("Local installation version or manifest differs from the verified installation record.")
    return installed


def finish_update(state, pending):
    previous = {"id": pending["id"], "receipt": pending["before"]} if pending["before"] is not None else None
    write_atomic(state / INSTALL_RECORD, {"current": pending["after"], "previous": previous})
    (state / "pending.json").unlink()


def recover(target, state):
    journal = state / "pending.json"
    pending = read_metadata(journal)
    old = transaction_path(state, pending.get("id")) / "old"
    current = identity(target)
    before, after = pending["before"], pending["after"]
    record = installation_record(state)
    recorded = record["current"] if record else None
    if after is None or recorded not in (before, after):
        raise UpdateError("The interrupted update does not match the verified installation record.")
    if current == after and identity(old) == before:
        finish_update(state, pending)
        return "finished_interrupted_update"
    if current == before and not old.exists():
        journal.unlink()
        return "original_installation_retained"
    if current is None and before is not None and identity(old) == before:
        old.rename(target)
        journal.unlink()
        return "original_installation_restored"
    raise UpdateError("Cannot safely resolve the interrupted update. Keep both directories for manual recovery.")


def activate(target, state, transaction, before):
    staged = transaction / "staged"
    old = transaction / "old"
    pending = {"id": transaction.name, "before": before, "after": identity(staged)}
    if managed_identity(target, state) != before:
        raise UpdateError("Installation changed while preparing the update.")
    journal = state / "pending.json"
    write_atomic(journal, pending)
    try:
        if before is not None:
            target.rename(old)
        staged.rename(target)
        if identity(target) != pending["after"]:
            raise UpdateError("Installed files failed verification.")
    except (Exception, KeyboardInterrupt):
        # Retain the failed candidate, including files written by another application during the swap.
        if not staged.exists() and target.exists():
            target.rename(transaction / "failed")
        if old.exists():
            old.rename(target)
        journal.unlink()
        raise
    finish_update(state, pending)


def decide(args, target, state):
    journal = state / "pending.json"
    if args.action == "recover":
        if not journal.is_file():
            return {"status": "no_interrupted_update"}, None
        return {"status": "recovery_available", "install_dir": str(target)}, None
    if journal.exists():
        raise UpdateError("An update was interrupted. Run recover, then recover --apply.")
    if args.action == "adopt":
        if installation_record(state) is not None:
            raise UpdateError("An installation record already exists. Use check or recover.")
        current = identity(target)
    else:
        current = managed_identity(target, state)
    if args.action == "install" and current:
        raise UpdateError("Installation already exists. Use upgrade.")
    if args.action in ("adopt", "upgrade", "rollback") and not current:
        raise UpdateError("Installation does not exist. Use install.")
    if args.action == "rollback":
        previous = installation_record(state).get("previous")
        if previous is None:
            raise UpdateError("No verified previous installation is recorded.")
        backup = transaction_path(state, previous["id"]) / "old"
        receipt = previous["receipt"]
        if receipt is None or identity(backup) != receipt:
            raise UpdateError("Previous installation differs from its verified backup record.")
        version = receipt["version"]
        material = (backup, receipt)
    else:
        if not args.source:
            raise UpdateError("Specify a trusted release catalog with --source.")
        source = GitHubReleaseSource() if args.source == "github" else ReleaseSource(args.source)
        requested = (args.version or current["version"]) if args.action == "adopt" else args.version
        version, asset, digest = source.select(requested)
        material = (source, asset, digest)
    installed = current["version"] if current else None
    status = "ready"
    if args.action != "adopt" and version == installed:
        status = "up_to_date"
    elif installed and not args.version and args.action in ("check", "upgrade"):
        if version_key(version) < version_key(installed):
            status = "installed_is_newer"
    return {
        "status": status, "operation": args.action, "installed": installed, "target_version": version,
        "install_dir": str(target), "platform": PLATFORM,
        "scope": "Skill files only; preferences, cache, galleries, and research belong outside the installation",
    }, material


def stage_release(material, transaction, version):
    source, asset, digest = material
    archive = transaction / "download.zip"
    source.download(asset, digest, archive)
    unpack(archive, transaction / "staged", version, "release")
    archive.unlink()


def adopt(target, state, material, version):
    with TemporaryDirectory(dir=state, prefix="adopt-") as directory:
        transaction = Path(directory)
        stage_release(material, transaction, version)
        receipt = identity(transaction / "staged")
        if identity(target) != receipt:
            raise UpdateError("The manual installation does not match the catalog-verified archive.")
        write_atomic(state / INSTALL_RECORD, {"current": receipt, "previous": None})


def apply_update(args, target, state):
    if target.resolve() in Path(__file__).resolve().parents:
        raise UpdateError("Copy this updater outside the installation before applying changes.")
    with update_lock(state):
        decision, material = decide(args, target, state)
        if args.action == "recover" and decision["status"] == "recovery_available":
            return {"status": recover(target, state), "install_dir": str(target)}
        if decision["status"] != "ready":
            return decision
        print(json.dumps({"applying": decision}, ensure_ascii=True), file=sys.stderr, flush=True)
        if args.action == "adopt":
            adopt(target, state, material, decision["target_version"])
            decision["status"] = "adopted"
            return decision
        before = managed_identity(target, state)
        transaction = state / uuid4().hex
        transaction.mkdir()
        staged = transaction / "staged"
        if args.action == "rollback":
            backup, receipt = material
            shutil.copytree(backup, staged)
            if identity(staged) != receipt:
                raise UpdateError("Previous installation changed while preparing rollback.")
        else:
            stage_release(material, transaction, decision["target_version"])
        activate(target, state, transaction, before)
        decision["status"] = "applied"
        return decision


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "install", "adopt", "upgrade", "rollback", "recover"))
    parser.add_argument("--install-dir", required=True, help="Explicit directory of the Skill installation.")
    parser.add_argument("--source", help="github for the official public Release, or a trusted local/direct HTTPS catalog.")
    parser.add_argument("--version", help="Stable version X.Y.Z; otherwise select the latest catalog version.")
    parser.add_argument("--apply", action="store_true", help="Apply the selected change. Omit to inspect it.")
    args = parser.parse_args(argv)
    if ((args.action == "check" and args.apply)
            or (args.action in ("rollback", "recover") and (args.source or args.version))):
        parser.error("These options do not apply to the selected action.")
    try:
        target = target_path(args.install_dir)
        state = target.parent / f".{target.name}-updates"
        check_real(state)
        result = apply_update(args, target, state) if args.apply else decide(args, target, state)[0]
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (UpdateError, OSError, ValueError, KeyError, zipfile.BadZipFile, zlib.error) as exc:
        print(f"Update stopped: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Update interrupted. Use recover if a pending transaction is reported.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
