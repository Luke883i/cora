"""PR-16 independent Git object oracle, mutation and subprocess-budget tests."""
from __future__ import annotations

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cora.git_snapshot as gs


def run(repo: Path, *args: str) -> bytes:
    return subprocess.check_output(['git', '-C', str(repo), *args])


class GitBatchFalsification(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        run(self.repo, 'init', '-q')
        run(self.repo, 'config', 'user.name', 'Fixture')
        run(self.repo, 'config', 'user.email', 'fixture@invalid.example')
        for i in range(100):
            (self.repo / ('file-%03d.dat' % i)).write_bytes(b'same payload\x00data' if i % 10 == 0 else (str(i)*i).encode())
        (self.repo / 'pointer').write_bytes(b'version https://git-lfs.github.com/spec/v1\n' + b'oid sha256:a\n')
        (self.repo / 'binary').write_bytes(b'\x00\nblob 99\x00\xff' * 24)
        (self.repo / 'large').write_bytes(b'large' * 200)
        (self.repo / 'target').symlink_to('file-000.dat')
        run(self.repo, 'add', '-A')
        run(self.repo, 'commit', '-qm', 'source snapshot fixture')
        self.sha = run(self.repo, 'rev-parse', 'HEAD').decode().strip()

    def tearDown(self):
        self.tmp.cleanup()

    def oracle(self, limit):
        rows = {}
        raw = run(self.repo, 'ls-tree', '-rz', '--full-tree', self.sha)
        for row in raw.split(b'\x00'):
            if not row: continue
            prefix, path = row.split(b'\t')
            mode, kind, oid = prefix.split(b' ')
            key = path.decode('utf-8')
            if mode == b'120000':
                rows[key] = ('symlink_unresolved', None, None)
                continue
            size = int(run(self.repo, 'cat-file', '-s', oid.decode()))
            if size > limit:
                rows[key] = ('blob_too_large', None, None)
                continue
            data = run(self.repo, 'cat-file', 'blob', oid.decode())
            if data.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
                rows[key] = ('lfs_pointer_unresolved', None, None)
            else:
                rows[key] = ('observed_git_blob', size, hashlib.sha256(data).hexdigest())
        return rows

    def test_binary_duplicate_symlink_lfs_and_bounded_objects(self):
        for max_blob in (1, 20, 8*1024*1024):
            report = gs.snapshot(self.repo, self.sha, max_blob=max_blob)
            observed = {r['path']:(r['status'],r['size'],r['sha256']) for r in report['records']}
            self.assertEqual(observed, self.oracle(max_blob))
            self.assertEqual(report, gs.snapshot(self.repo,self.sha,max_blob=max_blob))

    def test_subprocess_budget_is_bounded_not_per_file(self):
        original = gs._run_bounded_git
        calls = []
        def audited(command, **kwargs):
            if command and command[0] == 'git':
                calls.append(command)
            return original(command, **kwargs)
        with patch.object(gs, '_run_bounded_git', side_effect=audited):
            report = gs.snapshot(self.repo, self.sha)
        self.assertEqual(len(report['records']),104)
        self.assertLessEqual(len(calls),5, calls)
        self.assertEqual(len([c for c in calls if 'cat-file' in c]),2)

    def test_uncommitted_worktree_is_not_observed(self):
        initial=gs.snapshot(self.repo,self.sha)
        (self.repo/'file-001.dat').write_bytes(b'untrusted working tree')
        self.assertEqual(initial,gs.snapshot(self.repo,self.sha))

    def test_corrupted_batch_headers_fail_closed(self):
        with patch.object(gs, '_batch', return_value=b'deadbeef blob 5\nhello\n'):
            with self.assertRaises(ValueError):
                gs.snapshot(self.repo, self.sha)



class AggregateGitSnapshotBudgetTests(unittest.TestCase):
    """H3: a real Git tree with bounded blobs but unbounded aggregate content."""

    @classmethod
    def setUpClass(cls):
        cls.t = tempfile.TemporaryDirectory()
        cls.repo = Path(cls.t.name)
        run(cls.repo, 'init', '-q')
        run(cls.repo, 'config', 'user.name', 'Aggregate Git Fixture')
        run(cls.repo, 'config', 'user.email', 'snapshot@invalid.example')
        cls.revisions={}
        for index in range(128):
            payload=(f'record-{index:03d}-'.encode() * 3277)[:32768]
            (cls.repo/f'record-{index:03d}.bin').write_bytes(payload)
            if index+1 in (8,64,128):
                run(cls.repo,'add','-A')
                run(cls.repo,'commit','-qm',f'{index+1} real source blobs')
                cls.revisions[index+1]=run(cls.repo,'rev-parse','HEAD').decode().strip()

    @classmethod
    def tearDownClass(cls):
        cls.t.cleanup()

    def test_genuine_git_8_64_128_unique_blobs_have_aggregate_budget(self):
        import tracemalloc
        cap=300*1024
        first=gs.snapshot(self.repo,self.revisions[8], max_total_bytes=cap)
        self.assertEqual(len(first['records']), 8)
        for size in (64,128):
            with self.subTest(blob_count=size):
                with patch.object(gs, '_read_objects', wraps=gs._read_objects) as loaded:
                    tracemalloc.start()
                    try:
                        with self.assertRaisesRegex(ValueError,'aggregate Git snapshot byte budget exceeded'):
                            gs.snapshot(self.repo,self.revisions[size], max_total_bytes=cap)
                        _,peak=tracemalloc.get_traced_memory()
                    finally:
                        tracemalloc.stop()
                    self.assertLess(peak, 2*1024*1024)
                    loaded.assert_not_called()

    def test_object_count_bound_is_enforced_before_loading(self):
        with patch.object(gs,'_read_objects', wraps=gs._read_objects) as loaded:
            with self.assertRaisesRegex(ValueError,'Git snapshot object-count budget exceeded'):
                gs.snapshot(self.repo,self.revisions[64],max_objects=16)
            loaded.assert_not_called()

    def test_physical_aggregate_budget_guard_lesion_is_killed(self):
        import os
        import shutil
        import sys
        original=(Path(gs.__file__)).read_text('utf-8')
        anchor='if sum(sizes[oid] for oid in content_ids) > max_total_bytes:'
        self.assertEqual(original.count(anchor),1)
        with tempfile.TemporaryDirectory() as folder:
            package=Path(folder)/'cora';package.mkdir()
            (package/'__init__.py').write_text('')
            for file in ('audit.py','evidence.py'):
                shutil.copy2(Path(gs.__file__).parent/file,package/file)
            (package/'git_snapshot.py').write_text(original.replace(anchor,'if False:',1))
            code=("from pathlib import Path\n"
                  "from cora.git_snapshot import snapshot\n"
                  "repo=Path(__import__('sys').argv[1]);sha=__import__('sys').argv[2]\n"
                  "try: snapshot(repo,sha,max_total_bytes=300*1024)\n"
                  "except ValueError: pass\n"
                  "else: raise AssertionError('physical aggregate budget mutant survived')\n")
            proc=subprocess.run([sys.executable,'-c',code,str(self.repo),self.revisions[64]],
                                cwd=folder,env={**os.environ,'PYTHONPATH':folder},
                                text=True,capture_output=True,timeout=12)
            self.assertNotEqual(proc.returncode,0)
            self.assertIn('physical aggregate budget mutant survived',proc.stderr)

    def test_invalid_aggregate_limits_are_rejected_before_git_calls(self):
        for kwargs in ({'max_total_bytes':0},{'max_total_bytes':True},
                       {'max_objects':0},{'max_objects':True}):
            with self.subTest(kwargs=kwargs), patch.object(gs,'git') as call:
                with self.assertRaisesRegex(ValueError,'invalid Git snapshot aggregate bound'):
                    gs.snapshot(self.repo,self.revisions[8],**kwargs)
                call.assert_not_called()

if __name__ == '__main__': unittest.main()
