"""ADR 0028: synthetic class-boundary, KEV and staleness violations."""
import copy
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import edgepulse_harness as h
import edgepulse_supply_chain as ep
import supply_chain as sc

ON = date(2026, 10, 21)
EMPTY = dict(version=1, exceptions=[])
KEV = dict(catalogVersion='SYNTHETIC-2026-10-21', vulnerabilities=[])


class HarnessPolicy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ep.ROOT/'target')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.paths = []
        self.put('security/supply-chain-policy.json', (ep.ROOT/'security/supply-chain-policy.json').read_text(encoding='utf-8'))
        self.put('security/vulnerability-exceptions.schema.json', (ep.ROOT/'security/vulnerability-exceptions.schema.json').read_text(encoding='utf-8'))
        self.put('dev/kind/pins.json', (ep.ROOT/'dev/kind/pins.json').read_text(encoding='utf-8'))
        # Existing five-image rules remain tested independently of the owned pause.
        pins = sc.read(self.root/'dev/kind/pins.json')
        pins['kind']['node'] = 'kindest/node:v1.36.4@sha256:'+'a'*64
        self.put('dev/kind/pins.json', json.dumps(pins))
        self.put('dev/kind/up.ps1', '# SYNTHETIC harness entry point')
        self.put('.github/workflows/synthetic.yml', '''permissions: {contents: read}
jobs:
  harness:
    runs-on: ubuntu-24.04
    steps:
      - run: ./dev/kind/up.ps1
''')
        self.refs = {e['repository']+'@sha256:'+'a'*64:['dev/kind/pins.json']
                     for e in h.policy(self.root)['testHarnessImages']}

    def put(self, path, value):
        file = self.root/path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(value, encoding='utf-8')
        if path not in self.paths:
            self.paths.append(path)

    def guard(self):
        return h.check_references(self.root, self.refs, self.paths)

    def flow(self, change):
        import yaml
        path = '.github/workflows/synthetic.yml'
        value = yaml.safe_load((self.root/path).read_text(encoding='utf-8'))
        change(value['jobs']['harness'])
        self.put(path, yaml.safe_dump(value))

    def report(self, severity='High', kev=False, checks=None, target=None):
        target = target or next(iter(self.refs))
        finding = sc.finding(target, 'SYNTHETIC-package', '1.0', ['CVE-2099-12345'], severity, True, 'grype', True, ['2.0'])
        return ep.evaluate(dict(findings=[finding], inventory=dict(images=[], coverage=[])), EMPTY,
                           KEV | dict(vulnerabilities=[dict(cveID='CVE-2099-12345')] if kev else []),
                           self.root, on=ON, harness_guard=self.guard(), staleness=checks or [])

    def test_harness_in_chart_fails_even_when_inventory_misses_template(self):
        self.put('charts/synthetic/templates/job.yaml', 'image: kindest/node@sha256:'+'a'*64)
        with self.assertRaisesRegex(ValueError, 'outside harness/records'):
            self.guard()

    def test_harness_pin_file_reused_by_packaging_fails(self):
        self.put('charts/synthetic/values.yaml', 'source: dev/kind/pins.json')
        with self.assertRaisesRegex(ValueError, 'reused by packaging'):
            self.guard()

    def test_documentation_link_does_not_package_a_harness_image(self):
        self.put('charts/synthetic/README.md', '[Harness](../../dev/kind/README.md)')
        self.assertEqual(len(self.guard()['targets']), 5)

    def test_structured_shipped_reference_fails(self):
        self.refs[next(iter(self.refs))].append('charts/synthetic/values.yaml')
        with self.assertRaisesRegex(ValueError, 'in shipped input'):
            self.guard()

    def test_contents_write_fails(self):
        self.flow(lambda job:job.update(permissions={'contents':'write'}))
        with self.assertRaisesRegex(ValueError, 'only contents: read'):
            self.guard()

    def test_extra_permission_fails(self):
        self.flow(lambda job:job.update(permissions={'contents':'read', 'issues':'write'}))
        with self.assertRaisesRegex(ValueError, 'only contents: read'):
            self.guard()

    def test_repository_secret_fails(self):
        self.flow(lambda job:job.update(env={'SYNTHETIC_INPUT':'${{ secrets.SYNTHETIC_VALUE }}'}))
        with self.assertRaisesRegex(ValueError, 'cannot receive secrets'):
            self.guard()

    def test_environment_fails(self):
        self.flow(lambda job:job.update(environment='SYNTHETIC-environment'))
        with self.assertRaisesRegex(ValueError, 'cannot receive secrets'):
            self.guard()

    def workflow_image(self, permissions, env=None):
        import yaml
        path = '.github/workflows/synthetic.yml'
        value = yaml.safe_load((self.root/path).read_text(encoding='utf-8'))
        value['env'] = {'SYNTHETIC_IMAGE': 'kindest/node@sha256:'+'a'*64}
        value['jobs']['indirect-image'] = dict(
            permissions=permissions, env=env or {},
            steps=[{'run': 'docker inspect "$SYNTHETIC_IMAGE"'}])
        self.put(path, yaml.safe_dump(value))

    def test_workflow_env_image_cannot_hide_contents_write(self):
        self.workflow_image({'contents': 'write'})
        with self.assertRaisesRegex(ValueError, 'only contents: read'):
            self.guard()

    def test_workflow_env_image_cannot_hide_secret_access(self):
        self.workflow_image({'contents': 'read'}, {'SYNTHETIC_INPUT': '${{ secrets.SYNTHETIC_VALUE }}'})
        with self.assertRaisesRegex(ValueError, 'cannot receive secrets'):
            self.guard()

    def test_workflow_env_image_with_read_only_permissions_passes(self):
        self.workflow_image({'contents': 'read'})
        self.assertIn('.github/workflows/synthetic.yml:indirect-image', self.guard()['readOnlySecretlessJobs'])

    def test_indirect_script_and_reusable_workflow_callers_are_guarded(self):
        self.put('tools/synthetic.ps1', './dev/kind/up.ps1')
        self.flow(lambda job:job.update(steps=[{'run':'./tools/synthetic.ps1'}],permissions={'contents':'write'}))
        with self.assertRaisesRegex(ValueError, 'only contents: read'):
            self.guard()
        self.flow(lambda job:job.update(permissions={'contents':'read'}))
        self.put('.github/workflows/caller.yml', '''permissions: {contents: write}
jobs:
  caller:
    uses: ./.github/workflows/synthetic.yml
''')
        with self.assertRaisesRegex(ValueError, 'only contents: read'):
            self.guard()

    def test_pr57_markdown_chain_does_not_mark_release_job(self):
        # IOT-WO-08 Amendment 4: reproduce the exact prose-reference chain.
        self.put('dev/kind/README.md', '# SYNTHETIC harness documentation')
        self.put('README.md', '[Local kind](dev/kind/README.md)')
        self.put('CHANGELOG.md', 'SEC-01: add the policy and link it from README.md.')
        self.put('.github/scripts/release_check.py',
                 "from pathlib import Path\nPath('CHANGELOG.md').read_text()\n")
        self.put('.github/workflows/release.yml', '''permissions: {contents: write}
jobs:
  release:
    runs-on: ubuntu-24.04
    steps:
      - run: python .github/scripts/release_check.py check
''')
        jobs = self.guard()['readOnlySecretlessJobs']
        self.assertNotIn('.github/workflows/release.yml:release', jobs)
        self.assertIn('.github/workflows/synthetic.yml:harness', jobs)

    def test_workflow_script_harness_chain_still_requires_read_only(self):
        self.put('tools/synthetic.ps1', './dev/kind/up.ps1')
        self.put('.github/actions/synthetic/action.yml', '''name: SYNTHETIC harness caller
runs:
  using: composite
  steps:
    - run: ./tools/synthetic.ps1
      shell: pwsh
''')
        for step in ({'run':'./tools/synthetic.ps1'}, {'uses':'./.github/actions/synthetic'}):
            with self.subTest(step=step):
                self.flow(lambda job:job.update(steps=[step], permissions={'contents':'write'}))
                with self.assertRaisesRegex(ValueError, 'only contents: read: .github/workflows/synthetic.yml:harness'):
                    self.guard()
                self.flow(lambda job:job.update(permissions={'contents':'read'}))
                self.assertIn('.github/workflows/synthetic.yml:harness',
                              self.guard()['readOnlySecretlessJobs'])

    def test_direct_harness_image_job_still_requires_read_only(self):
        image = 'quay.io/cilium/cilium@sha256:'+'a'*64
        self.flow(lambda job:job.update(steps=[{'run':'docker inspect '+image}],
                                       permissions={'contents':'write'}))
        with self.assertRaisesRegex(ValueError, 'only contents: read: .github/workflows/synthetic.yml:harness'):
            self.guard()
        self.flow(lambda job:job.update(permissions={'contents':'read'}))
        self.assertIn('.github/workflows/synthetic.yml:harness',
                      self.guard()['readOnlySecretlessJobs'])

    def test_kev_in_harness_blocks(self):
        report = self.report(kev=True)
        self.assertEqual(report['status'], 'failed')
        self.assertEqual(report['findings'][0]['blockReason'], 'KEV')

    def test_fixed_high_and_critical_are_report_only_with_first_seen(self):
        for severity in ('High', 'Critical'):
            report = self.report(severity)
            self.assertEqual(report['status'], 'passed')
            value = report['findings'][0]
            self.assertEqual(value['firstSeen'], ON.isoformat())
            self.assertFalse(value['blocked'])
            self.assertIsNone(value['exception'])
            self.assertIn('ADR 0028', value['reportOnlyReason'])
            self.assertIn(ON.isoformat(), h.markdown(report))

    def test_shipped_critical_stays_strict(self):
        report = self.report('Critical', target='SYNTHETIC-shipped@sha256:'+'b'*64)
        self.assertEqual(report['status'], 'failed')
        self.assertNotIn('imageClass', report['findings'][0])

    def test_stale_harness_blocks_even_without_vulnerabilities(self):
        guard = self.guard()
        report = self.report(checks=[dict(target=guard['targets'][0],blocked=True)])
        self.assertEqual(report['status'], 'failed')
        self.assertFalse(report['findings'][0]['blocked'])

    def test_live_metadata_staleness_eligibility_and_exact_owner_reason(self):
        pins = sc.read(self.root/'dev/kind/pins.json')
        def releases(repo, memo):
            family = {'kubernetes-sigs/kind':'kind', 'cilium/cilium':'cilium', 'cloudnative-pg/cloudnative-pg':'cnpg'}[repo]
            current = pins[family]['version']
            tag = 'v'+current.rsplit('.',1)[0]+'.99'
            return [dict(tag_name=tag, published_at='2026-09-01T00:00:00Z', draft=False, prerelease=False,
                         body='kindest/node:v1.36.99@sha256:'+'b'*64)]
        with patch.object(h.watch, 'releases', side_effect=releases):
            checks = h.release_checks(self.root, self.guard()['targets'], ON)
            self.assertTrue(all(c['blocked'] for c in checks))
            policy = h.policy(self.root)
            c = checks[0]
            policy['ownerReasons'] = [dict(repository=c['target'].split('@')[0],release=c['newestEligibleRelease'],
                                          owner='amazen33', date=ON.isoformat(),reason='SYNTHETIC dated owner decision')]
            self.put('security/supply-chain-policy.json', json.dumps(policy))
            updated = h.release_checks(self.root, self.guard()['targets'], ON)
            self.assertEqual(sum(c['blocked'] for c in updated), 4)
        with patch.object(h.watch, 'releases', return_value=[]):
            with self.assertRaisesRegex(ValueError, 'no verifiable eligible'):
                h.release_checks(self.root, self.guard()['targets'], ON)

    def test_fourteen_day_cooloff_and_thirty_day_boundary(self):
        pins = sc.read(self.root/'dev/kind/pins.json')
        for published, blocked in [('2026-09-21T00:00:00Z', False), ('2026-09-20T23:59:59Z', True)]:
            def releases(repo, memo):
                family = {'kubernetes-sigs/kind':'kind', 'cilium/cilium':'cilium', 'cloudnative-pg/cloudnative-pg':'cnpg'}[repo]
                current = pins[family]['version']
                return [dict(tag_name='v'+current.rsplit('.',1)[0]+'.99', published_at=published, draft=False, prerelease=False,
                             body='kindest/node:v1.36.99@sha256:'+'b'*64),
                        dict(tag_name='v'+current.rsplit('.',1)[0]+'.100', published_at='2026-10-20T00:00:00Z', draft=False, prerelease=False,
                             body='kindest/node:v1.36.100@sha256:'+'c'*64)]
            with self.subTest(published=published), patch.object(h.watch, 'releases', side_effect=releases):
                checks = h.release_checks(self.root, self.guard()['targets'], ON)
                self.assertTrue(all(c['blocked'] == blocked for c in checks))
                self.assertTrue(all(c['newestEligibleRelease'].endswith('.99') for c in checks))

    def test_new_release_does_not_reset_older_unadopted_release_clock(self):
        pins = sc.read(self.root/'dev/kind/pins.json')
        def releases(repo, memo):
            family = {'kubernetes-sigs/kind':'kind', 'cilium/cilium':'cilium', 'cloudnative-pg/cloudnative-pg':'cnpg'}[repo]
            current = pins[family]['version']
            return [dict(tag_name='v'+current.rsplit('.',1)[0]+'.'+patch, published_at=published,
                         draft=False, prerelease=False, body='kindest/node:v1.36.'+patch+'@sha256:'+'b'*64)
                    for patch, published in [('98','2026-09-01T00:00:00Z'),('99','2026-10-01T00:00:00Z')]]
        with patch.object(h.watch, 'releases', side_effect=releases):
            checks = h.release_checks(self.root, self.guard()['targets'], ON)
        self.assertTrue(all(c['newestEligibleRelease'].endswith('.99') and c['blocked'] for c in checks))
        self.assertTrue(all(c['overdueReleases'][0]['release'].endswith('.98') for c in checks))

    def test_cilium_owner_reasons_are_exact_and_end_when_1_20_5_turns_stale(self):
        # IOT-WO-08 item 3 (owner, 2026-11-16 and 2026-11-23): exactly six
        # reasons, for v1.20.3 and v1.20.4 of the three Cilium images. Real
        # release dates; v1.20.5 still blocks from 2026-12-18 UTC.
        reasons = h.policy(ep.ROOT)['ownerReasons']
        cilium = ['quay.io/cilium/cilium', 'quay.io/cilium/cilium-envoy', 'quay.io/cilium/operator-generic']
        self.assertEqual([(r['repository'], r['release'], r['owner'], r['date']) for r in reasons],
                         [(r, 'v1.20.3', 'amazen33', '2026-11-16') for r in cilium] +
                         [(r, 'v1.20.4', 'amazen33', '2026-11-23') for r in cilium])
        pins = sc.read(self.root/'dev/kind/pins.json')
        node = pins['kind']['node']
        def releases(repo, memo):
            if repo == 'cilium/cilium':
                return [dict(tag_name=t, published_at=p, draft=False, prerelease=False, body='')
                        for t, p in [('v1.20.2', '2026-09-16T00:00:00Z'), ('v1.20.3', '2026-10-15T15:26:34Z'),
                                     ('v1.20.4', '2026-10-23T14:51:39Z'), ('v1.20.5', '2026-11-17T09:53:42Z')]]
            family = {'kubernetes-sigs/kind':'kind', 'cloudnative-pg/cloudnative-pg':'cnpg'}[repo]
            return [dict(tag_name='v'+pins[family]['version'], published_at='2026-09-01T00:00:00Z',
                         draft=False, prerelease=False, body=node)]
        with patch.object(h.watch, 'releases', side_effect=releases):
            with self.assertRaisesRegex(ValueError, 'invalid dated owner reason'):
                h.release_checks(self.root, self.guard()['targets'], date(2026, 11, 15))
            for on, blocked in [(date(2026, 11, 16), False), (date(2026, 11, 22), False), (date(2026, 11, 23), False),
                                (date(2026, 12, 17), False), (date(2026, 12, 18), True)]:
                with self.subTest(on=on):
                    checks = h.release_checks(self.root, self.guard()['targets'], on)
                    stale = [c for c in checks if c['target'].split('@')[0] in cilium]
                    self.assertEqual(len(stale), 3)
                    self.assertTrue(all(c['blocked'] == blocked for c in stale))
                    self.assertFalse(any(c['blocked'] for c in checks if c not in stale))
                    self.assertTrue(all(o['ownerReason'] for c in stale for o in c['overdueReleases']
                                        if o['release'] in ('v1.20.3', 'v1.20.4')))

    def test_report_writer_keeps_ported_formatter_unchanged(self):
        report = self.report()
        original = sc.markdown
        ep.report_files(report, self.root/'out')
        self.assertIs(sc.markdown, original)
        stored = sc.read(self.root/'out/report.json')
        self.assertTrue(stored['markdown'].startswith('## ADR 0028'))
        self.assertEqual(stored['firstSeen'], report['firstSeen'])


