"""Quarantined-build integrity, isolation and strict vulnerability thresholds."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import identity_runtime_remediation as remediation


class RuntimeRemediationTests(unittest.TestCase):
    def fixture(self):
        return ({'artifacts':[{'name':'zlib','version':'1.4-r0','type':'apk'}]},
                {'zlib':'1.4-r0'}, {'catalogVersion':'2099.01.01','vulnerabilities':[]})

    def finding(self, level='High', fixed=True, alias='CVE-2099-1234'):
        return dict(package='SYNTHETIC', version='1', vulnerability=alias, aliases=[alias],
                    severity=level, fixAvailable=fixed, fixVersions=['2'] if fixed else [])

    def verify(self, findings, alter=None):
        sbom, packages, kev = self.fixture()
        if alter:
            alter(sbom, kev)
        return remediation.verify_candidate(sbom, findings, packages, kev)

    def test_clean_candidate_passes(self):
        self.assertEqual('passed', self.verify([])['status'])

    def test_every_critical_blocks_even_without_fix(self):
        for fixed in (False, True):
            with self.subTest(fixed=fixed):
                value = self.verify([self.finding('Critical', fixed)])
                self.assertEqual('failed', value['status'])
                self.assertEqual(1, value['critical'])

    def test_fixable_high_blocks_immediately(self):
        self.assertEqual('failed', self.verify([self.finding()])['status'])

    def test_no_fix_high_is_reported_without_an_exception(self):
        value = self.verify([self.finding(fixed=False)])
        self.assertEqual('passed', value['status'])
        self.assertEqual(1, value['totalFindings'])

    def test_kev_alias_blocks_even_low_without_fix(self):
        f = self.finding('Low', False, 'GHSA-SYNTHETIC')
        f['aliases'].append('CVE-2099-9999')
        value = self.verify([f], lambda s,k:k['vulnerabilities'].append({'cveID':'CVE-2099-9999'}))
        self.assertEqual('failed', value['status'])
        self.assertEqual(1, value['kev'])

    def test_missing_old_or_ambiguous_package_proof_fails(self):
        for artifacts in ([], [{'name':'zlib','version':'1.3.2-r1','type':'apk'}],
                          [{'name':'zlib','version':'1.4-r0','type':'binary'}],
                          [{'name':'zlib','version':'1.4-r0','type':'apk'}]*2):
            with self.subTest(artifacts=artifacts), self.assertRaises(ValueError):
                self.verify([], lambda s,k:s.update(artifacts=artifacts))

    def test_incomplete_kev_fails(self):
        with self.assertRaises(ValueError):
            self.verify([], lambda s,k:k.clear())

    def test_changed_apk_bytes_fail_before_build(self):
        raw = b'SYNTHETIC signed package fixture'
        pin = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        remediation.validate_apk(raw, pin)
        for value in (raw+b'x', bytes([raw[0]^1])+raw[1:]):
            with self.subTest(value=value), self.assertRaises(ValueError):
                remediation.validate_apk(value, pin)

    def test_local_and_self_hosted_execution_fail_before_docker(self):
        for platform, env in [('win32',{}), ('linux',{}), ('linux',
                {'GITHUB_ACTIONS':'true','RUNNER_OS':'Linux','RUNNER_ENVIRONMENT':'self-hosted'})]:
            with self.subTest(platform=platform,env=env), patch.object(remediation.sys,'platform',platform), \
                    patch.dict(remediation.os.environ,env,clear=True), patch.object(remediation,'call') as call:
                with self.assertRaisesRegex(ValueError,'GitHub-hosted'):
                    remediation.hosted_preflight()
                call.assert_not_called()

    def test_build_has_no_network_privileges_host_mounts_or_publication(self):
        args = remediation.build_command('SYNTHETIC',Path('/SYNTHETIC'), '1'*40)
        self.assertIn('--network=none', args)
        self.assertIn('--no-cache', args)
        self.assertEqual('linux/amd64', args[args.index('--platform')+1])
        for value in ('--privileged', '--ssh', '--secret', '--push', 'run', 'push', '--volume'):
            self.assertNotIn(value, args)

    def test_database_must_be_valid_and_fresh(self):
        now = datetime(2026,12,1,tzinfo=timezone.utc)
        remediation.validate_database(dict(valid=True,built='2026-11-30T00:00:00Z'),now)
        for value in (dict(valid=False,built='2026-11-30T00:00:00Z'),
                      dict(valid=True,built='2026-11-28T00:00:00Z'),
                      dict(valid=True,built='2026-12-02T00:00:00Z')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                remediation.validate_database(value,now)

    def image_archive(self, path, *, corrupt=False, wrong_platform=False):
        layer = b'SYNTHETIC uncompressed layer'
        config = dict(architecture='arm64' if wrong_platform else 'amd64',os='linux',
                      rootfs=dict(diff_ids=['sha256:'+hashlib.sha256(layer).hexdigest()]))
        raw = json.dumps(config).encode()
        files = {'config.json':raw,'layer.tar':layer+(b'tampered' if corrupt else b''),
                 'manifest.json':json.dumps([dict(Config='config.json',Layers=['layer.tar'])]).encode()}
        with tarfile.open(path,'w') as archive:
            for name,data in files.items():
                info=tarfile.TarInfo(name); info.size=len(data)
                archive.addfile(info,io.BytesIO(data))
        return 'sha256:'+hashlib.sha256(raw).hexdigest()

    def test_image_identity_binds_actual_layer_bytes(self):
        parent=remediation.ROOT/'target/identity-runtime-remediation-tests'
        parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            path=Path(directory)/'image.tar'
            expected=self.image_archive(path)
            self.assertEqual(expected,remediation.archive_identity(path))
            self.image_archive(path,corrupt=True)
            with self.assertRaisesRegex(ValueError,'layer content'):
                remediation.archive_identity(path)
            self.image_archive(path,wrong_platform=True)
            with self.assertRaisesRegex(ValueError,'platform'):
                remediation.archive_identity(path)


if __name__ == '__main__':
    unittest.main()
