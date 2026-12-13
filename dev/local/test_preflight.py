import json
from datetime import datetime, timedelta, timezone
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import preflight as check


class OfflinePlanTest(unittest.TestCase):
    def setUp(self):
        self.model = check.read(check.ROOT / "compose.yaml")
        self.lock = check.read(check.ROOT / "images.lock.json")

    def reject(self):
        with self.assertRaises(ValueError):
            check.validate(self.model, self.lock)

    def test_offline_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            for args, expected in [([], 0), (["--readiness"], 2),
                                   (["--readiness", "--engine", "rancher-moby",
                                     "--expires", "2099-01-01T00:00:00+00:00"], 2)]:
                result = subprocess.run(
                    [sys.executable, str(check.ROOT / "preflight.py"), *args],
                    cwd=directory, env={"PATH": ""} if sys.platform != "win32" else None,
                    text=True, capture_output=True, check=False)
                self.assertEqual(result.returncode, expected, result.stderr)
                self.assertIn("Runtime BLOCKED", result.stdout)

    def test_no_active_service(self):
        self.model["services"]["database"] = {}
        self.reject()

    def test_strict_private_network_and_no_external_include(self):
        self.model["x-edgepulse-plan"]["networks"]["private"]["internal"] = 1
        self.reject()
        self.model["x-edgepulse-plan"]["networks"]["private"]["internal"] = True
        self.model["include"] = ["../other/compose.yaml"]
        self.reject()

    def test_no_selection_by_editing_status(self):
        self.lock["selected"]["thingsboard"] = self.lock["candidates"]["thingsboard"]
        self.reject()

    def test_wrong_but_well_formed_digests(self):
        tb = self.lock["candidates"]["thingsboard"]
        for key in ("index", "manifest"):
            original = tb[key]
            tb[key] = original[:-64] + "0" * 64
            self.reject()
            tb[key] = original

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"services":{},"services":{}}', object_pairs_hook=check.unique)

    def test_no_exposure_or_host_access(self):
        spec = self.model["x-edgepulse-plan"]["services"]["identity"]
        for key, value in (("ports", ["8080:8080"]), ("privileged", True),
                           ("network_mode", "host"), ("volumes", ["/:/host"]),
                           ("env_file", "external.env"), ("restart", "always")):
            spec[key] = value
            self.reject()
            del spec[key]

    def test_missing_service(self):
        del self.lock["candidates"]["identity"]
        self.reject()

    def test_engine_and_expiry_never_grant_admission(self):
        now = datetime(2026, 12, 4, tzinfo=timezone.utc)
        for end in (None, now.replace(tzinfo=None), now, now - timedelta(seconds=1)):
            reasons = check.blockers(self.lock, "remote", end, now)
            self.assertTrue(any("engine" in r for r in reasons))
            self.assertTrue(any("window" in r for r in reasons))
        reasons = check.blockers(self.lock, "rancher-moby", now + timedelta(days=1), now)
        self.assertTrue(any("no-start" in r for r in reasons))
        self.assertTrue(any("receipt" in r for r in reasons))


class OwnershipTest(unittest.TestCase):
    def setUp(self):
        self.project = "edgepulse-" + "a" * 32
        self.cid = "1" * 64
        self.obj = {"id": self.cid, "kind": "container", "labels": {
            "com.docker.compose.project": self.project,
            "com.docker.compose.service": "database"}}

    def test_only_exact_recorded_container(self):
        other = {"id": "2" * 64, "kind": "container", "labels": {}}
        self.assertEqual(check.cleanup_plan(self.project, [self.cid], [other, self.obj]), [self.cid])

    def test_mismatch_or_incomplete_inventory(self):
        for observed in ([], [self.obj, self.obj], [dict(self.obj, kind="volume")],
                         [dict(self.obj, labels={})], [dict(self.obj, id="2" * 64)]):
            with self.assertRaises(ValueError):
                check.cleanup_plan(self.project, [self.cid], observed)


if __name__ == "__main__":
    unittest.main()
