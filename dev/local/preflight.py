"""Offline review of the proposed local topology. Never contact a daemon."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
SERVICES = {"database", "thingsboard", "keycloak", "identity"}
DIGEST = r"sha256:[0-9a-f]{64}"
ENGINES = {"rancher-moby", "docker-engine", "docker-desktop"}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate key")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def validate(model, lock):
    require(set(model) == {"services", "x-edgepulse-plan"} and model["services"] == {},
            "active Compose inputs are forbidden during the hold")
    plan = model["x-edgepulse-plan"]
    require(set(plan) == {"services", "networks", "volumes"}, "unexpected topology")
    require(json.dumps(plan["networks"], sort_keys=True) == json.dumps({"private": {"internal": True}})
            and plan["volumes"] == {"data": {}}, "private project resources required")
    require(set(plan["services"]) == SERVICES, "unexpected service inventory")
    extra = {
        "database": {"volumes": ["data:/var/lib/postgresql"]},
        "thingsboard": {"depends_on": ["database"], "environment": {
            "TB_SERVICE_TYPE": "monolith", "TB_QUEUE_TYPE": "in-memory", "LOAD_DEMO": "false"}},
        "identity": {"depends_on": ["keycloak"]},
        "keycloak": {},
    }
    for name, spec in plan["services"].items():
        expected = {
            "platform": "linux/amd64", "networks": ["private"], "restart": "no",
            "cap_drop": ["ALL"], "security_opt": ["no-new-privileges:true"],
            "mem_limit": {"database": "2g", "thingsboard": "4g"}.get(name, "1g"),
            "cpus": 1, "pids_limit": 256, **extra[name],
        }
        require(json.dumps(spec, sort_keys=True) == json.dumps(expected, sort_keys=True),
                f"{name} differs from the proposed offline plan")
    require(set(lock) == {"platform", "selected", "candidates"}
            and lock["platform"] == "linux/amd64" and lock["selected"] == {},
            "no runtime image has local admission")
    candidates = lock["candidates"]
    require(set(candidates) == SERVICES, "incomplete image inventory")
    for name, status in (("database", "standalone-image-required"),
                         ("keycloak", "qualification-required"),
                         ("identity", "application-image-required")):
        require(candidates[name] == {"status": status}, f"unexpected {name} selection")
    tb = candidates["thingsboard"]
    require(set(tb) == {"index", "manifest", "status"} and tb["status"] == "hold-no-start",
            "TB hold must remain in force")
    require(re.fullmatch("docker[.]io/thingsboard/tb-node@" + DIGEST, tb["index"])
            and re.fullmatch(DIGEST, tb["manifest"]), "exact TB digest pair required")
    # Immutable pair from the #75 assessment. A new candidate needs fresh review.
    require(tb["index"] == "docker.io/thingsboard/tb-node@sha256:3795fa72d86f8cf7908f532a742447fb18a2cbb7a69d9438f87f2a0ef233c4fc"
            and tb["manifest"] == "sha256:73c83bf8e30f37c5fbe5b84a3427c262f2790326ff4324b71b67a89911ad07af",
            "TB candidate differs from the assessed image")


def blockers(lock, engine, expires, now):
    # An operator-supplied deadline can add a blocker. It cannot grant approval.
    reasons = ["No reviewed local execution receipt or launcher"]
    if engine not in ENGINES:
        reasons.append("Unknown or unspecified local engine")
    if expires is None or expires.tzinfo is None or expires <= now:
        reasons.append("Missing, ambiguous or expired operating window")
    for name, item in sorted(lock["candidates"].items()):
        reasons.append(f"{name}: {item['status']}")
    return reasons


def cleanup_plan(project, recorded, observed):
    """List matching container IDs for review only. Never include volumes."""
    require(re.fullmatch(r"edgepulse-[0-9a-f]{32}", project), "invalid owned run name")
    require(isinstance(recorded, list) and recorded and len(set(recorded)) == len(recorded)
            and all(re.fullmatch(r"[0-9a-f]{64}", cid) for cid in recorded),
            "exact unique recorded container IDs required")
    require(isinstance(observed, list), "container inventory required")
    matches = set()
    for obj in observed:
        labels = obj["labels"]
        cid = obj["id"]
        owned = labels.get("com.docker.compose.project") == project
        if not owned and cid not in recorded:
            continue
        require(owned and obj["kind"] == "container" and cid in recorded and cid not in matches
                and labels.get("com.docker.compose.service") in SERVICES, "ownership mismatch")
        matches.add(cid)
    require(matches == set(recorded), "missing recorded container")
    return sorted(matches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readiness", action="store_true", help="exit nonzero while use is blocked")
    parser.add_argument("--engine", choices=sorted(ENGINES))
    parser.add_argument("--expires", type=datetime.fromisoformat)
    parser.add_argument("--cleanup-plan", type=Path, help="redacted inventory JSON, preview only")
    args = parser.parse_args()
    try:
        model = read(ROOT / "compose.yaml")
        lock = read(ROOT / "images.lock.json")
        validate(model, lock)
        print("Offline plan valid. Runtime BLOCKED. No engine contacted.")
        for reason in blockers(lock, args.engine, args.expires, datetime.now(timezone.utc)):
            print("-", reason)
        if args.cleanup_plan:
            data = read(args.cleanup_plan)
            for cid in cleanup_plan(data["project"], data["recorded"], data["observed"]):
                print("Review only, owned container", cid)
        return 2 if args.readiness else 0
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        print("Invalid plan, lock or ownership inventory. Runtime BLOCKED.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
