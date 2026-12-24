"""PR-08: hardening with independent Git adversarial fixtures and README mutation probes."""
from __future__ import annotations
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from verify_repository_contract import audit_contract, COMMANDS  # noqa: E402
from cora.guard import install_guard
from cora.guard_runtime import verify as guard_verify
from cora.ontology import validate_ontology


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.STDOUT).decode().strip()


class RepositoryContract(unittest.TestCase):
    def test_novice_static_readme_and_links(self):
        self.assertEqual(audit_contract(ROOT), [])
    def test_standalone_product_identity_fails_closed_on_foreign_header(self):
        """The exact local research badge is allowed; foreign prefixes are rejected."""
        readme = (ROOT / 'README.md').read_text('utf-8')
        title = '# CORA — Continuous Ontological Repository Assurance'
        badge = "![AOSP — experimental method](.github/aosp-programme.svg)\n\n"
        self.assertTrue(readme.startswith(badge + title + "\n"))
        self.assertEqual(audit_contract(ROOT), [])
        self.assertEqual(audit_contract(ROOT, readme_override=readme.removeprefix(badge)), [])
        for forged in (badge.replace("experimental method", "certified release"),
                       badge.replace(".github/aosp-programme.svg", "https://example.invalid/badge.svg"),
                       badge + badge):
            self.assertIn("full-product-name-missing", audit_contract(
                ROOT, readme_override=forged + readme.removeprefix(badge)))
        for prefix in ('[![Fake approval](https://example.invalid/badge.svg)](https://example.invalid)\n\n',
                       '<!-- programme-header:v2 -->\n',
                       '> Claimed externally authorized banner\n'):
            mutant = prefix + readme
            self.assertIn('full-product-name-missing', audit_contract(ROOT, readme_override=mutant))

    def test_single_acronym_expansion_and_nonduplicated_subtitle(self):
        readme = (ROOT / 'README.md').read_text('utf-8')
        title = '# CORA — Continuous Ontological Repository Assurance'
        self.assertEqual(readme.count(title), 1)
        self.assertNotIn('**CORA (Continuous Ontological Repository Assurance)**', readme)
        self.assertEqual(audit_contract(ROOT), [])
        missing = readme.replace(title, '# CORA — unexpanded abbreviation', 1)
        self.assertIn('first-read-acronym-expansion-missing',
                      audit_contract(ROOT, readme_override=missing))
        duplicated = readme.replace('**Engineering evidence for AI-assisted software changes.**',
                                    '**CORA (Continuous Ontological Repository Assurance)** — '
                                    '**Engineering evidence for AI-assisted software changes.**', 1)
        self.assertIn('first-read-duplicated-product-name',
                      audit_contract(ROOT, readme_override=duplicated))


    def test_epoch_beginner_diagram_and_authority_boundary(self):
        import re
        import xml.etree.ElementTree as ET
        readme = (ROOT / 'README.md').read_text('utf-8')
        guide = (ROOT / 'docs/GETTING_STARTED.md').read_text('utf-8')
        routes = (
            ('assets/cora-project-quickstart.svg','1. Create Project','https://chatgpt.com/','Create a Project','Open ChatGPT'),
            ('assets/cora-copy-prompt.svg','2. Copy prompt','docs/AGENT_ADOPTION.md#chatgpt-project-beta-adapter','Copy the prompt',"Add CORA's source ZIP"),
            ('assets/cora-connect-github.svg','3. Connect GitHub','https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt','Connect GitHub','Choose read access'),
        )
        images = {p:(ROOT / p).read_text('utf-8') for p,*_ in routes}
        def check(front, walkthrough, artwork):
            intro,begin = front.split('## First five minutes',1)
            begin = begin.split('## Path A',1)[0]
            for term in ('CORA is not a coding agent','### Product, software and repository','**Repository anatomy:**','src/cora/','tools/','tests/','research/'):
                if term not in intro:
                    raise ValueError('engineering-first')
            if '**For beginners — start here.**' not in begin or '**For beginners — start here.**' in intro:
                raise ValueError('beginner-order')
            if '**First message:**' not in begin or 'Do not write yet.' not in begin:
                raise ValueError('first-action')
            for term in ('Pro is a suggested starting environment',
                         'Settings → Plugins (or Apps) → GitHub',
                         'grant **read access** only',
                         'read-only is not permission to push or merge',
                         'they are not all installed runtime',
                         'Observer authenticity is unproved; partial evidence stays partial.'):
                if term not in front:
                    raise ValueError('beginner-boundary')
            for term in ('not a current UI screenshot',
                         'Copy only the canonical prompt text fence',
                         'same CORA revision',
                         'The standard GitHub connection is read-only.',
                         'approved runner for writes and tests'):
                if term not in walkthrough:
                    raise ValueError('guide-boundary')
            if re.search(r'(?i)Pro guarantees (?:write access|a runner)|GitHub read access authorizes writes|a green CI approves release', front+walkthrough):
                raise ValueError('false-authority')
            if set(artwork) != {row[0] for row in routes}:
                raise ValueError('missing-artwork')
            for p,alt,destination,title,description in routes:
                link = f'[![{alt}]({p})]({destination})'
                if begin.count(link) != 1 or f']({destination})' not in begin.replace(link,''):
                    raise ValueError('cta-destination-or-text-fallback')
                root = ET.fromstring(artwork[p])
                tags = {node.tag.rsplit('}',1)[-1] for node in root.iter()}
                if not tags <= {'svg','title','desc','rect','g','text','path','circle'}:
                    raise ValueError('nonstatic-svg')
                if any(key.rsplit('}',1)[-1].lower().startswith('on') or
                       key.rsplit('}',1)[-1].lower() in {'href','src','style'}
                       for node in root.iter() for key in node.attrib):
                    raise ValueError('svg-external-or-script')
                labels = ' '.join(root.itertext())
                if title not in labels or description not in labels or 'not a live screenshot' not in labels:
                    raise ValueError('visual-boundary')
        check(readme, guide, images)
        first,second,third = (row[0] for row in routes)
        cases = [
            (readme.replace('**For beginners — start here.**','For experts only'), guide, images),
            (readme.replace(first,'missing.svg'),guide,images),
            (readme.replace('grant **read access** only','grant full permissions'),guide,images),
            (readme.replace('Do not write yet.','Commit now.'),guide,images),
            (readme.replace('they are not all installed runtime','all checks are runtime'),guide,images),
            (readme.replace('Observer authenticity is unproved; partial evidence stays partial.','Observer certified.'),guide,images),
            (readme+'\nPro guarantees a runner.\n',guide,images),
            (readme,guide+'\nGitHub read access authorizes writes.\n',images),
            (readme,guide.replace('same CORA revision','any revision'),images),
            (readme,guide,dict(images,**{third:images[third].replace('Choose read access','Grant writes')})),
            (readme,guide,dict(images,**{first:images[first].replace('</svg>','<script>bad</script></svg>')})),
            (readme,guide,dict(images,**{second:images[second].replace('<rect x="1"','<rect onclick="bad" x="1"')})),
            (readme.replace(f']({second}](docs/','](missing.svg](docs/'),guide,{first:images[first]}),
            (readme.replace('](https://chatgpt.com/)',' ](https://example.invalid/)',1),guide,images),
        ]
        for n,args in enumerate(cases):
            with self.subTest(case=n), self.assertRaises(ValueError):
                check(*args)
        check(readme, guide+'\n', {k:v+'\n' for k,v in images.items()})

    def test_readme_missing_limit_is_detected(self):
        doc = (ROOT / 'README.md').read_text('utf-8')
        changed = doc.replace('## Operating boundaries', '## Undocumented')
        self.assertTrue(any('missing-section:' in x for x in audit_contract(ROOT, readme_override=changed)))
    def test_readme_missing_first_read_identity_is_detected(self):
        doc = (ROOT / 'README.md').read_text('utf-8')
        changed = doc.replace('**Product — CORA**', '**Capability — CORA**').replace('**Product**', '**Capability**')
        # Mutate all product-identity terms in first screen to falsify the first-read contract.
        lines=changed.splitlines()
        changed='\n'.join(s.replace('product', 'capability').replace('Product', 'Capability') for s in lines[:38] )+'\n'+'\n'.join(lines[38:])
        self.assertIn('first-read-missing:product', audit_contract(ROOT, readme_override=changed))

    def test_cto_positioning_source_contract(self):
        from verify_repository_contract import audit_product_positioning
        readme = (ROOT / 'README.md').read_text('utf-8')
        self.assertEqual(audit_product_positioning(ROOT, readme), [])

    def test_cto_falsification_11_realistic_false_promotions(self):
        from verify_repository_contract import audit_product_positioning
        readme = (ROOT / 'README.md').read_text('utf-8')
        start = readme.index('**CTO evaluation snapshot')
        end = readme.index('**71 declared CLI commands**', start)
        prefix, panel, suffix = readme[:start], readme[start:end], readme[end:]
        hostile = (
            ('actor', '**Who / what?**', '**Who / what? UNKNOWN**'),
            ('method', '**CORA-METHOD**', '**AUTONOMOUS-AGENT**'),
            ('engine', '**CORA-ENGINE**', '**AGENT-WRITER**'),
            ('oracle', 'falsifiable DoD', 'unqualified judgement'),
            ('scope', 'partial Python AST', 'complete Python semantics'),
            ('pilot', '**Teddy Node**', '**Universal Node**'),
            ('package', 'cora-audit 1.0.0a5', 'cora-audit 2.0.0'),
            ('sbom', 'GENERATION_IN_CANDIDATE_CI', 'GENERATED_AND_CERTIFIED'),
            ('sca', '**SCA/CVE: SCAN_CI_BUILD_TOOLS_ONLY**', '**SCA/CVE: CERTIFIED**'),
            ('signing', 'SLSA provenance: NOT_ATTESTED', 'SLSA provenance: CERTIFIED'),
            ('approval', 'release: BLOCKED_EXTERNAL', 'release: APPROVED'),
        )
        for label, old, new in hostile:
            with self.subTest(label=label):
                self.assertIn(old, panel)
                mutant = prefix + panel.replace(old, new, 1) + suffix
                self.assertTrue(audit_product_positioning(ROOT, mutant))
        cosmetic = prefix + panel.replace(
            '| Decision question | Current answer |',
            '| Decision question | Current source-scoped answer |', 1
        ) + suffix
        self.assertEqual(audit_product_positioning(ROOT, cosmetic), [])


    def test_pr57_assurance_level_false_promotion_is_falsified_at_front_door(self):
        from verify_repository_contract import audit_product_positioning
        readme=(ROOT / "README.md").read_text("utf-8")
        self.assertEqual(audit_product_positioning(ROOT,readme),[])
        mutations=(
            ("**L1** = Git/source checks","**L1** = certified product"),
            ("**L2** = bounded product experiments","**L2** = universal production proof"),
            ("**L3** = optional external assurance","**L3** = mandatory for any use"),
            ("L1/L2 may be useful without L3","L1/L2 prohibited without L3"),
            ("cannot approve a release","automatically approves a release"),
        )
        for original,forgery in mutations:
            with self.subTest(original=original):
                self.assertIn(original,readme)
                changed=readme.replace(original,forgery,1)
                self.assertTrue(any("positioning-missing:assurance-levels" in x
                                    for x in audit_product_positioning(ROOT,changed)))

    def test_cto_cross_source_mutants_fail_closed(self):
        import shutil
        from verify_repository_contract import audit_product_positioning
        paths = (
            'README.md', 'pyproject.toml', 'cora.ontology.json',
            '.cora/assurance/capability-atlas.json', 'LICENSE',
            'src/cora/cli.py', 'src/cora/native_gold.py',
            'docs/ARCHITECTURE.md', 'docs/INDEX.md', 'docs/RELEASE.md',
            'SECURITY.md', '.github/workflows/ci-release-candidate.yml',
        )
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for rel in paths:
                dest = root / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, dest)
            readme = (root / 'README.md').read_text('utf-8')
            self.assertEqual(audit_product_positioning(root, readme), [])
            cases = (
                ('package', 'pyproject.toml', 'version = "1.0.0a5"',
                 'version = "9.9.9"', 'positioning-package-license-drift'),
                ('licence-grant', 'LICENSE', 'in the Software without restriction',
                 'in the Software only for personal use', 'positioning-package-license-drift'),
                ('license-notice', 'pyproject.toml', 'license-files = ["LICENSE"]',
                 'license-files = []', 'positioning-package-license-drift'),
                ('pilot', 'src/cora/native_gold.py', '"Luke883i/teddy"',
                 '"Luke883i/unknown"', 'positioning-native-runtime-allowlist-drift'),
                ('build', '.github/workflows/ci-release-candidate.yml',
                 'sha256sum dist/', 'NO_SHA256 dist/', 'positioning-build-sbom-truth-drift'),
                ('supply-chain', 'docs/RELEASE.md', 'CONFIGURED_IN_PR55_CANDIDATE_CI',
                 'SBOM_CERTIFIED', 'positioning-security-release-truth-drift'),
                ('scanner-gate', '.github/workflows/ci-release-candidate.yml',
                 'pip-audit==2.10.1', 'pip-audit==0.0.0',
                 'positioning-build-sbom-truth-drift'),
                ('navigation', 'docs/ARCHITECTURE.md', 'CORA-METHOD',
                 'UNKNOWN-METHOD', 'positioning-architecture-navigation-drift'),
            )
            for label, rel, before, after, expected in cases:
                with self.subTest(label=label):
                    original = (root / rel).read_text('utf-8')
                    self.assertIn(before, original)
                    (root / rel).write_text(original.replace(before, after, 1),
                                            encoding='utf-8')
                    errors = audit_product_positioning(root, readme)
                    self.assertIn(expected, errors)
                    (root / rel).write_text(original, encoding='utf-8')

    def test_committed_self_ontology_is_valid(self):
        self.assertTrue(validate_ontology(json.loads((ROOT / 'cora.ontology.json').read_text('utf-8'))))
    def test_all_commands_accounted_for(self):
        self.assertEqual(len(COMMANDS), len(set(COMMANDS)))
        self.assertGreaterEqual(len(COMMANDS), 27)  # PR-08 compatibility floor; exact names checked by audit_contract


