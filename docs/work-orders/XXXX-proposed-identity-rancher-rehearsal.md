# Proposed: identity-only Rancher Desktop functional rehearsal

**Status:** Proposal; the owner authorized an identity-only deployment/test in
chat on 2026-11-30. Actual execution remains blocked by runtime-image licence
admission. This document does not approve that new policy decision.

**Milestone/context:** MS1/MS3 preparation for EdgePulse, an IoT platform in
foundation development. Existing main is `6ea64b2701ae5162cb7f0309d3a9b13ab8386270`.
The service's role store is in-memory. This test cannot prove database
persistence, IdP integration, Twinfra integration or production readiness.

## Scope and acceptance

Use the existing Rancher Desktop Moby Linux engine, with Kubernetes disabled,
for one disposable, network-disabled identity test container. Use only
synthetic identities and fresh in-memory signing material. Do not start TB,
PostgreSQL, the paused kind node or other platform workloads.

The artifact workflow must compile/package the unmodified service and probe
using the existing pinned JDK/Maven. Existing Java, naming, release, licence
and supply-chain gates must all pass on the exact artifact commit before the
local runner can start anything. Twelve real HTTP/gRPC cases must pass;
readiness must occur in 60 seconds; the container phase is bounded to 15
minutes including image pull. Retain hashes, statuses and cleanup evidence,
without bearer tokens, private keys or raw application logs.

Intended files: `dev/rancher/identity/`, `tools/ci/identity_rehearsal.py`, its
negative tests and `.github/workflows/identity-rehearsal-artifact.yml`.
No production service source, accepted ADR, gate, schema, ladder, legacy
record or exception is changed. All changes go through PR/CI/human review.

## Preflight observations on 2026-11-30

- Worktree was clean before creating `codex/identity-rancher-rehearsal` from main.
- Rancher Desktop CLI is 1.24.0; settings specify Moby and Kubernetes disabled.
  The first Docker read timed out; a bounded retry with the same settings
  succeeded. The daemon identifies as `Rancher Desktop WSL Distribution`,
  Linux x86_64, Docker 29.5.3. No WSL distro was enumerated or entered.
- No Docker Desktop backend process was observed by the bounded process check.
- No application container has started. No desktop settings were changed.
- Official Temurin `21.0.13_9-jdk-alpine-3.24` index is
  `sha256:82801f9dcdcbad5a05082aba8c86d1da5b72ccb498e71318b1f91b5a477887b3`;
  Linux/amd64 child is
  `sha256:309c5603ff5523e0b85dac014e0edd03777e11646b330a11427af3a86204b5d2`.
  Docker Hub binds the exact index to publication on 2026-11-05T23:18:25.641185Z.
- A registry scan with the hash-verified pinned Windows Syft 1.52.0 failed on
  its known colon-in-cache-filename defect before writing a complete SBOM.
  This is not a successful image scan; the full Linux CI scan is required.

## Owner decision required before runtime-image admission

The checker currently rejects OCI `build-tool` components. The Temurin JDK
image cannot inherit the registered binary's licence admission, or ADR 0028's
limited harness classification, merely because the test is disposable.

Recommended decision for review: a separate, narrow amendment allowing an
explicitly reviewed OCI **test-tool** input under the existing build-tool
licence families, with mechanical scope guards: no shipped/chart references,
no privileged execution, host access, network or secrets, exact digest and
publication evidence, complete SBOMs, and unchanged strict vulnerability/KEV
gates. This would be a new owner decision; it is not implemented here.

Alternative: select and fully qualify another runtime composition that the
unchanged checker already admits. Do not reclassify the image or add a baseline
entry to make the gate pass. Keep `admission: pending` until the reviewed
decision and exact-image records are in place.

## Evidence and stopping rules

Record actual hosted build/scan results and any remaining blockers in this
PR. No local functional result exists until the guarded runner succeeds.
Stop on a non-green gate, new blocking finding, licence gap, dirty worktree,
wrong Docker endpoint, payload mismatch, leaked test credential or cleanup
failure. Do not disable a gate, widen an exception, switch engines, alter a
cluster or touch another workload to complete this rehearsal.

The resulting receipt is local functional evidence only, not MS3/MS7
acceptance. Database integration, Kubernetes conformance, independent-node
resilience, soak and real-environment acceptance require later authorized runs.
