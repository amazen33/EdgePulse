# Proposed: identity-only Rancher Desktop functional rehearsal

**Status:** Proposal; the owner authorized an identity-only deployment/test in
chat on 2026-11-30. The owner then requested the Java patch update. Actual
execution remains blocked by the updated image's remaining Critical zlib
finding, cooling-off and licence admission. This document does not approve a
new policy decision.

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

### Owner direction on 2026-12-01

The owner requested remediation of zlib 1.3.2-r1 / CVE-2026-4738, formal
sign-off before relying on the proposed OCI test-tool licence rule, and no
promotion until after December 4. The new hosted-CI-only remediation recipe
uses the signed zlib 1.4-r0 APK, SHA-256
`7b05bc778b8b25cd880835b40114182bd4d1581717504d0129c810c0a14291cb`.
The installer runs with build networking disabled and signature checks on;
no application is run. Its strict candidate scan must prove zero Critical,
zero fixable High and zero KEV findings. The verified result is below.

The active upstream image stays blocked until a remediated artifact is
properly selected and admitted. The rule in
[the proposed OCI licence ADR](../adr/XXXX-proposed-oci-test-tool-licence-admission.md)
is **not approved or activated**. The current licence register, policy,
exceptions, ladder and accepted ADRs are preserved.

The existing upstream age boundary is December 4 at
18:10:33.532954 UTC / 20:10:33.532954 Cairo. `ownerNotBefore` separately holds
through December 4 in Cairo, ending at December 4 22:00 UTC / December 5
00:00 Cairo. A new rebuilt image must have its own auditable publication
and fourteen-day clock, so its real eligibility may be later. No candidate
is promoted merely because the upstream cutoff elapses.

### Verified quarantined rebuild