class IndependentGitGuardHardening(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.repo=Path(self.temp.name)
        git(self.repo, 'init', '-q')
        git(self.repo, 'config', 'user.name', 'Fixture')
        git(self.repo, 'config', 'user.email', 'fixture@invalid.example')
        (self.repo/'apps/a').mkdir(parents=True)
        (self.repo/'apps/a/main.py').write_text('x=1\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'initial')
        self.before_install=git(self.repo, 'rev-parse', 'HEAD')
        install_guard(self.repo, ['a=apps/a=apps.a'])
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'install guard')
        self.after_install=git(self.repo, 'rev-parse', 'HEAD')
    def tearDown(self):
        self.temp.cleanup()
    def test_bootstrap_is_not_self_authorizing(self):
        result=guard_verify(self.repo, self.before_install)
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('guard_bootstrap_requires_independent_review', {v['kind'] for v in result['violations']})
    def test_mutated_guard_old_base_still_blocks(self):
        p=self.repo/'.cora/verify.py'
        p.write_text(p.read_text() + '\n# untrusted bypass\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'mutate guard')
        result=guard_verify(self.repo, self.before_install)
        kinds={v['kind'] for v in result['violations']}
        self.assertEqual(result['status'], 'BLOCKED')
        self.assertIn('guard_or_workflow_changed', kinds)
        self.assertIn('guard_bootstrap_requires_independent_review', kinds)
    def test_mutated_guard_installed_base_still_blocks(self):
        p=self.repo/'.cora/verify.py'
        p.write_text(p.read_text() + '\n# changed\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'change guard')
        r=guard_verify(self.repo, self.after_install)
        self.assertEqual(r['status'], 'BLOCKED')
    def test_normal_postinstallation_source_change_passes(self):
        (self.repo/'apps/a/main.py').write_text('x=2\n')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'ordinary edit')
        self.assertEqual(guard_verify(self.repo, self.after_install)['status'], 'PASS_SCOPED')
    def test_modified_bootstrap_policy_fails(self):
        p=self.repo/'.cora/policy.json'
        p.write_text(p.read_text().replace('"exceptions": []', '"exceptions": ["bypass"]'))
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-qm', 'forged policy')
        with self.assertRaises(ValueError):
            guard_verify(self.repo, self.before_install)


if __name__ == '__main__':
    unittest.main()
