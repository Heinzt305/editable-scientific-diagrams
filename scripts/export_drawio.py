"""Export with an existing draw.io Desktop. Python 3.8+, standard library only.

No installation, shell execution, persistent environment changes or automatic retry.
Runtime data and diagnostics are retained, including on failure.
"""
import argparse
import ctypes
import json
import math
import os
from pathlib import Path
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zlib


def inside(path, root):
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def resolve_executable(value=None):
    """Explicit path/name first; then environment, PATH and conventional app paths."""
    requested = value or os.environ.get('DRAWIO_EXECUTABLE')
    if requested:
        candidates = [requested]
    else:
        candidates = ['drawio', 'draw.io']
        if sys.platform == 'darwin':
            candidates += ['/Applications/draw.io.app', str(Path.home() / 'Applications/draw.io.app')]
        elif os.name == 'nt':
            for key in ('LOCALAPPDATA', 'ProgramFiles', 'ProgramFiles(x86)'):
                base = os.environ.get(key)
                if base:
                    candidates += [str(Path(base) / 'draw.io/draw.io.exe'),
                                   str(Path(base) / 'Programs/draw.io/draw.io.exe')]
    for candidate in candidates:
        path = Path(candidate).expanduser()
        if path.suffix.lower() == '.app' and path.is_dir():
            path = path / 'Contents/MacOS/draw.io'
        elif not path.is_file():
            found = shutil.which(str(candidate))
            if not found:
                continue
            path = Path(found)
        if path.is_file():
            path = path.resolve()
            if path.suffix.lower() in ('.bat', '.cmd'):
                raise ValueError('Use the actual executable, not a batch launcher.')
            if os.name != 'nt' and not os.access(str(path), os.X_OK):
                raise ValueError('Executable lacks execute permission: ' + str(path))
            return path
    raise ValueError('draw.io Desktop not found; supply --executable or DRAWIO_EXECUTABLE. Nothing was installed.')


def runtime_environment(runtime, windows=None):
    windows = os.name == 'nt' if windows is None else windows
    env = os.environ.copy()
    # An Electron parent may export this; inheriting it runs Electron as Node.
    env.pop('ELECTRON_RUN_AS_NODE', None)
    names = {'TEMP': 'temp', 'TMP': 'temp', 'TMPDIR': 'temp'}
    if windows:
        names.update(APPDATA='roaming', LOCALAPPDATA='local')
    else:
        names.update(HOME='home', XDG_CONFIG_HOME='config', XDG_CACHE_HOME='cache',
                     XDG_DATA_HOME='data', XDG_STATE_HOME='state')
        authority = Path(env.get('HOME', str(Path.home()))) / '.Xauthority'
        if 'XAUTHORITY' not in env and authority.is_file():
            env['XAUTHORITY'] = str(authority.resolve())
    for key, name in names.items():
        folder = runtime / name
        folder.mkdir(exist_ok=True)
        env[key] = str(folder)
    profile = runtime / 'profile'
    profile.mkdir()
    (profile / 'config.json').write_text(json.dumps({
        'enableSpellCheck': False, 'checkForUpdates': False
    }), encoding='utf-8')
    return env, profile


def command_for(executable, source, output, fmt, profile, width=None, gpu='safe'):
    command = [str(executable), '--user-data-dir=' + str(profile)]
    if gpu == 'safe':
        command += ['--disable-acceleration', '--in-process-gpu']
    command += ['--export', '--format', fmt, '--output', str(output)]
    if fmt == 'png' and width is not None:
        command += ['--width', str(width)]
    if fmt == 'svg':
        command += ['--embed-diagram']
    return command + [str(source)]


def terminate_tree(process, log):
    if os.name == 'nt':
        # Exact launched PID only, never terminate by application name.
        result = subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                stdout=log, stderr=log, timeout=10,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode and process.poll() is None:
            raise RuntimeError('Process-tree termination failed; inspect the retained log.')
    else:
        # Popen starts a new session, isolating this export from other app instances.
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait(timeout=10)


def launch(command, runtime, env, timeout):
    kwargs = {'cwd': str(runtime), 'env': env, 'stdin': subprocess.DEVNULL}
    previous_mode = None
    if os.name == 'nt':
        kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
        kernel = ctypes.windll.kernel32
        kernel.SetErrorMode.argtypes = [ctypes.c_uint]
        kernel.SetErrorMode.restype = ctypes.c_uint
        previous_mode = kernel.SetErrorMode(0x0001 | 0x0002 | 0x8000)
    else:
        kwargs['start_new_session'] = True
    try:
        with (runtime / 'stdout.log').open('wb') as out, (runtime / 'stderr.log').open('wb') as err:
            process = subprocess.Popen(command, stdout=out, stderr=err, **kwargs)
            try:
                return process.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                terminate_tree(process, err)
                raise RuntimeError('Export timed out or was interrupted; no automatic retry.')
    finally:
        if previous_mode is not None:
            kernel.SetErrorMode(previous_mode)


