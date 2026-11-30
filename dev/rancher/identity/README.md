# Identity-only Rancher Desktop rehearsal

Local functional test of the existing identity walking skeleton. It is not a
production image, Kubernetes deployment, database integration or milestone
receipt. The test uses real loopback REST and TCP gRPC inside one container.
No host port is published and container networking is disabled.

**Status: prepared, blocked before execution.** The proposed Temurin OCI image
has fourteen blocking vulnerability findings and is not admitted by the
licence gate. `runtime.yaml` intentionally says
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

`runtime.yaml` proposes official Temurin `21.0.13_9-jdk-alpine-3.24`, published
2026-11-05T23:18:25.641185Z and eligible after 2026-11-19T23:18:25.641185Z.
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

The first complete Linux scan, [run 46508572853](https://github.com/amazen33/EdgePulse/actions/runs/46508572853),
found one fixable Critical (zlib CVE-2026-4738) and thirteen fixable High
package findings on this exact candidate. It cannot be executed or admitted
on the strength of a licence decision alone. Select and scan a fixed,
cooled-off runtime before resuming; do not create an exception for this test.
