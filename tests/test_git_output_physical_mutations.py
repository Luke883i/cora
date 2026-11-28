"""Preregistered physical source lesions: the original Git-output oracle must kill them."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cora.git_snapshot as snapshot


class PhysicalGitOutputMutations(unittest.TestCase):
    def test_stdout_and_stderr_limit_removal_are_killed(self):
        baseline = Path(snapshot.__file__).read_text('utf-8')
        anchor = "if len(part) > remaining:"
        read = "os.read(pipe.fileno(), min(65536, remaining + 1))"
        self.assertEqual(baseline.count(anchor), 1, 'unique lesion anchor required')
        self.assertEqual(baseline.count(read), 1, 'unique read anchor required')
        for case, oracle in (
            ('stdout', 'test_stdout_guard_rejects_before_large_memory_allocation'),
            ('stderr', 'test_stderr_guard_is_incremental'),
        ):
            with self.subTest(lesion=case), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                package = folder / 'src' / 'cora'
                package.parent.mkdir()
                shutil.copytree(Path(snapshot.__file__).parent, package)
                changed = baseline.replace(read, 'os.read(pipe.fileno(), 65536)', 1)
                changed = changed.replace(anchor, 'if False:', 1)
                (package / 'git_snapshot.py').write_text(changed, encoding='utf-8')
                tests = folder / 'tests'
                tests.mkdir()
                shutil.copyfile(Path(__file__).with_name('test_bounded_git_output.py'),
                                tests / 'test_bounded_git_output.py')
                env = dict(os.environ, PYTHONPATH=str(folder / 'src'))
                result = subprocess.run(
                    [sys.executable, '-m', 'unittest', 'discover', '-s', str(tests),
                     '-p', 'test_bounded_git_output.py', '-k', oracle, '-v'],
                    cwd=folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    timeout=14, check=False, text=True)
                combined = result.stdout + result.stderr
                self.assertNotEqual(result.returncode, 0, 'source mutant SURVIVED: '+case)
                self.assertIn(oracle, combined)
                self.assertIn('FAIL:', combined, 'mutant failed for unrelated infrastructure reason: '+combined[-700:])


if __name__ == '__main__':
    unittest.main()