class HarnessRepository(unittest.TestCase):
    def test_checksum_only_entrypoint_remains_stdlib_only(self):
        subprocess.run([sys.executable, '-S', '-c',
                        "import sys;sys.path.insert(0,'tools/ci');import edgepulse_supply_chain"],
                       cwd=ep.ROOT, check=True, capture_output=True)

    def test_exactly_266_exceptions_removed_and_all_other_entry_bytes_retained(self):
        before = sc.git(ep.ROOT, 'show', 'c126d1e00b345d0721ed08fbcc4e92a87384055d:security/vulnerability-exceptions.json')
        after = (ep.ROOT/'security/vulnerability-exceptions.json').read_text(encoding='utf-8')
        blocks = lambda text:re.findall(r'^    \{\n.*?^    \}', text, re.M | re.S)
        old, new = blocks(before), blocks(after)
        self.assertEqual(len(old), 302)
        # IOT-WO-08 item 1: removing the os-maven-plugin build extension
        # clears exactly this executed-plugin row; nothing else changes.
        cleared = [v for v in old if [json.loads(v)[k] for k in ('target', 'package', 'version', 'vulnerability')]
                   == ['maven:executed-plugin-9', 'org.codehaus.plexus:plexus-utils', '3.1.0', 'CVE-2025-67030']]
        self.assertEqual(len(cleared), 1)
        old = [v for v in old if v not in cleared]
        names = {v['repository'] for v in h.policy(ep.ROOT)['testHarnessImages']}
        removed = [v for v in old if json.loads(v)['target'].split('@')[0] in names
                   and json.loads(v)['workOrder'] == 'IOT-WO-08']
        self.assertEqual(len(removed), 266)
        # IOT-WO-02 Amendment 6 (owner, 2026-10-31): the Spring Boot 4.1
        # line removes exactly the 16 'IOT-WO-02 Part C' rows; every other
        # retained row keeps its bytes and order.
        part_c = [v for v in old if v not in removed
                  and json.loads(v)['workOrder'] == 'IOT-WO-02 Part C']
        self.assertEqual(len(part_c), 16)
        # IOT-WO-08 item 1: TB 4.3.1.8 (PR #56) replaced the 4.3.1.6 digest,
        # so exactly its 19 rows leave, removal-only, before their
        # 2026-11-19 expiry; the record keeps each row and its block hash.
        tb_4316 = 'docker.io/thingsboard/tb-node@sha256:36ffc61305a5d811e167c95bdb1ae452e55588e43bfdce7040467a8c25f3ef5a'
        retired_tb = [v for v in old if v not in removed and v not in part_c
                      and json.loads(v)['target'] == tb_4316]
        self.assertEqual(len(retired_tb), 19)
        record = json.loads((ep.ROOT/'security/evidence/iot-wo-08/retired-tb-4.3.1.6-exceptions-2026-11-12.json').read_text(encoding='utf-8'))
        self.assertEqual([(r['blockSHA256'], r['row']) for r in record['removedExceptions']],
                         [(sc.sha(v.encode('utf-8')), json.loads(v)) for v in retired_tb])
        retained = [v for v in old if v not in removed and v not in part_c and v not in retired_tb]
        self.assertEqual(new[:len(retained)], retained)
        # IOT-WO-08, Review of PR #56 A-1 (owner, 2026-10-30): the
        # original proposals stay immutable; only these exact approved
        # copies may be appended. No other row or field is authorized.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-tb-openjdk-2026-10-30.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), '2a14597cadf94c4365f1dbad0f446aa251f556ee9bf941d06dd6e5d6f8c953c9')
        proposals = json.loads(payload)['exceptions']
        self.assertEqual(len(proposals), 2)
        # IOT-WO-08 A-2 (owner, 2026-11-02): the two OpenJDK High copies
        # of this exact proposal follow the A-1 copies, changing only
        # approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-tb-openjdk-high-2026-10-31.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), 'a2df007b98c9aed735c4cb55590e004df8d9f6f82cae67b6eb591b1091c366f1')
        highs = json.loads(payload)['exceptions']
        self.assertEqual(len(highs), 2)
        # IOT-WO-08 A-3 (owner, 2026-11-11): the two zlib1g High copies of
        # this exact proposal follow the A-2 copies, changing only approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-zlib-high-2026-11-10.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), 'dfa73ed9ab5c5badf96462a446abbe87d90406c3d8c7b0a567ed9ff9c68f0fdb')
        zlib = json.loads(payload)['exceptions']
        self.assertEqual(len(zlib), 2)
        # IOT-WO-08 A-4 (owner, 2026-11-12): the six apt and zlib1g High
        # copies of this exact proposal follow the A-3 copies, changing only
        # approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-apt-zlib-high-2026-11-12.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), 'e077a59c2c7c6b7c473e87071dcb0937ef16913b1ad89f45684e7b53f876e68f')
        apt_zlib = json.loads(payload)['exceptions']
        self.assertEqual(len(apt_zlib), 6)
        approved = [v | {'approvedBy':'amazen33'} for v in proposals + highs + zlib + apt_zlib]
        # IOT-WO-08 A-5 (owner, 2026-11-23): the eight TB 4.3.1.8 copies
        # (A-1 to A-4) expired on 2026-11-19 and leave removal-only; the
        # record keeps each row and its block hash. The PostgreSQL copies
        # keep their bytes and order. Renewal is only by new A-5 entries.
        tb_4318 = 'docker.io/thingsboard/tb-node@sha256:5e2c180f3c48a9f4efd3e19d2f03c41b510ff1a935f25083657e0cf046a94872'
        expired_tb = [v for v in approved if v['target'] == tb_4318]
        self.assertEqual(len(expired_tb), 8)
        record = json.loads((ep.ROOT/'security/evidence/iot-wo-08/expired-tb-4.3.1.8-exceptions-2026-11-23.json').read_text(encoding='utf-8'))
        self.assertEqual([r['row'] for r in record['removedExceptions']], expired_tb)
        block = lambda row: ('    '+json.dumps(row, indent=2).replace('\n', '\n    ')).encode('utf-8')
        self.assertEqual([r['blockSHA256'] for r in record['removedExceptions']],
                         [sc.sha(block(r['row'])) for r in record['removedExceptions']])
        # IOT-WO-08 A-6 (owner, 2026-11-23): the new PostgreSQL rows renew the
        # A-3/A-4 PostgreSQL copies, so those four leave removal-only (the
        # gate rejects duplicate keys); the record keeps each block.
        superseded = [v for v in approved if v not in expired_tb]
        self.assertEqual(len(superseded), 4)
        record = json.loads((ep.ROOT/'security/evidence/iot-wo-08/superseded-pg-rows-2026-11-23.json').read_text(encoding='utf-8'))
        self.assertEqual([r['row'] for r in record['removedExceptions']], superseded)
        self.assertEqual([r['blockSHA256'] for r in record['removedExceptions']],
                         [sc.sha(block(r['row'])) for r in record['removedExceptions']])
        # IOT-WO-08 A-5 and A-6 (owner, 2026-11-23): only exact copies of
        # these two proposals follow, changing only approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-tb-renewal-2026-11-23.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), 'c2b4e2416037e6c74c1d008cdc8c0eeaea5dcf8a758034c6701239eddfd8047f')
        tb_renewal = json.loads(payload)['exceptions']
        self.assertEqual(len(tb_renewal), 24)
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-pg-bridge-2026-11-23.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), 'f2e811603798d360d274fda1c7850b7b8c80af36914fbfd006a634661acd7a99')
        pg_bridge = json.loads(payload)['exceptions']
        self.assertEqual(len(pg_bridge), 35)
        active = [v | {'approvedBy':'amazen33'} for v in tb_renewal + pg_bridge]
        # IOT-WO-08 item 1 (owner, 2026-11-23): the partial refresh to CNPG
        # PostgreSQL 18.7-202611122305 retires the 18.6 digest, so exactly
        # its 35 A-6 copies leave, removal-only. The old digest is no longer
        # an image input; the record keeps each exact block and its hash.
        pg_old = 'ghcr.io/cloudnative-pg/postgresql@sha256:37ade18dbdddba430858c72725aceeec66f33fa5333e82ea1df4942f6c1c83a3'
        retired_pg = [v for v in active if v['target'] == pg_old]
        self.assertEqual(retired_pg, [v | {'approvedBy':'amazen33'} for v in pg_bridge])
        self.assertNotIn(pg_old, ep.image_references(ep.ROOT))
        record = json.loads((ep.ROOT/'security/evidence/iot-wo-08/retired-pg-18.6-a6-rows-2026-11-23.json').read_text(encoding='utf-8'))
        self.assertEqual([r['row'] for r in record['removedExceptions']], retired_pg)
        self.assertEqual([r['blockSHA256'] for r in record['removedExceptions']],
                         [sc.sha(block(r['row'])) for r in record['removedExceptions']])
        # IOT-WO-08 A-7 (owner, 2026-11-25): the 32 glibc and krb5 copies of
        # this exact proposal follow the A-5 copies, changing only approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-pg-18.7-bridge-2026-11-23.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), '1948cb7a33e2584c35f9d51a5e8cc38fa4b05885a85ea33580295e86a88b2af4')
        pg_187 = json.loads(payload)['exceptions']
        self.assertEqual(len(pg_187), 32)
        # IOT-WO-08 A-8 (owner, 2026-11-27): the eight TB bundled-Tomcat copies
        # of this exact proposal follow the A-7 copies, changing only approvedBy.
        path = ep.ROOT/'security/vulnerability-exception-proposals/iot-wo-08-tb-tomcat-2026-11-27.json'
        payload = path.read_bytes()
        self.assertEqual(sc.sha(payload), '4f270c191a57493eb57fbd839344f6cba8fed6cfcf0710f85ba74cf080b89d2f')
        tomcat = json.loads(payload)['exceptions']
        self.assertEqual(len(tomcat), 8)
        a7 = [v | {'approvedBy':'amazen33'} for v in pg_187]
        prior_ledger = subprocess.check_output(
            ['git', 'show', 'b7bc65f5b9be07e2224278f9e1dea28f5aad3777:security/vulnerability-exceptions.json'],
            cwd=ep.ROOT,
        )
        previous_blocks = blocks(prior_ledger.decode('utf-8'))
        removed_a7 = [v for v in previous_blocks if json.loads(v) in a7]
        self.assertEqual([json.loads(v) for v in removed_a7], a7)
        self.assertEqual(new, [v for v in previous_blocks if v not in removed_a7])
        archive_path = ep.ROOT/'security/evidence/iot-wo-08/retired-pg-18.7-a7-rows-2026-12-15.json'
        archive = json.loads(archive_path.read_text(encoding='utf-8'))
        self.assertEqual(archive['originalLedgerSHA256'], sc.sha(prior_ledger))
        self.assertEqual(archive['effectiveAtOrAfter'], '2026-12-15T00:00:00Z')
        self.assertEqual([(r['blockSHA256'], r['row']) for r in archive['removedExceptions']],
                         [(sc.sha(v.encode('utf-8')), json.loads(v)) for v in removed_a7])
        self.assertIn(archive['target'], ep.image_references(ep.ROOT))
        self.assertEqual([json.loads(v) for v in new[len(retained):]],
                         [v for v in active if v not in retired_pg]
                         + [v | {'approvedBy':'amazen33'} for v in tomcat])

    def test_a7_expires_before_removal_takes_effect(self):
        legacy = sc.git(ep.ROOT, 'show', 'b7bc65f5b9be07e2224278f9e1dea28f5aad3777:security/vulnerability-exceptions.json')
        prior = json.loads(legacy)
        cutoff = date(2026, 12, 15)
        self.assertEqual(len(sc.validate_exceptions(prior, ep.ROOT, date(2026, 12, 14))), 64)
        with self.assertRaisesRegex(ValueError, 'Expired/invalid exception lifetime'):
            sc.validate_exceptions(prior, ep.ROOT, cutoff)
        current = json.loads((ep.ROOT/'security/vulnerability-exceptions.json').read_text(encoding='utf-8'))
        self.assertEqual(len(sc.validate_exceptions(current, ep.ROOT, cutoff)), 32)

    def test_actual_inputs_remain_isolated_and_read_only(self):
        guard = h.check_references(ep.ROOT, ep.image_references(ep.ROOT))
        self.assertEqual(len(guard['targets']), 4)
        self.assertEqual(guard['pausedInputs'][0]['repository'], 'docker.io/kindest/node')
        self.assertEqual(guard['pausedInputs'][0]['restoreWithinDays'], 14)
        self.assertIn('.github/workflows/kind-rehearsal.yml:kind-smoke', guard['readOnlySecretlessJobs'])


if __name__ == '__main__':
    unittest.main()
