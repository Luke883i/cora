"""Review bundle must follow canonical prerelease metadata, not a hardcoded name."""
from __future__ import annotations
import json
import tempfile
import hashlib
import shutil
import subprocess
import sys
import zipfile
import unittest
from pathlib import Path
from tools.make_experimental_bundle import bundle

class BundleVersionTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.base=Path(self.temp.name)
        self.source=self.base/'source';self.source.mkdir()
        self.dist=self.base/'dist';self.dist.mkdir()
        for rel in ('README.md','GOVERNANCE.md','docs/DOD_V1_EXPERIMENTAL.md',
            'docs/ARTIFACT_SEMANTICS.md','cora.ontology.json',
            'cora.artifact-roles.json','docs/verification/V1_EXPERIMENTAL_SATURATION.json'):
            target=self.source/rel;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text('review input\n')
        (self.source/'pyproject.toml').write_text('[project]\nname="cora-audit"\nversion="1.0.0a2"\n')
        (self.dist/'cora_audit-1.0.0a2-py3-none-any.whl').write_bytes(b'fixture wheel')
        (self.dist/'cora_audit-1.0.0a2.tar.gz').write_bytes(b'fixture sdist')
    def tearDown(self):self.temp.cleanup()
    def test_uses_current_source_version(self):
        report=bundle(self.source,self.dist,self.base/'bundle.zip')
        import zipfile
        with zipfile.ZipFile(self.base/'bundle.zip') as z:
            receipt=json.loads(z.read('MANIFEST.sha256.json'))
        self.assertEqual(report['status'],'REVIEW_ONLY_NOT_RELEASE')
        self.assertEqual(receipt['package_version'],'1.0.0a2')
        self.assertIn('dist/cora_audit-1.0.0a2.tar.gz',receipt['files'])
    def test_rejects_stale_version_artifacts(self):
        (self.dist/'cora_audit-1.0.0a2-py3-none-any.whl').rename(self.dist/'cora_audit-1.0.0a1-py3-none-any.whl')
        with self.assertRaises(ValueError):bundle(self.source,self.dist,self.base/'bundle.zip')
    def test_review_only_cannot_use_distribution_filename(self):
        with self.assertRaises(ValueError):
            bundle(self.source, self.dist, self.base/'CORA-v1.0.0a2.zip')

    def test_rejects_stable_release(self):
        (self.source/'pyproject.toml').write_text('[project]\nname="cora-audit"\nversion="1.0.0"\n')
        with self.assertRaises(ValueError):bundle(self.source,self.dist,self.base/'bundle.zip')

