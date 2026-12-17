"""Native positive and negative oracles for Git subprocess output memory limits."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import tracemalloc
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from cora import git_snapshot


class GitOutputLimitTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        fake_git = self.root / 'git'
        fake_git.write_text(
            '#!' + sys.executable + '\n'
            'import os,sys,time\n'
            'case=os.environ.get("CORA_FAKE_GIT_CASE", "normal")\n'
            'if case == "overflow":\n'
            '  for i in range(512): os.write(1, b"X"*65536)\n'
            'elif case == "batch_overflow":\n'
            '  os.read(0, 1024)\n'
            '  for i in range(512): os.write(1, b"X"*65536)\n'
            'elif case == "stderr_overflow":\n'
            '  for i in range(512): os.write(2, b"E"*65536)\n'
            'elif case == "timeout": time.sleep(5)\n'
            'elif case == "failed":\n'
            '  os.write(2,b"expected local Git failure")\n'
            '  sys.exit(3)\n'
            'elif case == "batch_normal":\n'
            '  for oid in sys.stdin.buffer.read().splitlines():\n'
            '    sys.stdout.buffer.write(oid+b" blob 3\\nabc\\n")\n'
            'else: os.write(1,b"actual git output\\x00binary")\n',
            encoding='utf-8',
        )
        fake_git.chmod(0o755)
        self.env = {'PATH': str(self.root) + os.pathsep + os.environ.get('PATH', '')}

    def invoke(self, case, func):
        with patch.dict(os.environ, {**self.env, 'CORA_FAKE_GIT_CASE': case}):
            return func()

    def test_small_binary_git_stdout_is_identical(self):
        data = self.invoke('normal', lambda: git_snapshot.git(self.root, 'status', max_output=100))
        self.assertEqual(data, b'actual git output\x00binary')

    def test_nonzero_exit_preserves_bounded_diagnostic(self):
        with self.assertRaisesRegex(ValueError, 'expected local Git failure'):
            self.invoke('failed', lambda: git_snapshot.git(self.root, 'status', max_output=100))

    def test_stdout_guard_rejects_before_large_memory_allocation(self):
        tracemalloc.start()
        try:
            with self.assertRaisesRegex(ValueError, 'Git response exceeds local bound'):
                self.invoke('overflow', lambda: git_snapshot.git(self.root, 'status', max_output=1024, timeout=3))
            _, peak = tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        self.assertLess(peak, 2 * 1024 * 1024, 'stdout was fully collected before rejection')

    def test_batch_guard_is_incremental_too(self):
        with self.assertRaisesRegex(ValueError, 'Git batch response exceeds source-derived budget'):
            self.invoke('batch_overflow', lambda: git_snapshot._batch(self.root, '--batch', ['a'*40], 1024))

    def test_stderr_guard_is_incremental(self):
        with self.assertRaisesRegex(ValueError, 'Git stderr exceeds local bound'):
            self.invoke('stderr_overflow', lambda: git_snapshot.git(self.root, 'status', max_output=1024, timeout=3))

    def test_timeout_still_fails_closed(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.invoke('timeout', lambda: git_snapshot.git(self.root, 'status', max_output=1024, timeout=1))

    def test_overflow_detected_during_post_exit_join_cannot_succeed(self):
        # Real bytes from a child, deterministic scheduling of reader delivery.
        release = threading.Event()
        original_read = os.read
        original_join = threading.Thread.join

        def delayed_read(fd, size):
            if threading.current_thread().name.endswith('(drain)'):
                if not release.wait(5):
                    raise OSError('fixture gate timed out')
            return original_read(fd, size)

        def scheduled_join(thread, timeout=None):
            if thread.name.endswith('(drain)'):
                release.set()
                return original_join(thread, timeout=1)
            return original_join(thread, timeout=timeout)

        with patch('cora.git_snapshot.os.read', delayed_read), \
                patch('cora.git_snapshot.threading.Thread.join', scheduled_join):
            with self.assertRaisesRegex(ValueError, 'Git response exceeds local bound'):
                git_snapshot._run_bounded_git(
                    [sys.executable, '-c', 'import os; os.write(1,b"x"*1025)'],
                    output_limit=1024, timeout=3)

    def test_batch_framing_preserved(self):
        ids = ['a'*40, 'b'*40]
        actual = self.invoke('batch_normal', lambda: git_snapshot._batch(self.root, '--batch', ids, 512))
        expected = b''.join(x.encode() + b' blob 3\nabc\n' for x in ids)
        self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
