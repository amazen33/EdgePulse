# Identity-only Rancher Desktop rehearsal

Local functional test of the existing identity walking skeleton. It is not a
production image, Kubernetes deployment, database integration or milestone
receipt. The test uses real loopback REST and TCP gRPC inside one container.
No host port is published and container networking is disabled.

## Quarantined zlib remediation

The owner authorized a hosted-CI rebuild on 2026-12-01. `Dockerfile` and
`zlib-remediation.lock.json` pin the existing upstream image and Alpine's
signed zlib 1.4-r0 APK. Only the APK installer runs during the network-disabled
build. The workflow does not run Java, a service or the local rehearsal.

The new `Identity runtime remediation` workflow saves the resulting image,
checks its config and every layer, runs pinned Syft/Grype and requires zero
Critical findings, zero fixable High findings and zero KEV matches. Native
APK signature verification remains enabled. It uploads an image artifact
only after those checks pass; evidence is retained even on failure. This
quarantined candidate does not replace the currently blocked upstream input
or any required repository gate.

[Run 46529007639](https://github.com/amazen33/EdgePulse/actions/runs/46529007639)
passed the real build and pinned scan. The derived archive contains zlib
`1.4-r0`, with **zero Critical, zero fixable High and zero KEV findings**;
74 non-blocking findings remain visible. No exception was used. The retained
[candidate record](derived-runtime.candidate.json) freezes that exact image,
archive, source commit and GitHub artifact IDs rather than silently selecting
whatever a later rebuild produces. Its full image ZIP and inner tar hash
were verified without loading or running it.

The image upload completed at 2026-11-30T22:40:33.7181033Z. To avoid truncating
publication evidence, its conservative clock starts at 22:40:34Z. Fourteen
complete days end **2026-12-14T22:40:34Z / 2026-12-15T00:40:34+02:00 Cairo**.
This later candidate clock governs any future selection; the old upstream
December 4 cutoff cannot be reused. Fresh scans and formal admission are
still required before use. The current upstream selector remains unchanged
and blocked; the derived archive is not yet selected or admitted.

Syft leaves the `openjdk` and `jrt-fs` licence arrays empty. The candidate
record preserves that gap and adds separate primary-source evidence: the
actual image's GPL/Classpath licence-file hashes match the binary's reported
upstream source commit, and the bundled JAR has a recorded hash/source link.
The SBOM is not rewritten. This supports review of a proposed licence record;
it does not replace owner sign-off or the licence gate.

[The OCI test-tool licence proposal](../../../docs/adr/XXXX-proposed-oci-test-tool-licence-admission.md)
awaits an owner decision by exact SHA-256. No new policy or admission is
activated by preparing it. A rebuilt image also needs its own publication
record and full cooling-off; it cannot inherit its parent's release clock.

**Status: prepared, blocked before execution.** The updated Temurin OCI image
still has one blocking Critical in zlib, is cooling off until
2026-12-04T18:10:33.532954Z and is not admitted by the licence gate.
`runtime.yaml` intentionally says
`admission: pending`. The local runner also requires all five existing GitHub
checks to pass on the exact source commit; it has no bypass option.

## Fixed scope

- Identity application classes and resolved runtime dependencies only.
- Twelve synthetic cases: signed admin, query viewer, missing/malformed token,
  untrusted signature, expired token, wrong issuer/audience/client,
  cross-tenant request, ungranted tenant caller and empty subject.
- Each case checks HTTP and real TCP gRPC, without a fake verifier in the
  application. A fresh in-memory RSA key and loopback JWKS fixture provide
  signed test tokens. No private key or bearer token is written to an artifact.
- REST correlation IDs must be fresh and replace the untrusted inbound value.
  gRPC correlation propagation is unimplemented and is not claimed.
- No TB, PostgreSQL, kind, Cilium, cluster, lab or WSL command. No persisted
  grants, real IdP or production-security acceptance is claimed.

## Artifact and guards

The read-only `Identity rehearsal artifact` workflow builds with the existing
pinned CI JDK/Maven and `mvn -B -f pom.xml verify`, compiles the probe, and
uploads `payload.zip`. It does not execute an OCI image. The source commit,
proposed image and every payload file are hash-bound in the manifest.

The proposed local invocation, **after admission and green checks**, is:

```powershell
python tools/ci/identity_rehearsal.py run --run-id <successful-artifact-run>
```

The runner verifies the exact GitHub commit, artifact digest and payload hashes,
the complete 14-day image cooling-off, and the existing Rancher Desktop Moby
Linux endpoint with Kubernetes disabled. It changes no desktop settings.

The container has an arbitrary numeric UID, no capabilities, no new privileges,
a read-only root and payload, one temporary in-memory filesystem, no network,
no port mapping and bounded CPU/memory/process counts. Readiness is limited to
60 seconds; image pull and execution share a 15-minute bound. Cleanup is
limited to the exact randomly named/labeled container. No shared volume or
other workload is removed. The redacted result stays under the ignored
`target/identity-rancher-rehearsal/` directory.

## Runtime image decision

At the owner's request on 2026-11-30, `runtime.yaml` proposes official Temurin
`21.0.13.1_2-jdk-alpine-3.24`, published 2026-11-20T18:10:33.532954Z and
eligible after 2026-12-04T18:10:33.532954Z (20:10:33.532954 Africa/Cairo).
The separate owner hold blocks the entire December 4 Cairo calendar day:
`ownerNotBefore: 2026-12-04T22:00:00Z`, or December 5 at 00:00 Cairo. All
licence and vulnerability conditions remain independent blockers.
The repository's compiler/CI JDK pin stays unchanged. The proposed runtime
is a newer Java 21 security patch and has an Alpine userspace; neither is
silently promoted to the product runtime baseline.

The JDK's licence is GPL-2.0-only WITH Classpath-exception-2.0. The existing
licence checker admits the registered Temurin **binary** as a `build-tool`,
but rejects `oci-image` in that class as `Unsupported build-tool ecosystem`.
Calling this container a harness does not grant ADR 0028 classification.

Owner review must choose an admissible runtime or authorize a narrowly guarded
OCI test-tool policy amendment. No exception, policy, ladder, accepted ADR or
existing licence admission is changed by this preparation. Image SBOM and
vulnerability scans remain strict ADR 0014 checks.

The superseded `21.0.13_9-jdk-alpine-3.24` candidate's first complete Linux
scan, [run 46508572853](https://github.com/amazen33/EdgePulse/actions/runs/46508572853),
found one fixable Critical (zlib CVE-2026-4738) and thirteen fixable High
package findings on its old digest.

The updated image's completed [Linux scan 46519705718](https://github.com/amazen33/EdgePulse/actions/runs/46519705718)
confirms Temurin `21.0.13.1+2-LTS`. OpenSSL/libcrypto3/libssl3 `3.5.9-r1` and
libfontenc `1.1.10-r0` clear all thirteen previous High blockers. zlib remains
`1.3.2-r1`, so Critical CVE-2026-4738 still blocks; the scanner reports
`1.4-r0` as the fixed package version. The updated digest has 75 findings and
zero KEVs, with exactly that one blocker. This is a candidate-only reduction;
main and the 64 existing exceptions are unchanged. Execution still requires
a fixed, cooled-off and admitted runtime; do not create an exception for this
test.
