# ADR (proposed): Narrow OCI test-tool licence admission

**Status:** Proposed. No policy sign-off has been received; no new licence
admission is authorized by this document.
**Date:** 2026-12-01, Africa/Cairo.
**Decider:** Owner. Codex prepares the proposal and evidence; it cannot approve
the rule, its own PR, or a runtime admission.
**Amends if accepted:** ADRs 0024–0026 for a mechanically isolated OCI
test-tool input only. Accepted ADR text, the licence ladder, ported schemas,
shipped-component rules and ADR 0014 vulnerability gates remain unchanged.

## Context

The owner authorized an identity-only Rancher Desktop rehearsal in PR #78.
The existing licence checker permits reviewed Temurin binaries as build tools
but rejects OCI images in that class. Calling an image a disposable harness
does not give it ADR 0028 status. The owner requested formal policy sign-off
before relying on newly admitted OCI test tooling.

The latest official Temurin 21.0.13.1+2 Alpine image still contains zlib
1.3.2-r1, blocked by Critical CVE-2026-4738. The owner separately authorized a
quarantined rebuild with Alpine's signed zlib 1.4-r0 APK, plus fresh pinned
Syft/Grype evidence. That build/scan authorization does not authorize a Java
application run, local rehearsal, registry publication or licence admission.

## Proposed decision

### 1. Exact, test-only OCI scope

Allow ADR 0026's existing build-tool licence families to be evaluated for an
**explicitly reviewed, immutable OCI test-tool artifact** only when all of
these conditions are proved mechanically:

- The complete image identity, Linux/amd64 platform, source recipe commit,
  upstream image digest, package hashes, archive hash and publication evidence
  are recorded. Mutable tags alone never identify the admitted artifact.
- References are limited to `dev/rancher/identity/`, its named CI/launcher
  code, and licence/security evidence. No chart, Argo CD Application, shipped
  image, product package, deployment manifest or runtime classpath may depend
  on this tool as a delivered platform component.
- The tool image carries only the reviewed JDK/OS composition. Application
  payloads are separately hashed read-only inputs; the tool is not shipped as
  an EdgePulse product image.
- Hosted jobs have `contents: read`, use fresh GitHub-hosted Linux runners,
  and receive no repository/environment secrets or production data. A
  job-scoped read-only GitHub token may fetch public CI/scanner evidence; it
  must not enter image layers, manifests, logs or retained evidence.
- Local execution requires the already authorized Windows Rancher Desktop
  Moby endpoint, Kubernetes disabled, no network/host ports, no capabilities,
  no new privileges, an arbitrary non-root UID, read-only inputs/root, bounded
  resources and cleanup restricted to the exact owned container.

This is not a generic permission for OCI build tools. Every artifact needs
its own reviewed input/admission record; a new digest or broader consuming
path fails closed until reverified.

### 2. Truthful composition and licence records

Keep the existing strict SPDX parser and OR election; retain all AND
obligations. The rule does not permit unknown, absent, AGPL, SSPL, BUSL,
Elastic, account-gated or proprietary licences.

An official unmodified image may record that fact. A derived image must
instead disclose that its **composition changed**; it must never claim to be
the unmodified upstream image or reuse the upstream image's identity. Its
JDK bytes must remain unmodified. OS remediation must use exact, upstream
signed packages, with native signature verification and a reviewed recipe;
the build must not use `--allow-untrusted`, rewrite APK metadata manually,
or obtain unpinned replacement dependencies.

The admission record must bind complete image SBOM/licence observations and
all input sources/hashes. No legacy baseline, legacy fingerprint, named
runtime licence exception or existing admission is borrowed or expanded.

Implementation, after approval, belongs in a separate EdgePulse adapter
around the existing checker. The original parser, ladder and schemas retain
their bytes. Unrelated components still traverse the original validation
path; an adapter must not filter an unregistered input out of inventory or
reinterpret an OCI artifact as a binary tool to avoid an unsupported class.

### 3. Strict vulnerability and built-artifact evidence

The exact remediated archive must pass current hash-verified Syft and Grype
checks with **zero Critical findings, zero fixable High findings and zero
KEV matches**. Freshness and package-version proof are required. Non-fixable
findings remain visible under existing ADR 0014 rules.

This rule does not add an ADR 0028 harness class, make fixed findings
report-only, add a CVE exception, change first-seen clocks or accept a stale
database. The unremediated upstream fallback stays blocked. A passing
quarantined-candidate check does not replace the repository's required gates.

If a built archive is later selected, use the existing supply-chain port's
validated `built-archive` precedent: verify the archive's config identity and
every layer, then scan the actual final filesystem. Record the upstream
build inputs and failed fallback honestly. Never label a modified archive
with its parent's immutable digest or silently fall back to the vulnerable
parent when the selected built archive is unavailable.

### 4. Cooling-off and explicit owner hold

The upstream image's full fourteen-day cutoff is
**2026-12-04T18:10:33.532954Z**, or
**2026-12-04T20:10:33.532954+02:00 Africa/Cairo**.

The owner's instruction to hold promotion until **after December 4** is
implemented conservatively as a separate hold through that Cairo calendar
day: **2026-12-04T22:00:00Z**, equivalent to
**2026-12-05T00:00:00+02:00 Africa/Cairo**. Satisfying image age does not
satisfy that later owner hold or licence/vulnerability conditions.

A rebuilt image is a new artifact. It must not inherit the parent's
November 20 publication date or backdate publication using a deterministic
image build timestamp. Before selection, record its first auditable
publication and immutable artifact/registry digest, then enforce fourteen
complete days from that publication as well. Promotion uses the latest of
the applicable cutoffs; it may therefore be later than December 5.

### 5. Formal activation boundary

Owner approval must explicitly identify this proposal's exact SHA-256 and
be retained as a linked, quoted receipt. A request to prepare or remediate
the image is not that approval. Independent review, PR/CI and human merge
remain separate requirements.

Until that receipt and the artifact's complete admission record are in
place, leave `admission: pending`, leave the active licence policy/register
unchanged, and do not run a Java application using the candidate. A green
candidate scan alone cannot activate this rule.

## Options and trade-offs

| Option | Benefit | Cost / limitation |
| --- | --- | --- |
| Proposed narrow OCI rule | Makes the isolated rehearsal reviewable without changing shipped-component licences | Requires a new owner decision, exact composition records, guards and a fresh artifact clock |
| Wait for an upstream fixed image | Avoids owning an OS remediation build | Upstream timing is uncertain; licence admission is still needed |
| Fully qualify a shipped/runtime image | Could support a later delivery order | Broader scope and full runtime criteria; unnecessary for this bounded test |
| Bypass the licence/CVE/cooling-off gates | None accepted | Rejected; contradicts the owner's requirements |

## Consequences and remaining actions

- The quarantined build and scan can demonstrate the zlib package fix;
  they do not demonstrate identity behavior, deployment or milestone acceptance.
- A derived composition creates maintenance and publication evidence duties.
- Obtain the owner's hash-bound policy decision, then implement and test the
  narrowly scoped adapter and complete the exact artifact's admission record.
- Verify every required gate and all applicable cutoffs before the separate
  local rehearsal. The agent must not approve or merge the PR.