def validate_output(path, fmt, width=None):
    if fmt == 'svg':
        if ET.parse(path).getroot().tag.rsplit('}', 1)[-1] != 'svg':
            raise ValueError('Export is not an SVG document.')
        return
    # Detect incomplete/error output without requiring an imaging dependency.
    with path.open('rb') as stream:
        if stream.read(8) != b'\x89PNG\r\n\x1a\n':
            raise ValueError('Export is not a PNG.')
        seen_header = seen_data = False
        while True:
            head = stream.read(8)
            if len(head) != 8:
                raise ValueError('Truncated PNG.')
            length, kind = struct.unpack('>I4s', head)
            payload = stream.read(length)
            checksum = stream.read(4)
            if len(payload) != length or len(checksum) != 4:
                raise ValueError('Truncated PNG chunk.')
            if (zlib.crc32(kind + payload) & 0xffffffff) != struct.unpack('>I', checksum)[0]:
                raise ValueError('PNG checksum mismatch.')
            if not seen_header:
                if kind != b'IHDR' or length != 13:
                    raise ValueError('Missing PNG header.')
                w, h = struct.unpack('>II', payload[:8])
                if not w or not h or (width is not None and w != width):
                    raise ValueError('PNG dimensions do not match the request.')
                seen_header = True
            if kind == b'IDAT':
                seen_data = True
            if kind == b'IEND':
                if length or not seen_data or stream.read(1):
                    raise ValueError('Invalid PNG ending.')
                return


def export(args):
    source = Path(args.source).expanduser().resolve(strict=True)
    output = Path(args.output).expanduser().resolve()
    fmt = args.format or output.suffix.lstrip('.').lower()
    if not source.is_file() or fmt not in ('png', 'svg'):
        raise ValueError('Supply a source file and PNG or SVG output format.')
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        raise ValueError('--timeout must be a finite positive number.')
    if args.width is not None and (args.width <= 0 or fmt != 'png'):
        raise ValueError('--width must be positive and is only supported for PNG.')
    if os.path.lexists(str(Path(args.output).expanduser())) or output == source:
        raise ValueError('Destination exists; use a new name to preserve previous results.')
    base = Path(args.runtime_dir).expanduser().resolve() if args.runtime_dir else output.parent / '.drawio-runtime'
    if args.workspace:
        workspace = Path(args.workspace).expanduser().resolve(strict=True)
        if not workspace.is_dir() or not all(inside(p, workspace) for p in (source, output, base)):
            raise ValueError('Source, destination and runtime directory must stay within --workspace.')
    executable = resolve_executable(args.executable)
    output.parent.mkdir(parents=True, exist_ok=True)
    base.mkdir(parents=True, exist_ok=True)
    runtime = Path(tempfile.mkdtemp(prefix='export-', dir=str(base))).resolve()
    report = {'status': 'started', 'format': fmt, 'source': str(source), 'output': str(output)}
    try:
        env, profile = runtime_environment(runtime)
        staged = runtime / ('render.' + fmt)
        command = command_for(executable, source, staged, fmt, profile, args.width, args.gpu)
        report['command'] = command  # Do not dump the inherited environment or secrets.
        code = launch(command, runtime, env, args.timeout)
        report['returncode'] = code
        if code != 0 or not staged.is_file() or staged.stat().st_size == 0:
            stderr = runtime / 'stderr.log'
            if code and stderr.is_file():
                with stderr.open('rb') as log:
                    if any(b'install_dir_access.cc:' in line
                           and b'Sandboxed processes cannot read ' in line for line in log):
                        report['failure_kind'] = 'electron_startup_read_denied'
                        raise RuntimeError('Electron startup resource read check failed. '
                                           'Verify the host execution route before retrying.')
            if (code & 0xffffffff) == 0x80000003:
                raise RuntimeError('draw.io exited with status 0x80000003. '
                                   'Inspect the launch diagnostics before retrying.')
            raise RuntimeError('Export failed or produced no output.')
        validate_output(staged, fmt, args.width)
        # Exclusive creation also refuses a destination created while draw.io ran.
        with output.open('xb') as destination, staged.open('rb') as origin:
            shutil.copyfileobj(origin, destination)
        report['status'] = 'completed'
        return output, runtime
    except Exception as exc:
        report.update(status='failed', error=str(exc))
        raise RuntimeError('{} Diagnostics: {}'.format(exc, runtime)) from exc
    finally:
        (runtime / 'result.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--executable', help='Executable path/PATH name, AppImage, or macOS .app; otherwise auto-discover.')
    p.add_argument('--source', required=True)
    p.add_argument('--output', required=True)
    p.add_argument('--format', choices=('png', 'svg'), help='Default: infer from output extension.')
    p.add_argument('--width', type=int, help='PNG width in pixels; omitted means draw.io native export size.')
    p.add_argument('--timeout', type=float, default=45, help='Export timeout in seconds (default: 45).')
    p.add_argument('--runtime-dir', help='Runtime parent; default: .drawio-runtime beside output.')
    p.add_argument('--workspace', help='Optional boundary for source/output/runtime paths; checks resolved symlinks.')
    p.add_argument('--gpu', choices=('safe', 'default'), default='safe', help='safe uses software/in-process GPU flags; default leaves GPU choice to draw.io.')
    return p


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(errors='backslashreplace')
    try:
        output, runtime = export(parser().parse_args())
    except (OSError, ValueError, RuntimeError) as exc:
        print('Error: ' + str(exc), file=sys.stderr)
        return 1
    print('Export: {}\nDiagnostics: {}'.format(output, runtime))
    return 0


if __name__ == '__main__':
    sys.exit(main())
