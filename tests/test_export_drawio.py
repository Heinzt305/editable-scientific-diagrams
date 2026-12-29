"""Standard-library tests; uses isolated temporary directories without touching Skill dir."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import zlib

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / 'scripts'
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import export_drawio as ex


class ExportTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix='drawio-export-test-')
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()
        self.source = self.root / 'source with space 图.drawio'
        self.source.write_text('<mxfile/>', encoding='utf-8')
        self.output = self.root / 'result with space 图.svg'
        self.args = ex.parser().parse_args(['--executable', sys.executable,
            '--source', str(self.source), '--output', str(self.output), '--workspace', str(self.root)])

    def test_export_paths_logs_and_environment(self):
        original = dict(os.environ)
        def render(command, runtime, env, timeout):
            self.assertEqual(command[-1], str(self.source))
            self.assertTrue(ex.inside(Path(env['TEMP']), runtime))
            self.assertIn('--in-process-gpu', command)
            self.assertNotIn('--no-sandbox', command)
            Path(command[command.index('--output') + 1]).write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            return 0
        with mock.patch.object(ex, 'launch', side_effect=render):
            output, runtime = ex.export(self.args)
        self.assertTrue(output.is_file())
        self.assertEqual(json.loads((runtime/'result.json').read_text(encoding='utf-8'))['status'], 'completed')
        self.assertEqual(dict(os.environ), original)

    def test_existing_file_is_not_overwritten(self):
        self.output.write_text('keep')
        with mock.patch.object(ex, 'launch') as launch:
            with self.assertRaises(ValueError):
                ex.export(self.args)
            launch.assert_not_called()
        self.assertEqual(self.output.read_text(), 'keep')

    def test_workspace_escape_is_rejected(self):
        self.args.output = str(self.root.parent / 'escape.svg')
        with self.assertRaises(ValueError):
            ex.export(self.args)

    def test_invalid_render_is_retained_not_published(self):
        def render(command, runtime, env, timeout):
            Path(command[command.index('--output')+1]).write_text('<html/>')
            return 0
        with mock.patch.object(ex, 'launch', side_effect=render) as launch:
            with self.assertRaises(RuntimeError):
                ex.export(self.args)
            self.assertEqual(launch.call_count, 1)
        self.assertFalse(self.output.exists())
        results = list((self.root/'.drawio-runtime').glob('*/result.json'))
        self.assertEqual(json.loads(results[0].read_text(encoding='utf-8'))['status'], 'failed')

    def test_nonzero_exit_does_not_publish_or_retry(self):
        with mock.patch.object(ex, 'launch', return_value=2) as launch:
            with self.assertRaises(RuntimeError):
                ex.export(self.args)
            self.assertEqual(launch.call_count, 1)
        self.assertFalse(self.output.exists())

    def test_electron_startup_read_denial_uses_stderr(self):
        def fail(command, runtime, env, timeout):
            (runtime / 'stderr.log').write_bytes(
                b'FATAL:electron/install_dir_access.cc:52] '
                b'Sandboxed processes cannot read C:\\Program Files\\draw.io\n')
            return 0x80000003

        with mock.patch.object(ex, 'launch', side_effect=fail) as launch:
            with self.assertRaisesRegex(RuntimeError, 'Electron startup resource read check failed'):
                ex.export(self.args)
            launch.assert_called_once()
        report_path = next((self.root / '.drawio-runtime').glob('*/result.json'))
        report = json.loads(report_path.read_text(encoding='utf-8'))
        self.assertEqual(report['failure_kind'], 'electron_startup_read_denied')
        self.assertEqual(report['returncode'], 0x80000003)
        self.assertFalse(self.output.exists())

    def test_breakpoint_exit_with_empty_stderr_does_not_assert_read_denial(self):
        def fail(command, runtime, env, timeout):
            (runtime / 'stderr.log').touch()
            return 0x80000003

        with mock.patch.object(ex, 'launch', side_effect=fail) as launch:
            with self.assertRaisesRegex(RuntimeError, 'exited with status 0x80000003'):
                ex.export(self.args)
            launch.assert_called_once()
        report_path = next((self.root / '.drawio-runtime').glob('*/result.json'))
        report = json.loads(report_path.read_text(encoding='utf-8'))
        self.assertNotIn('failure_kind', report)
        self.assertFalse(self.output.exists())

    def test_child_environment_windows_and_unix(self):
        original = dict(os.environ)
        for windows, keys in [(True, ['APPDATA','LOCALAPPDATA']),
                              (False, ['HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME','XDG_DATA_HOME','XDG_STATE_HOME'])]:
            runtime = self.root / str(windows)
            runtime.mkdir()
            with mock.patch.dict(os.environ, {'ELECTRON_RUN_AS_NODE':'1'}):
                env, profile = ex.runtime_environment(runtime, windows=windows)
            for key in keys:
                self.assertTrue(ex.inside(Path(env[key]), runtime))
            self.assertNotIn('ELECTRON_RUN_AS_NODE', env)
            self.assertTrue((profile/'config.json').is_file())
        self.assertEqual(dict(os.environ), original)

    def test_macos_bundle_resolution(self):
        bundle = self.root / 'drawing app.app'
        binary = bundle/'Contents/MacOS/draw.io'
        binary.parent.mkdir(parents=True)
        binary.write_text('fixture')
        binary.chmod(0o700)
        self.assertEqual(ex.resolve_executable(str(bundle)), binary.resolve())

    def test_environment_discovery_and_missing_explicit_executable(self):
        with mock.patch.dict(os.environ, {'DRAWIO_EXECUTABLE':sys.executable}):
            self.assertEqual(ex.resolve_executable(), Path(sys.executable).resolve())
            with self.assertRaises(ValueError):
                ex.resolve_executable(str(self.root/'missing-executable'))

    def test_optional_gpu_flags_and_no_fixed_width(self):
        command = ex.command_for(Path(sys.executable), self.source, self.output, 'svg', self.root, gpu='default')
        self.assertNotIn('--disable-acceleration', command)
        self.assertNotIn('--width', command)
        self.assertIn('--embed-diagram', command)
        self.args.width = 100
        with self.assertRaises(ValueError):
            ex.export(self.args)

    def test_timeout_terminates_once(self):
        process = mock.Mock()
        process.wait.side_effect = subprocess.TimeoutExpired('drawio', 1)
        with mock.patch.object(ex.subprocess, 'Popen', return_value=process), \
             mock.patch.object(ex, 'terminate_tree') as terminate:
            with self.assertRaises(RuntimeError):
                ex.launch(['fixture'], self.root, dict(os.environ), 1)
            terminate.assert_called_once()

    def test_posix_session_and_group_cleanup(self):
        process = mock.Mock(pid=12345)
        process.wait.return_value = 0
        with mock.patch.object(ex.os, 'name', 'posix'), \
             mock.patch.object(ex.subprocess, 'Popen', return_value=process) as popen:
            ex.launch(['fixture'], self.root, {}, 1)
            self.assertTrue(popen.call_args.kwargs['start_new_session'])
        with mock.patch.object(ex.os, 'name', 'posix'), \
             mock.patch.object(ex.os, 'killpg', create=True) as killpg, \
             mock.patch.object(ex.signal, 'SIGKILL', 9, create=True):
            ex.terminate_tree(process, None)
            killpg.assert_called_once_with(12345, ex.signal.SIGKILL)

    @unittest.skipUnless(os.name == 'nt', 'Windows-specific taskkill branch')
    def test_windows_cleanup_targets_launched_pid_only(self):
        process = mock.Mock(pid=12345)
        with mock.patch.object(ex.subprocess, 'run') as run:
            run.return_value.returncode = 0
            ex.terminate_tree(process, None)
            self.assertEqual(run.call_args.args[0], ['taskkill','/PID','12345','/T','/F'])
            self.assertEqual(run.call_args.kwargs['timeout'], 10)

    def test_png_structure_width_and_truncation(self):
        def chunk(kind, payload):
            return struct.pack('>I', len(payload)) + kind + payload + struct.pack('>I', zlib.crc32(kind+payload)&0xffffffff)
        content = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB',1,1,8,2,0,0,0))
        content += chunk(b'IDAT', zlib.compress(b'\0\0\0\0')) + chunk(b'IEND',b'')
        p = self.root/'image.png'
        p.write_bytes(content)
        ex.validate_output(p, 'png', 1)
        with self.assertRaises(ValueError):
            ex.validate_output(p, 'png', 2)
        damaged = bytearray(content)
        damaged[30] ^= 1
        p.write_bytes(damaged)
        with self.assertRaises(ValueError):
            ex.validate_output(p, 'png', 1)
        p.write_bytes(content[:-2])
        with self.assertRaises(ValueError):
            ex.validate_output(p, 'png', 1)


if __name__ == '__main__':
    unittest.main()