class UnifiedCandidateBundleTest(unittest.TestCase):
    """Real built binaries and Git; scanner/schema/install reports are fixtures here.

    The CI job independently performs the actual installation, scan and schema
    steps before invoking the same candidate packer. This test never attests them.
    """
    @classmethod
    def setUpClass(cls):
        from tools import release_verify as rv
        from tools.verify_release_readiness import candidate_receipt, inspect_source
        from tools.release_stress import stress
        cls.root = Path(__file__).resolve().parents[1]
        if not (cls.root / '.git').exists():
            raise unittest.SkipTest('exact Git checkout required')
        cls.commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=cls.root, text=True).strip()
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.dist = Path(cls.temp.name) / 'fixture'
        subprocess.run([sys.executable, str(cls.root / 'tools/build_candidate.py'), '--source', str(cls.root),
                        '--outdir', str(cls.dist)], check=True, capture_output=True, timeout=90)
        d = cls.dist
        wheel = next(d.glob('*.whl')); sdist = next(d.glob('*.tar.gz'))
        cls.version = rv.verify_release(wheel, sdist, cls.root)['version']
        cls.filename = f'CORA-v{cls.version}.zip'
        def put(name, value):
            (d / name).write_bytes(rv.canonical_bytes(value))
        put('release-verification.json', rv.verify_release(wheel, sdist, cls.root))
        put('external-validation.json', {'schema': 'cora-external-validation/1',
            'status': 'SCOPED_FIXTURES_PASS', 'distribution_forms': {'wheel': {}, 'sdist': {}},
            'test_fixture_not_execution': True})
        receipt = candidate_receipt(cls.root, cls.commit, wheel, sdist,
                                    d / 'release-verification.json', d / 'external-validation.json')
        put('candidate-receipt.json', receipt)
        put('release-source.json', inspect_source(cls.root))
        (d / 'SHA256SUMS').write_text(''.join(f'{receipt["artifact_sha256"][p.name]}  dist/{p.name}\n'
                                                for p in (wheel, sdist)))
        (d / 'RELEASE_NOTES_REVIEW.txt').write_text(
            f'CORA {cls.version} (alpha) — REVIEW CANDIDATE ONLY\nExact commit: {cls.commit}\n'
            'Unsigned, unpublished; not approved for release.\n'
            'Required before publish: green final main CI; real pilot and rollback.\n')
        put('build-tool-pins.json', {'schema': 'cora-build-tool-pins/1',
            'scope': 'INSTALLED_BUILD_RUNNER_VERSIONS', 'setuptools': '80.1.0', 'wheel': '0.45.1'})
        (d / 'build-tool-scannable.txt').write_text('setuptools==80.1.0\nwheel==0.45.1\n')
        put('pip-audit-raw.json', {'dependencies': [
            {'name': 'setuptools', 'version': '80.1.0', 'vulns': []},
            {'name': 'wheel', 'version': '0.45.1', 'vulns': []}]})
        rv.main(['--source', str(cls.root), '--wheel', str(wheel), '--sdist', str(sdist),
                 '--git-commit', cls.commit, '--review-note', str(d / 'RELEASE_NOTES_REVIEW.txt'),
                 '--build-pins', str(d / 'build-tool-pins.json'), '--sbom-output', str(d / 'cora.cdx.json'),
                 '--provenance-output', str(d / 'cora-unsigned-build.json'),
                 '--sca-raw', str(d / 'pip-audit-raw.json'), '--sca-exit', '0',
                 '--sca-output', str(d / 'cora-scoped-sca.json'), '--output', str(d / 'supply-chain-source.json')])
        shutil.copyfile(d / 'supply-chain-source.json', d / 'supply-chain-replay.json')
        put('cora-cdx-validation.json', {'schema': 'cora-pr55-cyclonedx-schema-validation/1',
            'bom_sha256': rv.sha((d / 'cora.cdx.json').read_bytes()), 'validator_package': 'cyclonedx-python-lib',
            'validator_version': '11.12.0', 'cyclonedx_spec': '1.6', 'status': 'PASS_SCHEMA_VALIDATION_ONLY',
            'negative_schema_mutants_rejected': 3, 'external_review': 'BLOCKED_EXTERNAL', 'authorization': 'NONE'})
        put('stress-a.json', stress())
        shutil.copyfile(d / 'stress-a.json', d / 'stress-b.json')
        cls.distributions = [wheel.name, sdist.name]

    # Independent consumer contract: intentional payload, not the producer's list.
    DOCS = {'README.md', 'LICENSE', 'SECURITY.md', 'docs/RELEASE.md'}
    EVIDENCE = ('SHA256SUMS', 'candidate-receipt.json', 'release-verification.json',
                'external-validation.json', 'release-source.json', 'RELEASE_NOTES_REVIEW.txt',
                'cora.cdx.json', 'cora-cdx-validation.json', 'cora-unsigned-build.json',
                'cora-scoped-sca.json', 'pip-audit-raw.json', 'build-tool-pins.json',
                'build-tool-scannable.txt', 'supply-chain-source.json', 'stress-a.json')

    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.inputs = self.base / 'dist'; shutil.copytree(self.dist, self.inputs)
        self.output = self.base / self.filename

    def pack(self, commit=None, output=None):
        return bundle(self.root, self.inputs, output or self.output,
                      candidate_sha=commit or self.commit)

    def test_workflow_uses_exact_candidate_and_one_versioned_upload(self):
        workflow = (self.root / '.github/workflows/ci-release-candidate.yml').read_text('utf-8')
        self.assertIn('--candidate-sha "$EXPECTED_SHA" --output "dist/CORA-v$CORA_VERSION.zip"', workflow)
        self.assertIn('cmp "dist/CORA-v$CORA_VERSION.zip" "dist-repeat/CORA-v$CORA_VERSION.zip"', workflow)
        upload = workflow.split('actions/upload-artifact@', 1)[1]
        self.assertEqual(workflow.count('actions/upload-artifact@'), 1)
        self.assertIn('path: dist/CORA-v${{ env.CORA_VERSION }}.zip\n', upload)
        self.assertNotIn('path: |', upload)

    def test_exact_allowlist_manifest_and_deterministic_zip(self):
        self.pack(); original = self.output.read_bytes()
        (self.inputs / 'unrelated-secret.txt').write_text('fixture must not be copied')
        self.pack(); self.assertEqual(self.output.read_bytes(), original)
        with zipfile.ZipFile(self.output) as z:
            manifest = json.loads(z.read('MANIFEST.sha256.json'))
            expected = self.DOCS | {'dist/' + n for n in self.distributions + list(self.EVIDENCE)}
            self.assertEqual(set(z.namelist()), expected | {'MANIFEST.sha256.json'})
            self.assertEqual(len(z.namelist()), len(set(z.namelist())))
            self.assertEqual(manifest['source_commit'], self.commit)
            self.assertEqual(manifest['package_version'], self.version)
            self.assertFalse(manifest['publication_authorized'])
            self.assertEqual(manifest['external_gate'], 'BLOCKED_EXTERNAL')
            self.assertEqual(manifest['files'], {n: hashlib.sha256(z.read(n)).hexdigest() for n in expected})
            self.assertTrue(all(z.read('dist/' + n) == (self.inputs / n).read_bytes() for n in self.distributions))

    def test_stale_sha_and_wrong_output_name(self):
        with self.assertRaises(ValueError): self.pack(commit='0' * 40)
        with self.assertRaises(ValueError): self.pack(output=self.base / 'wrong.zip')
        self.assertFalse(self.output.exists())

    def test_each_missing_input_is_refused(self):
        for name in (*self.distributions, *self.EVIDENCE, 'stress-b.json', 'supply-chain-replay.json'):
            with self.subTest(name=name):
                path = self.inputs / name; original = path.read_bytes(); path.unlink()
                try:
                    with self.assertRaises(ValueError): self.pack()
                    self.assertFalse(self.output.exists())
                finally: path.write_bytes(original)

    def test_physical_tamper_of_receipt_authority_checksum_and_replays(self):
        cases = [('candidate-receipt.json', 'publication_authorized', True),
                 ('candidate-receipt.json', 'source_commit', '0'*40),
                 ('release-source.json', 'release_authorized', True),
                 ('cora-unsigned-build.json', 'git_commit', '0'*40),
                 ('cora-cdx-validation.json', 'bom_sha256', '0'*64),
                 ('cora-scoped-sca.json', 'scanner_exit', 1),
                 ('cora.cdx.json', 'specVersion', '9.9'),
                 ('build-tool-pins.json', 'wheel', '9.9.9'),
                 ('external-validation.json', 'status', 'FORGED'),
                 ('pip-audit-raw.json', 'dependencies', []),
                 ('supply-chain-source.json', 'status', 'FORGED'),
                 ('supply-chain-replay.json', 'status', 'FORGED'),
                 ('stress-b.json', 'mismatches', 1)]
        for name, key, wrong in cases:
            with self.subTest(name=name, key=key):
                path = self.inputs / name; original = path.read_bytes()
                value = json.loads(original); value[key] = wrong
                try:
                    path.write_text(json.dumps(value))
                    with self.assertRaises(ValueError): self.pack()
                    self.assertFalse(self.output.exists())
                finally: path.write_bytes(original)
        path = self.inputs / 'SHA256SUMS'; path.write_text('0'*64 + '  dist/forged.whl\n')
        with self.assertRaises(ValueError): self.pack()
        self.assertFalse(self.output.exists())

    def test_reported_scanner_findings_remain_visible_not_approval(self):
        from tools import release_verify as rv
        d = self.inputs
        raw = json.loads((d / 'pip-audit-raw.json').read_bytes())
        raw['dependencies'][0]['vulns'] = [{'id': 'TEST-FIXTURE-ONLY'}]
        (d / 'pip-audit-raw.json').write_bytes(rv.canonical_bytes(raw))
        rv.main(['--source', str(self.root), '--wheel', str(d / self.distributions[0]),
                 '--sdist', str(d / self.distributions[1]), '--git-commit', self.commit,
                 '--review-note', str(d / 'RELEASE_NOTES_REVIEW.txt'), '--build-pins', str(d / 'build-tool-pins.json'),
                 '--verify-sbom', str(d / 'cora.cdx.json'), '--verify-provenance', str(d / 'cora-unsigned-build.json'),
                 '--sca-raw', str(d / 'pip-audit-raw.json'), '--sca-exit', '1',
                 '--sca-output', str(d / 'cora-scoped-sca.json'), '--output', str(d / 'supply-chain-source.json')])
        shutil.copyfile(d / 'supply-chain-source.json', d / 'supply-chain-replay.json')
        self.pack()
        with zipfile.ZipFile(self.output) as z:
            sca = json.loads(z.read('dist/cora-scoped-sca.json'))
            self.assertEqual(sca['status'], 'SCANNED_FINDINGS_REVIEW_REQUIRED')
            self.assertEqual(sca['vulnerabilities'][0]['id'], 'TEST-FIXTURE-ONLY')
            self.assertFalse(json.loads(z.read('MANIFEST.sha256.json'))['publication_authorized'])

    def test_binary_tamper_and_symlink_are_refused(self):
        path = self.inputs / self.distributions[0]
        original = path.read_bytes(); path.write_bytes(b'wrong wheel')
        with self.assertRaises((ValueError, zipfile.BadZipFile)): self.pack()
        path.unlink(); path.symlink_to(self.dist / path.name)
        with self.assertRaises(ValueError): self.pack()
        self.assertFalse(self.output.exists())

if __name__=='__main__':unittest.main()
