from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import identity_rehearsal as rehearsal


class IdentityRehearsalTests(unittest.TestCase):
    def checks(self):
        return [dict(name=n, status='completed', conclusion='success') for n in rehearsal.REQUIRED]

    def archive(self, mutate=None):
        files = {'app/SYNTHETIC.class':b'app', 'lib/SYNTHETIC.jar':b'jar',
                 'probe/IdentityContainerProbe.class':b'probe'}
        manifest = dict(commit='1'*40, image='SYNTHETIC', files={n:hashlib.sha256(b).hexdigest() for n,b in files.items()})
        if mutate:
            mutate(manifest, files)
        out = io.BytesIO()
        with zipfile.ZipFile(out, 'w') as z:
            for name, data in files.items():
                z.writestr(name, data)
            z.writestr('manifest.json', json.dumps(manifest))
        return out.getvalue()

    def unpack(self, raw, commit='1'*40, image='SYNTHETIC'):
        parent = rehearsal.ROOT/'target/identity-rehearsal-tests'
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            self.assertTrue(Path(directory).resolve().is_relative_to(parent.resolve()))
            return rehearsal.unpack(raw, Path(directory)/'payload', commit, image)

    def test_required_checks_cannot_be_missing(self):
        with self.assertRaisesRegex(ValueError, 'missing'):
            rehearsal.require_green_checks(self.checks()[:-1])

    def test_failed_or_pending_check_blocks_even_with_successful_duplicate(self):
        for status, conclusion in [('in_progress', None), ('completed', 'failure'), ('completed', 'skipped')]:
            values = self.checks()+[dict(name='licence-gate', status=status, conclusion=conclusion)]
            with self.subTest(status=status, conclusion=conclusion), self.assertRaisesRegex(ValueError, 'not green'):
                rehearsal.require_green_checks(values)

    def test_all_green_checks_pass(self):
        rehearsal.require_green_checks(self.checks())

    def test_fourteen_full_days_are_required(self):
        config = dict(published='2026-11-05T23:18:25Z', eligibleFrom='2026-11-19T23:18:25Z')
        with self.assertRaisesRegex(ValueError, 'cooling off'):
            rehearsal.validate_publication(config, datetime(2026,11,19,23,18,24,tzinfo=timezone.utc))
        rehearsal.validate_publication(config, datetime(2026,11,19,23,18,25,tzinfo=timezone.utc))
        config['eligibleFrom'] = '2026-11-19T00:00:00Z'
        with self.assertRaisesRegex(ValueError, 'fourteen complete'):
            rehearsal.validate_publication(config, datetime(2026,11,30,tzinfo=timezone.utc))

    def test_owner_hold_extends_beyond_image_cooling_off(self):
        config = dict(published='2026-11-20T18:10:33.532954Z',
                      eligibleFrom='2026-12-04T18:10:33.532954Z',
                      ownerNotBefore='2026-12-04T22:00:00Z')
        for now in (datetime(2026,12,4,18,10,33,532954,tzinfo=timezone.utc),
                    datetime(2026,12,4,21,59,59,999999,tzinfo=timezone.utc)):
            with self.subTest(now=now), self.assertRaisesRegex(ValueError, 'Owner promotion hold'):
                rehearsal.validate_publication(config, now)
        boundary=datetime(2026,12,4,22,tzinfo=timezone.utc)
        rehearsal.validate_publication(config,boundary)
        self.assertEqual('2026-12-05T00:00:00+02:00',
                         boundary.astimezone(timezone(timedelta(hours=2))).isoformat())

    def test_owner_hold_requires_explicit_timezone(self):
        config = dict(published='2026-10-01T00:00:00Z',eligibleFrom='2026-10-15T00:00:00Z',
                      ownerNotBefore='2026-12-04T22:00:00')
        with self.assertRaisesRegex(ValueError,'explicit timezone'):
            rehearsal.validate_publication(config,datetime(2026,12,5,tzinfo=timezone.utc))

    def test_checked_in_owner_hold_is_preserved(self):
        config = rehearsal.yaml.safe_load((rehearsal.ROOT/rehearsal.INPUT).read_text(encoding='utf-8'))
        self.assertEqual('2026-12-04T22:00:00Z',config['ownerNotBefore'])
        self.assertEqual('pending',config['admission'])

    def test_frozen_candidate_has_its_own_later_clock(self):
        candidate=json.loads((rehearsal.ROOT/'dev/rancher/identity/derived-runtime.candidate.json').read_text())
        publication=candidate['publication']
        config=dict(published=publication['verifiedNoEarlierThanUTC'],
                    eligibleFrom=publication['eligibleFromUTC'],
                    ownerNotBefore=candidate['ownerNotBeforeUTC'])
        eligible=datetime.fromisoformat(config['eligibleFrom'].replace('Z','+00:00'))
        published=datetime.fromisoformat(config['published'].replace('Z','+00:00'))
        self.assertEqual(timedelta(days=14),eligible-published)
        self.assertEqual('2026-12-15T00:40:34+02:00',
                         eligible.astimezone(timezone(timedelta(hours=2))).isoformat())
        with self.assertRaisesRegex(ValueError,'cooling off'):
            rehearsal.validate_publication(config,eligible-timedelta(microseconds=1))
        rehearsal.validate_publication(config,eligible)
        self.assertEqual('quarantined-not-selected',candidate['status'])
        self.assertEqual('pending-owner-signoff',candidate['licenceRule']['status'])
        proposal=(rehearsal.ROOT/candidate['licenceRule']['proposal']).read_text(encoding='utf-8').encode()
        self.assertEqual(candidate['licenceRule']['proposalSHA256'],hashlib.sha256(proposal).hexdigest())
        for path,expected in [('dev/rancher/identity/Dockerfile',candidate['dockerfileSHA256']),
                              ('dev/rancher/identity/zlib-remediation.lock.json',candidate['inputLockSHA256'])]:
            self.assertEqual(expected,hashlib.sha256((rehearsal.ROOT/path).read_text(encoding='utf-8').encode()).hexdigest())

    def test_unsafe_paths_are_rejected(self):
        for name in ('../outside', '/absolute', 'C:/outside', 'app/../../outside', 'app\\outside', 'secrets.txt',
                     'lib/CON.jar', 'app/./alias', 'app//alias', 'app/trailing.'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                rehearsal.validate_members(['manifest.json', name])

    def test_duplicate_payload_paths_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            rehearsal.validate_members(['manifest.json', 'app/a', 'app/a'])
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            rehearsal.validate_members(['manifest.json', 'app/A', 'app/a'])

    def test_valid_payload_is_bound_to_commit_and_image(self):
        result = self.unpack(self.archive())
        self.assertEqual('1'*40, result['commit'])
        for commit, image in [('2'*40,'SYNTHETIC'), ('1'*40,'SYNTHETIC-other')]:
            with self.subTest(commit=commit, image=image), self.assertRaisesRegex(ValueError, 'reviewed commit/image'):
                self.unpack(self.archive(), commit, image)

    def test_tampered_payload_is_rejected(self):
        raw = self.archive(lambda manifest, files:files.update({'app/SYNTHETIC.class':b'tampered'}))
        with self.assertRaisesRegex(ValueError, 'integrity'):
            self.unpack(raw)

    def test_omitted_or_extra_manifest_paths_are_rejected(self):
        raw = self.archive(lambda manifest, files:manifest['files'].pop('lib/SYNTHETIC.jar'))
        with self.assertRaisesRegex(ValueError, 'every file'):
            self.unpack(raw)

    def test_missing_application_runtime_or_probe_is_rejected(self):
        def remove(manifest, files):
            del files['probe/IdentityContainerProbe.class']
            del manifest['files']['probe/IdentityContainerProbe.class']
        with self.assertRaisesRegex(ValueError, 'Incomplete'):
            self.unpack(self.archive(remove))

    def application_fixture(self, root):
        files = {
            'services/identity/src/main/resources/application.properties':b'SYNTHETIC=config',
            'services/identity/src/main/resources/log4j2-spring.xml':b'<SYNTHETIC/>',
            'contracts/events/v1/envelope.proto':b'SYNTHETIC envelope',
            'contracts/identity/v1/tenant_permissions.proto':b'SYNTHETIC permissions',
            'services/identity/target/classes/com/edgepulse/platform/identity/IdentityServiceApplication.class':b'SYNTHETIC class',
        }
        for name, data in list(files.items()):
            if '/resources/' in name or name.endswith('.proto'):
                files['services/identity/target/classes/'+Path(name).name] = data
        for name, data in files.items():
            path = root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def test_application_payload_omits_only_verified_generated_contract_sources(self):
        parent = rehearsal.ROOT/'target/identity-rehearsal-tests'
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            root = Path(directory)
            self.application_fixture(root)
            rehearsal.copy_application(root, root/'payload')
            self.assertEqual({'application.properties', 'log4j2-spring.xml',
                'com/edgepulse/platform/identity/IdentityServiceApplication.class'},
                {p.relative_to(root/'payload').as_posix() for p in (root/'payload').rglob('*') if p.is_file()})

    def test_application_payload_rejects_drift_and_unexpected_resources(self):
        parent = rehearsal.ROOT/'target/identity-rehearsal-tests'
        parent.mkdir(parents=True, exist_ok=True)
        for name in ('envelope.proto', 'application.properties', 'application.yml'):
            with self.subTest(name=name), tempfile.TemporaryDirectory(dir=parent) as directory:
                root = Path(directory)
                self.application_fixture(root)
                (root/'services/identity/target/classes'/name).write_bytes(b'SYNTHETIC unexpected')
                with self.assertRaisesRegex(ValueError, 'differs|Unexpected'):
                    rehearsal.copy_application(root, root/'payload')

    def test_container_has_no_network_host_ports_or_writable_host_mount(self):
        command = rehearsal.docker_command('SYNTHETIC', 'SYNTHETIC@sha256:'+'1'*64, Path('SYNTHETIC'), 12345, 'SYNTHETIC')
        self.assertEqual('none', command[command.index('--network')+1])
        self.assertIn('--read-only', command)
        self.assertIn('--cap-drop=ALL', command)
        self.assertIn('no-new-privileges=true', command)
        self.assertTrue(command[command.index('--mount')+1].endswith(',readonly'))
        self.assertNotIn('--privileged', command)
        self.assertNotIn('--publish', command)
        self.assertNotIn('-p', command)
        self.assertNotIn('--volume', command)
        self.assertEqual('12345:0', command[command.index('--user')+1])
        self.assertEqual('default', command[command.index('--context')+1])

    def test_non_windows_local_target_is_rejected_before_any_command(self):
        with patch.object(rehearsal.sys, 'platform', 'linux'), patch.object(rehearsal, 'call') as command:
            with self.assertRaisesRegex(ValueError, 'authorized Windows'):
                rehearsal.rancher_preflight()
        command.assert_not_called()

    def test_pending_admission_blocks_before_rancher_access(self):
        commit = '1'*40
        workflow = dict(head_sha=commit, conclusion='success', path='.github/workflows/identity-rehearsal-artifact.yml')
        def github(path):
            return workflow if path.startswith('actions/') else dict(check_runs=self.checks())
        # Isolate admission from the real candidate's changing cooling-off date.
        parent = rehearsal.ROOT/'target/identity-rehearsal-tests'
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            root = Path(directory)
            config = root/rehearsal.INPUT
            config.parent.mkdir(parents=True, exist_ok=True)
            config.write_text("published: '2026-10-01T00:00:00Z'\n"
                              "eligibleFrom: '2026-10-15T00:00:00Z'\n"
                              "admission: pending\n", encoding='utf-8')
            with patch.object(rehearsal, 'gh', side_effect=github), \
                    patch.object(rehearsal, 'call', side_effect=[SimpleNamespace(stdout=commit.encode()), SimpleNamespace(stdout=b'')]), \
                    patch.object(rehearsal, 'rancher_preflight') as preflight:
                with self.assertRaisesRegex(ValueError, 'admission is pending'):
                    rehearsal.run(root, 1)
        preflight.assert_not_called()

    def test_cleanup_refuses_a_foreign_label(self):
        result = SimpleNamespace(returncode=0, stdout=b'{"com.edgepulse.rehearsal":"SYNTHETIC-other"}')
        with patch.object(rehearsal, 'call', return_value=result) as command:
            with self.assertRaisesRegex(ValueError, 'ownership label'):
                rehearsal.cleanup_owned('SYNTHETIC', 'SYNTHETIC-owner')
        self.assertEqual(1, command.call_count)

    def test_cleanup_removes_only_its_own_exact_name(self):
        results = [SimpleNamespace(returncode=0, stdout=b'{"com.edgepulse.rehearsal":"SYNTHETIC-owner"}'),
                   SimpleNamespace(returncode=0, stdout=b''), SimpleNamespace(returncode=0, stdout=b'')]
        with patch.object(rehearsal, 'call', side_effect=results) as command:
            self.assertTrue(rehearsal.cleanup_owned('SYNTHETIC', 'SYNTHETIC-owner'))
        self.assertEqual(['docker','--context','default','rm','--force','SYNTHETIC'], command.call_args_list[1].args[0])
        self.assertIn('name=^/SYNTHETIC$', command.call_args_list[2].args[0])

    def test_cleanup_daemon_error_is_not_reported_as_absence(self):
        missing = SimpleNamespace(returncode=1, stdout=b'')
        with patch.object(rehearsal, 'call', side_effect=[missing, ValueError('Command failed')]):
            with self.assertRaises(ValueError):
                rehearsal.cleanup_owned('SYNTHETIC', 'SYNTHETIC-owner')


if __name__ == '__main__':
    unittest.main()