[Run 46529007639](https://github.com/amazen33/EdgePulse/actions/runs/46529007639)
on source `6e6b3982e5979ef93c8be71766cf72a1916683dc` succeeded. The native
APK installer accepted the pinned signed package, and the archive's config
and every layer were checked before pinned Syft/Grype scanned it. zlib is
**1.4-r0**, with **zero Critical, zero fixable High and zero KEV findings**,
and 74 total findings retained. No exception was used. Other reviewed
packages, including Temurin 21.0.13.1+2-LTS, retain their expected versions.

The [frozen candidate record](../../dev/rancher/identity/derived-runtime.candidate.json)
contains the exact source, inputs, image/archive identities, publication,
pending policy hash and artifact IDs. Key SHA-256 values:

- Built image ID: `sha256:4a943fcf81d34b91a708cb16ee23e0bc1c3534683035fe8adc8ddffbdd8ef2ba`.
- Image artifact `15431521032` ZIP: `556ab74ea4c53e5d610a8f7b4c79613c17910aa147f804487b34c3d10888f084`.
- Inner Docker archive: `3716bf55429223857b343527a34b9cb263389075a25368a1f5fb416b2b93a08d` (372,313,088 bytes).
- Evidence artifact `15430014735` ZIP: `fb37e91cdef841520ae61d8ebbf0066fdf43e4f48d2570ae3387e06c00715fa5`.
- Derived Syft JSON: `f3904a675ccfafc2dee299b19ed24bdc2340ef6d7c1951644a4826eac66b5345`.

Both the full published image ZIP and its inner archive were downloaded and
hash-verified without loading the image. An independent read-only source
review reported no confirmed findings; it is not owner policy approval or
runtime acceptance.

Syft's `openjdk` and `jrt-fs` licence observations are empty. Separate manual
evidence was gathered without rewriting the scanner output: the scanned
image's three GPL/Classpath licensing files hash-match the actual reported
source commit `8799347eca78943c35c07c3b1842df37f0467f11`. The retained candidate
record includes those exact files, upstream URLs/hashes and the bundled
`jrt-fs.jar` hash/source header. These are proposed primary-source inputs to
the later full admission record, not approval of a licence class.

The artifact API records 2026-11-30T22:40:33Z, but the job log records
successful finalization/upload at 22:40:33.7179800Z / 22:40:33.7181033Z.
Use the next whole second, **2026-11-30T22:40:34Z**, as the conservative
publication bound. Its fourteen-day cutoff is therefore
**2026-12-14T22:40:34Z / 2026-12-15T00:40:34+02:00 Cairo**. The image artifact
is retained until December 30; a fresh scan is required before any later use.

The derived image remains quarantined and unselected. The current upstream
selector still fails on its zlib Critical, and the repository licence gate
still rejects its unregistered OCI input. These failures are not hidden by
the passing candidate-only workflow. Formal sign-off on policy SHA-256
`c6b5d584588964defc1a29d6739eb2fbdfa37980e4f091ff142de4d58a243312`, a complete
artifact admission record, validated built-archive wiring, all required
gates and the later cutoff remain required. No service or local rehearsal
was run, and no policy or exception was activated.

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

## Updated Java 21 candidate on 2026-11-30

The owner requested the update to the latest Temurin Java 21 patch. Official
[upstream release metadata](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2)
identifies `21.0.13.1+2`, published 2026-11-18T15:41:19Z. The proposed
`21.0.13.1_2-jdk-alpine-3.24` image is a separate publication:

- Index digest: `sha256:c07bb82e004a166b5d3d63b84ad70e2e822f228505e2e0c0b8dfdc2890d22f13`.
- Linux/amd64 child: `sha256:2537ea1d5dea808ac260397dccf99d1c98b386677bb316a7c8554c504d232645`.
- [Docker Hub publication metadata](https://hub.docker.com/v2/namespaces/library/repositories/eclipse-temurin/tags/21.0.13.1_2-jdk-alpine-3.24): 2026-11-20T18:10:33.532954Z.
- Fourteen complete days end 2026-12-04T18:10:33.532954Z, or 20:10:33.532954 Africa/Cairo.

The strict image inventory and artifact manifest now bind this updated digest.
The CI/compiler pin stays Temurin 21.0.12.1+1; this is a test-runtime candidate
update. `admission` remains `pending`. No current finding reduction is claimed
without the new exact-digest Linux scan described below. The later historical
section belongs to the superseded candidate and remains preserved as such.

### Updated image: verified Linux scan and package proof

[Run 46519705718](https://github.com/amazen33/EdgePulse/actions/runs/46519705718)
completed its full scan and wrote `report.json` for code head
`21775f0d5e87aff2f932d094861b377a413e6fc9`, tested merge
`ed06dca6a367341d88faaa7e800963c3f21d1d2b`. The image SBOM identifies
OpenJDK/Temurin `21.0.13.1+2-LTS` on Alpine 3.24.4. The gate failed on exactly
one Critical, with no new fixable High blocker and no KEV:

| Package | Observed version | Result versus superseded candidate |
| --- | --- | --- |
| libcrypto3, libssl3, openssl | 3.5.9-r1 | Twelve previous High identities absent |
| libfontenc | 1.1.10-r0 | One previous High identity absent |
| zlib | 1.3.2-r1 | Critical CVE-2026-4738 remains; fixed version 1.4-r0 |

The current candidate has 75 findings versus 94 on the prior image; blocking
identities fall from fourteen to one. All thirteen former High blockers are
absent from the new report. The full report has 1,562 findings, 64 excepted,
one blocked and zero KEVs. This is scan-verified candidate evidence only; it
does not remove anything on main or authorize execution.

The Grype database was built at 2026-11-30T06:29:54Z; the KEV catalogue is
2026.11.30. Verified scan artifact ID: `15426403178`. SHA-256 values:

- GitHub artifact ZIP: `75e83af3042918b2eae84755b5855c26aa7d9437be99359bb47a170b305f09b2`.
- Candidate Syft JSON: `cfb365bec8abdf5c480dc7455ac1bd445393a5a4d48f81c3d0cabd12f4382a50`.
- Candidate CycloneDX JSON: `e3085294fa8505d782e4ecb26dfd6f6619198fdd858e8cbc0cda7e5d4fcddfd5`.
- Complete report JSON: `7e2bf97a4cdd0d2496e8dd958c3f3368755aee515206c64ae6012bc3f4ac40cb`.

[Artifact run 46519705600](https://github.com/amazen33/EdgePulse/actions/runs/46519705600)
passed the unchanged 214 identity and 61 contract tests and all 18 rehearsal
guard tests. Artifact `15427095803` has ZIP SHA-256
`96c620ed96d3453bceab34637bf38efa48ccd7e7699f7f5efb12eda53d25955b`;
the inner payload SHA-256 is
`965a1c26c89139e9fa0ed5ed434b0fcc9ea4120cbda92b51a4d97dde7ff66d04`.
All 150 payload file hashes verify and the application/probe files match
the prior verified artifact from `d10fbde`. The new image was scanned, not
executed; no local functional test is claimed.

## Superseded candidate: complete Linux scan evidence on 2026-11-30

[Run 46508572853](https://github.com/amazen33/EdgePulse/actions/runs/46508572853)
completed scanning and wrote `report.json`; the gate failed. Its PR source
head is `eba0c99d55f54393ff68f140464f8a66e91675bf` and its tested merge commit
is `daab352e6e5172baca36f112b8aa0ac6ee08821c`. The exact proposed Temurin
digest has 94 findings, no KEV and fourteen blockers. No other target blocks
in that report; 64 existing exceptions remain unchanged.

| Vulnerability | Severity | Installed package(s) | Required fixed version | Blocking identities |
| --- | --- | --- | --- | --- |
| CVE-2026-4738 | Critical | zlib 1.3.2-r1 | 1.4-r0 | 1 |
| CVE-2026-95692, CVE-2026-107496, CVE-2026-95691, CVE-2026-88823 | High | libcrypto3, libssl3, openssl 3.5.9-r0 | 3.5.9-r1 | 12 |
| CVE-2026-109908 | High | libfontenc 1.1.9-r0 | 1.1.10-r0 | 1 |

Grype's database was built at 2026-11-30T06:29:54Z; the KEV catalogue is
2026.11.30. Verified artifact ID: `15422910565`. SHA-256 values:

- GitHub artifact ZIP: `5b6e55a44691b2abf6125c8b5d3dabf4d9f36665409e06da2ee9db23a0e00983`.
- Candidate Syft JSON: `fb35109b190cacef8ca54e5ced935204dd8a5d4ef61f3efd46ca255f31883a6b`.
- Candidate CycloneDX JSON: `0d29123bf3e4335c416b9825ac3f48c062c363dc30f41493e20fb95975bbda77`.
- Complete report JSON: `74c960a54e17180ad67a8667865b0cf251a09019c9e6de3623ff8481c2c92d14`.

These are failed-gate scan evidence, not runtime approval or a successful
functional test. A fixed runtime must pass cooling-off and a fresh full scan.
A licence-policy decision cannot waive these findings. Do not add an exception
or alter a gate to execute this candidate.

[Artifact run 46509639633](https://github.com/amazen33/EdgePulse/actions/runs/46509639633)
successfully built source `4f79ac1ac9aef2412715bf8e66f3a3759223eeee` with the
unchanged Temurin 21.0.12.1 CI pin. Maven passed 214 identity and 61 contract
tests; all 18 rehearsal guard tests passed. The probe compiled but did not
execute. Artifact `15421409369` has ZIP SHA-256
`4f890066fbd25c295138cbd70f81853dcda5126d0ec7c39c8f0aa73864e816f9`;
its inner payload SHA-256 is
`6e15de276fb584676f84a6cdbe99e1fb84b917802799dfebbfc44be8ce907659`.
All 150 payload file hashes were checked, including the 60 resolved runtime
JARs. Application resources match the tracked source bytes; generated Protobuf
sources and test-framework JARs are absent. Every later source revision needs
its own successful artifact run before execution.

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
