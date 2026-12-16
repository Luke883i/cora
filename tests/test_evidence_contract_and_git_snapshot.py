import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from cora.git_snapshot import snapshot
from cora.evidence import make_record, make_ledger, validate_record, validate_ledger
from cora.mutation_evidence import stress_evidence, FAMILIES, seeded_case


def g(repo, *args):
    return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.STDOUT).decode().strip()


class EvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.commit='a'*40
        self.record=make_record(commit=self.commit,path='src/a.py',git_oid='b'*40,mode='100644',size=3,sha256='c'*64,status='observed_git_blob')
    def test_valid_record(self):
        self.assertTrue(validate_record(self.record))
    def test_tampered_hash(self):
        r=copy.deepcopy(self.record);r['sha256']='d'*64
        with self.assertRaises(ValueError):validate_record(r)
    def test_unknown_cannot_claim_runtime(self):
        r=copy.deepcopy(self.record);r['status']='runtime_verified'
        with self.assertRaises(ValueError):validate_record(r)
    def test_cross_commit(self):
        r=copy.deepcopy(self.record);r['commit']='d'*40
        r['digest']='e'*64
        with self.assertRaises(ValueError):make_ledger(self.commit,[r])
    def test_ledger_reorder(self):
        other=make_record(commit=self.commit,path='src/z.py',git_oid='b'*40,mode='100644',size=0,sha256='c'*64,status='observed_git_blob')
        l=make_ledger(self.commit,[other,self.record]);self.assertTrue(validate_ledger(l))
        l['records'].reverse()
        with self.assertRaises(ValueError):validate_ledger(l)
    def test_all_preseeded_oracles(self):
        for name,expected in FAMILIES:
            model,ledger=seeded_case(name,883)
            try:(validate_ledger if ledger else validate_record)(model);got=True
            except ValueError:got=False
            self.assertEqual(got,expected,name)
    def test_preseeded_replay(self):
        a=stress_evidence(seed=883,cases=1000)
        self.assertEqual(a,stress_evidence(seed=883,cases=1000))
        self.assertEqual(a['mismatches'],0)


class GitSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.repo=Path(self.t.name)
        g(self.repo,'init','-q')
        g(self.repo,'config','user.name','Cora Fixture')
        g(self.repo,'config','user.email','fixture@invalid.example')
        (self.repo/'live.py').write_text('print("original")\n')
        g(self.repo,'add','live.py');g(self.repo,'commit','-qm','baseline')
        self.commit=g(self.repo,'rev-parse','HEAD')
    def tearDown(self):self.t.cleanup()
    def test_purpose_snapshot_inventory_matches_native_git(self):
        # Same bytes at distinct paths must not be collapsed; schema and digest
        # validity alone cannot establish completeness of the inventory.
        (self.repo/'copy.py').write_bytes((self.repo/'live.py').read_bytes())
        g(self.repo,'add','copy.py');g(self.repo,'commit','-qm','duplicate blob distinct path')
        sha=g(self.repo,'rev-parse','HEAD')
        ledger=snapshot(self.repo,sha)
        self.assertTrue(validate_ledger(ledger))
        raw=subprocess.check_output(['git','-C',str(self.repo),'ls-tree','-rz','--full-tree',sha])
        native={}
        for row in raw.split(b'\0'):
            if row:
                header,path=row.split(b'\t',1)
                mode,kind,oid=header.decode().split()
                native[path.decode()]=(mode,oid)
        self.assertEqual(ledger['schema'],'cora-ledger/1')
        self.assertEqual(ledger['commit'],sha)
        self.assertEqual({r['path']:(r['mode'],r['git_oid']) for r in ledger['records']},native)

    def test_stable_against_uncommitted_changes(self):
        a=snapshot(self.repo,self.commit)
        (self.repo/'live.py').write_text('print("tampered")\n')
        (self.repo/'not-tracked').write_text('secret')
        self.assertEqual(a,snapshot(self.repo,'HEAD'))
        self.assertNotIn('not-tracked',{r['path'] for r in a['records']})
    def test_commit_change_produces_new_snapshot(self):
        a=snapshot(self.repo,self.commit)
        (self.repo/'live.py').write_text('print("new")\n')
        g(self.repo,'add','live.py');g(self.repo,'commit','-qm','next')
        b=snapshot(self.repo)
        self.assertNotEqual(a['ledger_digest'],b['ledger_digest'])
        self.assertTrue(validate_ledger(a));self.assertTrue(validate_ledger(b))
    def test_original_git_objects_survive_local_replacements(self):
        from cora.git_snapshot import git
        original = snapshot(self.repo, self.commit)
        oid = g(self.repo, 'rev-parse', self.commit+':live.py')
        (self.repo/'live.py').write_text('print("replaced")\n')
        g(self.repo,'add','live.py');g(self.repo,'commit','-qm','next')
        head = g(self.repo,'rev-parse','HEAD')
        replacement = g(self.repo,'rev-parse',head+':live.py')
        g(self.repo,'replace',oid,replacement)
        self.assertEqual(original,snapshot(self.repo,self.commit))
        self.assertEqual(git(self.repo,'cat-file','blob',oid),b'print("original")\n')
        g(self.repo,'replace','-d',oid)
        g(self.repo,'replace',self.commit,head)
        self.assertEqual(original,snapshot(self.repo,self.commit))

    def test_original_history_survives_local_grafts(self):
        from cora.archaeology import mine_history, verify_history
        (self.repo/'live.py').write_text('print("next")\n')
        g(self.repo,'add','live.py');g(self.repo,'commit','-qm','next')
        head = g(self.repo,'rev-parse','HEAD')
        original = mine_history(self.repo,head)
        self.assertEqual(len(original['events']),2)
        (self.repo/'.git/info/grafts').write_text(head+'\n')
        self.assertEqual(original,mine_history(self.repo,head))
        self.assertTrue(verify_history(self.repo,original))

    def test_original_git_readers_share_view_under_overlays(self):
        import os
        import shutil
        from unittest.mock import patch
        from cora import ci_repro, genealogy, gold_assurance, guard_runtime
        from cora.git_snapshot import git, original_git_env
        from tools import verify_operational_equivalence as operational
        (self.repo/'entry.mjs').write_text('import "./first.mjs";\n')
        for name in ('.cora/assurance/capability-atlas.json', '.cora/contracts/index.json'):
            path = self.repo/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_text('{}')
        g(self.repo,'add','.'); g(self.repo,'commit','-qm','original JS')
        original = g(self.repo,'rev-parse','HEAD')
        ledger = snapshot(self.repo,original)
        tree = ci_repro.git(self.repo,'rev-parse',original+'^{tree}')
        with patch.object(genealogy, 'BASE', self.commit):
            original_delta = genealogy._delta(self.repo,original)
        # The replacement contains a different object tree and a corpus marker.
        (self.repo/'live.py').write_text('print("replaced")\n')
        (self.repo/'entry.mjs').write_text('import "./second.mjs";\n')
        history = self.repo/genealogy.HISTORY
        history.parent.mkdir(parents=True,exist_ok=True); history.write_text('{}')
        g(self.repo,'add','.'); g(self.repo,'commit','-qm','replacement')
        other = g(self.repo,'rev-parse','HEAD')
        g(self.repo,'checkout','--detach',original)
        g(self.repo,'replace',original,other)
        # Also challenge ambient repository selection and shallow history override.
        graft = self.repo/'.git/info/grafts'; graft.write_text(original+'\n')
        shallow = self.repo/'artificial-shallow'; shallow.write_text(original+'\n')
        with patch.dict(os.environ, {'GIT_SHALLOW_FILE':str(shallow),
                                     'GIT_GRAFT_FILE':str(graft)}):
            self.assertEqual(snapshot(self.repo,original),ledger)
            self.assertEqual(ci_repro.git(self.repo,'rev-parse',original+'^{tree}'),tree)
            self.assertEqual(operational.git(self.repo,'rev-parse',original+'^{tree}').decode().strip(),tree)
            self.assertFalse(genealogy.corpus_available(self.repo,original))
            with patch.object(genealogy, 'BASE', self.commit):
                self.assertEqual(genealogy._delta(self.repo,original),original_delta)
            self.assertEqual(gold_assurance._git_file(self.repo,original,'live.py'),b'print("original")\n')
            self.assertEqual(guard_runtime._git(self.repo,'show',original+':live.py'),b'print("original")\n')
            self.assertEqual(guard_runtime._original_git_env(),original_git_env())
            self.assertEqual(git(self.repo,'rev-list','--count',original).strip(),b'2')
            if shutil.which('node'):
                parser = Path(__file__).resolve().parents[1]/'src/cora/portable_js_imports.mjs'
                result = subprocess.run(['node','--experimental-vm-modules',str(parser),str(self.repo),original],
                                        capture_output=True,check=True,timeout=30)
                parsed = json.loads(result.stdout)
                self.assertEqual([x['specifier'] for x in parsed['imports']],['./first.mjs'])
        with tempfile.TemporaryDirectory() as foreign:
            foreign = Path(foreign); g(foreign,'init','-q')
            with patch.dict(os.environ, {'GIT_DIR':str(foreign/'.git')}):
                self.assertEqual(snapshot(self.repo,original),ledger)
        self.assertEqual(g(self.repo,'rev-parse','refs/replace/'+original),other)

    def test_independent_native_git_oracle_reads_original_view(self):
        from tools.independent_git_oracle import expected_native_git
        expected = expected_native_git(self.repo,self.commit)
        oid = g(self.repo,'rev-parse',self.commit+':live.py')
        (self.repo/'live.py').write_text('print("replaced")\n')
        g(self.repo,'add','live.py'); g(self.repo,'commit','-qm','replacement')
        replacement = g(self.repo,'rev-parse','HEAD:live.py')
        g(self.repo,'replace',oid,replacement)
        self.assertEqual(expected_native_git(self.repo,self.commit),expected)

    def test_documentation_source_oracle_reads_original_view(self):
        from unittest.mock import patch
        from tools import verify_claim_evidence as proof
        oid = g(self.repo,'rev-parse',self.commit+':live.py')
        (self.repo/'live.py').write_text('print("replaced")\n')
        g(self.repo,'add','live.py'); g(self.repo,'commit','-qm','replacement')
        replacement = g(self.repo,'rev-parse','HEAD:live.py')
        g(self.repo,'replace',oid,replacement)
        with patch.object(proof,'BASELINE',self.commit), patch.object(proof,'DOCUMENT_BASELINE',self.commit):
            store = proof.SourceStore(self.repo,self.commit)
            store.read({'live.py'})
            self.assertEqual(store.bytes_by_path['live.py'],b'print("original")\n')

    def test_batch_object_bytes_must_match_native_oid(self):
        import stat
        import zlib
        from unittest.mock import patch
        from cora import git_snapshot as source
        from tools import verify_claim_evidence as proof
        oid = g(self.repo,'rev-parse',self.commit+':live.py')
        object_file = self.repo/'.git/objects'/oid[:2]/oid[2:]
        original = object_file.read_bytes()
        original_mode = stat.S_IMODE(object_file.stat().st_mode)
        original_ledger = snapshot(self.repo,self.commit)
        content = b'print("original")\n'
        payload = b'print("alteredd")\n'
        self.assertEqual(len(content),len(payload))
        header = f'{oid} blob {len(content)}\n'.encode('ascii')
        good_frame = header+content+b'\n'
        bad_frame = header+payload+b'\n'

        def probe(mode):
            return subprocess.run(['git','-C',str(self.repo),'cat-file',mode],
                                  input=(oid+'\n').encode('ascii'),
                                  capture_output=True,timeout=30,check=False)

        # First isolate CORA's own digest oracle from Git-version-dependent
        # refusal of corrupt loose objects. Only the returned batch bytes change;
        # the genuine tree, size, type and requested OID remain independent.
        clean = probe('--batch')
        self.assertEqual(clean.returncode,0,clean.stderr)
        self.assertEqual(clean.stdout,good_frame)
        read_batch = source._batch
        def corrupt_batch(repo, mode, ids, limit):
            raw = read_batch(repo,mode,ids,limit)
            if mode == '--batch':
                self.assertEqual(raw,good_frame)
                return bad_frame
            return raw
        with patch.object(source,'_batch',side_effect=corrupt_batch):
            with self.assertRaisesRegex(ValueError,'content does not match object identity'):
                snapshot(self.repo,self.commit)
        with patch.object(proof,'BASELINE',self.commit), patch.object(proof,'DOCUMENT_BASELINE',self.commit):
            store = proof.SourceStore(self.repo,self.commit)
            store.read({'live.py'})
            self.assertEqual(store.bytes_by_path['live.py'],content)
            with patch.object(store,'run',return_value=bad_frame) as read:
                with self.assertRaisesRegex(ValueError,'evidence-blob-identity-mismatch'):
                    store.read({'live.py'})
                read.assert_called_once_with('cat-file','--batch',input_data=(oid+'\n').encode('ascii'))

        # Then retain the real physical mutation. A native Git refusal is also
        # a fail-closed outcome, but must be observed independently, not inferred
        # from a broad exception or counted as proof of CORA's hash guard.
        missing = (oid+' missing\n').encode('ascii')
        clean_size = probe('--batch-check')
        self.assertEqual(clean_size.returncode,0,clean_size.stderr)
        self.assertEqual(clean_size.stdout,header)
        # Git creates loose objects read-only (normally 0444). Replace the
        # fixture path, not its protected contents; never require root or
        # modify the original inode/mode. Both paths are on this fixture FS.
        with tempfile.TemporaryDirectory(dir=self.repo) as td:
            saved = Path(td)/'original-object'
            corrupted = Path(td)/'corrupted-object'
            raw = b'blob '+str(len(payload)).encode()+b'\0'+payload
            corrupted.write_bytes(zlib.compress(raw))
            corrupted.chmod(original_mode)
            object_file.replace(saved)
            try:
                corrupted.replace(object_file)
                self.assertEqual(zlib.decompress(object_file.read_bytes()),raw)
                self.assertEqual(stat.S_IMODE(object_file.stat().st_mode),original_mode)
                size = probe('--batch-check')
                data = probe('--batch')
                if size.returncode:
                    self.assertTrue(size.stderr)
                    snapshot_error = 'Git batch failed:'
                elif size.stdout == missing:
                    snapshot_error = 'Git object type or identity mismatch'
                else:
                    self.assertEqual(size.stdout,header)
                    snapshot_error = None
                if data.returncode:
                    self.assertTrue(data.stderr)
                    data_error = 'Git batch failed:'
                    proof_error = 'git-source-unavailable:cat-file --batch'
                elif data.stdout == missing:
                    data_error = 'Git batch identity/type mismatch'
                    proof_error = 'incorrect-batch-object'
                else:
                    self.assertEqual(data.stdout,bad_frame)
                    data_error = 'content does not match object identity'
                    proof_error = 'evidence-blob-identity-mismatch'
                with self.assertRaisesRegex(ValueError,snapshot_error or data_error):
                    snapshot(self.repo,self.commit)
                with patch.object(proof,'BASELINE',self.commit), patch.object(proof,'DOCUMENT_BASELINE',self.commit):
                    store = proof.SourceStore(self.repo,self.commit)
                    with self.assertRaisesRegex(ValueError,proof_error):
                        store.read({'live.py'})
            finally:
                saved.replace(object_file)
        self.assertEqual(object_file.read_bytes(),original)
        self.assertEqual(stat.S_IMODE(object_file.stat().st_mode),original_mode)
        self.assertEqual(snapshot(self.repo,self.commit),original_ledger)
        self.assertTrue(validate_ledger(original_ledger))

    def test_symlink_is_not_followed(self):
        (self.repo/'pointer').symlink_to('/etc/passwd')
        g(self.repo,'add','pointer');g(self.repo,'commit','-qm','symlink')
        a=snapshot(self.repo)
        s=[r for r in a['records'] if r['path']=='pointer'][0]
        self.assertEqual(s['status'],'symlink_unresolved');self.assertIsNone(s['sha256'])
    def test_lfs_pointer_unknown(self):
        (self.repo/'large.bin').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+'a'*64+'\nsize 409600\n')
        g(self.repo,'add','large.bin');g(self.repo,'commit','-qm','lfs')
        a=snapshot(self.repo)
        self.assertEqual(next(r['status'] for r in a['records'] if r['path']=='large.bin'),'lfs_pointer_unresolved')
    def test_size_bound_unknown(self):
        (self.repo/'file.txt').write_text('abcdefghij')
        g(self.repo,'add','file.txt');g(self.repo,'commit','-qm','size')
        a=snapshot(self.repo,max_blob=4)
        self.assertEqual(next(r['status'] for r in a['records'] if r['path']=='file.txt'),'blob_too_large')
    def test_revalidate_detects_forged_digest(self):
        a=snapshot(self.repo)
        a['records'][0]['path']='another.py'
        with self.assertRaises(ValueError):validate_ledger(a)

if __name__=='__main__':unittest.main()
