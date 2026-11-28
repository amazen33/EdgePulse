import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pg_refresh_evidence as pg


def record():
    return json.loads((pg.ROOT/pg.REVIEW).read_text(encoding='utf-8'))


def sbom(packages):
    return dict(artifacts=[dict(type='deb', name=name, version=version)
                           for name, version in packages.items()])


class PgRefreshEvidenceTests(unittest.TestCase):
    def test_wrong_upstream_repository_is_rejected(self):
        value = record()
        value['repository'] = 'example.invalid/SYNTHETIC'
        with self.assertRaisesRegex(ValueError, 'approved upstream'):
            pg.reviewed_pair(value)

    def test_unpinned_digest_is_rejected(self):
        value = record()
        value['candidate']['indexDigest'] = 'SYNTHETIC-mutable'
        with self.assertRaisesRegex(ValueError, 'immutable digest'):
            pg.reviewed_pair(value)

    def test_different_server_line_and_flavour_are_rejected(self):
        for tag in ('19.0-202611230809-minimal-trixie', '18.7-202611230809-standard-trixie'):
            value = record()
            value['candidate']['tag'] = tag
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, '18.7 minimal-trixie'):
                pg.reviewed_pair(value)

    def test_same_digest_is_rejected(self):
        value = record()
        value['candidate']['indexDigest'] = value['baseline']['indexDigest']
        with self.assertRaisesRegex(ValueError, 'must differ'):
            pg.reviewed_pair(value)

    def test_missing_server_or_client_proof_is_rejected(self):
        for name in ('postgresql-18', 'libpq5'):
            value = record()
            del value['candidate']['packages'][name]
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'Missing reviewed'):
                pg.reviewed_pair(value)

    def test_missing_required_finding_package_is_rejected(self):
        expected = record()['candidate']['packages']
        with self.assertRaisesRegex(ValueError, 'omits a fixable'):
            pg.package_proof(sbom(expected), expected, {'SYNTHETIC-unreviewed'})

    def test_missing_sbom_package_is_rejected(self):
        expected = record()['candidate']['packages']
        observed = copy.deepcopy(expected)
        del observed['libkrb5-3']
        with self.assertRaisesRegex(ValueError, 'libkrb5-3'):
            pg.package_proof(sbom(observed), expected, {'libkrb5-3'})

    def test_old_vulnerable_package_version_is_rejected(self):
        value = record()
        expected = value['candidate']['packages']
        observed = expected | {'libc6': value['baseline']['packages']['libc6']}
        with self.assertRaisesRegex(ValueError, 'libc6'):
            pg.package_proof(sbom(observed), expected, {'libc6'})

    def test_identical_second_copy_is_rejected(self):
        expected = record()['candidate']['packages']
        observed = sbom(expected)
        observed['artifacts'].append(dict(type='deb', name='libpq5', version=expected['libpq5']))
        with self.assertRaisesRegex(ValueError, 'libpq5'):
            pg.package_proof(observed, expected, set())

    def test_wrong_package_type_cannot_supply_the_proof(self):
        expected = record()['candidate']['packages']
        observed = sbom(expected)
        observed['artifacts'][0]['type'] = 'SYNTHETIC-other-type'
        with self.assertRaisesRegex(ValueError, observed['artifacts'][0]['name']):
            pg.package_proof(observed, expected, set())

    def test_record_label_cannot_hide_a_different_server_major(self):
        expected = record()['candidate']['packages'] | {'postgresql-18': '19.0-SYNTHETIC'}
        with self.assertRaisesRegex(ValueError, 'server package'):
            pg.package_proof(sbom(expected), expected, set())

    def test_reviewed_libpq_change_and_server_version_are_proved(self):
        expected = record()['candidate']['packages']
        proof = pg.package_proof(sbom(expected), expected, {'libc6', 'libkrb5-3'})
        self.assertEqual(['19.0-2.pgdg13+1'], proof['libpq5'])
        self.assertEqual(['18.7-1.pgdg13+5'], proof['postgresql-18'])

    def test_unreviewed_current_pin_is_rejected_before_scanning(self):
        refs = {pg.REPOSITORY+'@sha256:'+'0'*64: ['SYNTHETIC/values.yaml']}
        with patch.object(pg.ep, 'image_references', return_value=refs):
            with self.assertRaisesRegex(ValueError, 'Active PostgreSQL inputs differ'):
                pg.scan_plan(pg.ROOT, record())

    def test_plan_preserves_both_actual_origins_and_previous_identity(self):
        value = record()
        baseline = pg.REPOSITORY+'@'+value['baseline']['indexDigest']
        paths = ['charts/SYNTHETIC/values.yaml', 'dev/kind/pins.json']
        with patch.object(pg.ep, 'image_references', return_value={baseline: paths}), \
                patch.object(pg.sc, 'git', return_value='1'*40):
            plan = pg.scan_plan(pg.ROOT, value)
        self.assertEqual([path+':'+pg.REPOSITORY for path in paths], plan['images'][0]['origins'])
        self.assertEqual({baseline}, {v['target'] for v in plan['images'][0]['previousInputs']})
        self.assertFalse(plan['full'])
        self.assertEqual([], plan['lockfiles'])

    def test_existing_comparison_rejects_a_new_fixable_high(self):
        old = dict(package='SYNTHETIC-old', vulnerability='CVE-2099-1000', severity='High', fixAvailable=True)
        new = old | {'package': 'SYNTHETIC-new'}
        self.assertFalse(pg.compare(dict(previousFindings=[old], findings=[new]))['netImprovement'])
        self.assertTrue(pg.compare(dict(previousFindings=[old], findings=[]))['netImprovement'])

    def test_windows_is_rejected_before_invoking_scanners(self):
        with patch.object(pg.sys, 'platform', 'win32'), patch.object(pg.sc, 'scan') as scan:
            with self.assertRaisesRegex(ValueError, 'requires Linux'):
                pg.run(pg.ROOT, pg.ROOT, pg.ROOT, pg.ROOT)
        scan.assert_not_called()


if __name__ == '__main__':
    unittest.main()
