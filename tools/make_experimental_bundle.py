"""Create an unpublished review or exact-HEAD alpha distribution bundle.

This is not a signed release or a supplier provenance attestation.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import tomllib
from pathlib import Path
import zipfile
import tempfile

FIXED = (1980,1,1,0,0,0)


# Preserve the legacy review-only format for existing callers. The CI candidate
# mode uses the same packer and replays the existing verification owners.
CANDIDATE_DOCS = ('README.md', 'LICENSE', 'SECURITY.md', 'docs/RELEASE.md')
CANDIDATE_EVIDENCE = (
    'SHA256SUMS', 'candidate-receipt.json', 'release-verification.json',
    'external-validation.json', 'release-source.json', 'RELEASE_NOTES_REVIEW.txt',
    'cora.cdx.json', 'cora-cdx-validation.json', 'cora-unsigned-build.json',
    'cora-scoped-sca.json', 'pip-audit-raw.json', 'build-tool-pins.json',
    'build-tool-scannable.txt', 'supply-chain-source.json', 'stress-a.json',
)


def _input(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError('candidate input missing, linked or oversized: ' + path.name)
    return path.read_bytes()


def _candidate(source: Path, dist: Path, wheel: Path, sdist: Path,
               version: str, commit: str) -> tuple[dict, dict]:
    try:
        from tools import release_verify as rv
        from tools.verify_release_readiness import candidate_receipt, inspect_source
    except ModuleNotFoundError as exc:
        if exc.name != 'tools':
            raise
        import release_verify as rv
        from verify_release_readiness import candidate_receipt, inspect_source

    # Verify a private snapshot, then archive those same bytes. Reject
    # inconsistent inputs; matching digests cannot authenticate a CI run.
    names = (wheel.name, sdist.name, *CANDIDATE_EVIDENCE)
    entries = {'dist/' + name: _input(dist / name) for name in names}
    for name in CANDIDATE_DOCS:
        entries[name] = _input(source / name)
    replay = {name: _input(dist / name) for name in ('supply-chain-replay.json', 'stress-b.json')}
    if sum(map(len, entries.values())) + sum(map(len, replay.values())) > 64 * 1024 * 1024:
        raise ValueError('candidate input budget exceeded')
    with tempfile.TemporaryDirectory(prefix='cora-pack-') as td:
        d = Path(td)
        for name in names:
            (d / name).write_bytes(entries['dist/' + name])
        def read(name):
            return json.loads((d / name).read_bytes())
        actual = candidate_receipt(source, commit, d / wheel.name, d / sdist.name,
                                   d / 'release-verification.json', d / 'external-validation.json')
        if read('candidate-receipt.json') != actual:
            raise ValueError('candidate receipt does not match exact source and distributions')
        readiness = inspect_source(source)
        if readiness['source_status'] != 'PASS_SCOPED' or read('release-source.json') != readiness:
            raise ValueError('source readiness receipt differs or is blocked')
        checksums = ''.join(f'{actual["artifact_sha256"][name]}  dist/{name}\n'
                            for name in (wheel.name, sdist.name)).encode()
        if (d / 'SHA256SUMS').read_bytes() != checksums:
            raise ValueError('distribution checksums differ')
        pins = rv.read_build_pins(d / 'build-tool-pins.json')
        if (d / 'build-tool-scannable.txt').read_text('utf-8') != ''.join(
                f'{name}=={pins[name]}\n' for name in ('setuptools', 'wheel')):
            raise ValueError('scanner input differs from build pins')
        # Reuse the canonical replay, including actual artifact, SBOM, SCA,
        # unsigned provenance and review-note checks. No independent authority.
        try:
            rv.main(['--source', str(source), '--wheel', str(d / wheel.name),
                     '--sdist', str(d / sdist.name), '--git-commit', commit,
                     '--review-note', str(d / 'RELEASE_NOTES_REVIEW.txt'),
                     '--build-pins', str(d / 'build-tool-pins.json'),
                     '--verify-sbom', str(d / 'cora.cdx.json'),
                     '--verify-provenance', str(d / 'cora-unsigned-build.json'),
                     '--sca-raw', str(d / 'pip-audit-raw.json'),
                     '--sca-exit', str(read('cora-scoped-sca.json')['scanner_exit']),
                     '--verify-sca', str(d / 'cora-scoped-sca.json'),
                     '--output', str(d / 'replayed.json')])
        except SystemExit as exc:
            raise ValueError("canonical supply-chain replay failed") from exc
        if (read('supply-chain-source.json') != read('replayed.json') or
                entries['dist/supply-chain-source.json'] != replay['supply-chain-replay.json']):
            raise ValueError('supply chain report or replay differs')
        schema = read('cora-cdx-validation.json')
        if schema != {
            'schema': 'cora-pr55-cyclonedx-schema-validation/1',
            'bom_sha256': rv.sha(entries['dist/cora.cdx.json']),
            'validator_package': 'cyclonedx-python-lib', 'validator_version': '11.12.0',
            'cyclonedx_spec': '1.6', 'status': 'PASS_SCHEMA_VALIDATION_ONLY',
            'negative_schema_mutants_rejected': 3, 'external_review': 'BLOCKED_EXTERNAL',
            'authorization': 'NONE',
        }:
            raise ValueError('schema receipt does not bind original SBOM')
        stress = read('stress-a.json')
        if (entries['dist/stress-a.json'] != replay['stress-b.json'] or
                any(stress.get(k) != v for k, v in {
                    'schema': 'cora-pr07-release-stress/1', 'seed': 883, 'cases': 1000000,
                    'distinct_risk_vectors': 1000000, 'families': 24, 'mismatches': 0,
                    'stream_sha256': '7038de9caeb53ac2449c5259319aa29e3d82938fdc3d2184d924fe29b0d982a8',
                }.items())):
            raise ValueError('finite release stress receipt differs')
    # Detect source documentation drift during generation as well.
    if any(_input(source / name) != entries[name] for name in CANDIDATE_DOCS):
        raise ValueError('candidate documentation changed during generation')
    report = {'schema': 'cora-alpha-distribution-bundle/1',
              'status': 'UNPUBLISHED_REVIEW_ONLY', 'package_version': version,
              'source_commit': commit, 'source_tree': actual['source_tree'],
              'external_gate': 'BLOCKED_EXTERNAL', 'authorization': 'NONE',
              'publication_authorized': False, 'signed_provenance': 'NOT_ATTESTED',
              'scope': 'same-input byte replay; supplied scoped evidence, not CI identity or independent approval',
              'distribution_forms': [wheel.name, sdist.name],
              'identical_replays_omitted': ['supply-chain-replay.json', 'stress-b.json']}
    return entries, report


def bundle(source: Path, dist: Path, output: Path, *, candidate_sha: str | None = None) -> dict:
    source=source.resolve(strict=True)
    dist=dist.resolve(strict=True)
    files = [source/'README.md',source/'GOVERNANCE.md',source/'docs/DOD_V1_EXPERIMENTAL.md',
             source/'docs/ARTIFACT_SEMANTICS.md',source/'cora.ontology.json',
             source/'cora.artifact-roles.json',source/'docs/verification/V1_EXPERIMENTAL_SATURATION.json']
    project=tomllib.loads((source/'pyproject.toml').read_text(encoding='utf-8'))['project']
    version=project['version']
    if project.get('name')!='cora-audit' or not isinstance(version,str) or not re.fullmatch(r'1\.[0-9]+\.[0-9]+a[1-9][0-9]*',version):
        raise ValueError('v1.experimental requires a declared CORA alpha package identity')
    wheel=sorted(dist.glob(f'cora_audit-{version}-py3-none-any.whl'))
    sdist=sorted(dist.glob(f'cora_audit-{version}.tar.gz'))
    if len(wheel)!=1 or len(sdist)!=1:raise ValueError('wheel/sdist do not match the canonical CORA prerelease')
    if candidate_sha is not None:
        if output.name != f'CORA-v{version}.zip' or output.is_symlink():
            raise ValueError('candidate output must use canonical versioned ZIP name')
        entries, report = _candidate(source, dist, wheel[0], sdist[0], version, candidate_sha)
    else:
        if output.name == f'CORA-v{version}.zip':
            raise ValueError('canonical distribution filename requires exact-HEAD candidate mode')
        files.extend(wheel+sdist)
        entries = {}
        for f in files:
            arc=('dist/'+f.name) if f.parent==dist else f.relative_to(source).as_posix()
            if arc in entries:raise ValueError('bundle collision')
            entries[arc]=_input(f)
        report={'schema':'cora-v1-experimental-review-bundle/1','status':'UNPUBLISHED_REVIEW_ONLY',
                'package_version':version,'scope':'same-source and toolchain; no signed provenance or stable release'}
    report['files'] = {p:hashlib.sha256(raw).hexdigest() for p,raw in sorted(entries.items())}
    entries['MANIFEST.sha256.json']=json.dumps(report,sort_keys=True,indent=2).encode()+b'\n'
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.cora-pack-', dir=output.parent) as td:
        temporary = Path(td) / output.name
        with zipfile.ZipFile(temporary,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for path,raw in sorted(entries.items()):
                info=zipfile.ZipInfo(path,FIXED)
                info.compress_type=zipfile.ZIP_DEFLATED
                info.external_attr=(0o100644<<16)
                z.writestr(info,raw)
        temporary.replace(output)
    return {'path':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
            'file_count':len(entries),'status':'REVIEW_ONLY_NOT_RELEASE'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('.'));p.add_argument('--dist',type=Path,default=Path('dist'))
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--candidate-sha', help='Exact Git HEAD; require complete CI candidate evidence')
    a=p.parse_args();print(json.dumps(bundle(a.source,a.dist,a.output,candidate_sha=a.candidate_sha),sort_keys=True))
if __name__=='__main__':main()
