# MS3 first start of ThingsBoard on Twinfra, 3 December 2026

**Hold startup. Owner decision pending.** The owner authorized preparation
and review. This proposal grants no execution permission, changes no
exception and accepts no milestone. Merging these notes would leave the
hold in place.

## Decision for the owner

Prefer a qualifying upstream ThingsBoard CE 4.3.1.x patch that removes the
blockers. While waiting, prepare the two [image promotions](IOT-WO-08-promotion-review-2026-12-03.md)
and collect the missing MS3 evidence. Keep the existing EdgePulse Java and
Spring baseline. [ADR 0020](../adr/0020-tb-ce-operational-core.md) keeps TB
unforked. Replacing bundled JARs would require a separate architecture
decision, maintenance owner and parity evidence.

Consider a bounded Twinfra development run only if the remaining risk can
be documented and accepted under the applicable policies. If it cannot,
wait for a qualified release. The cost is a delayed live integration.
This avoids committing EdgePulse to maintaining a modified TB distribution.

### What the existing approval permits

[A-9](https://github.com/amazen33/EdgePulse/blob/afc95726f5a4a43cc312468983b48f506ffb5a9b/security/evidence/vulnerability-exceptions/tb-4-3-1-9-tomcat-2026-11-28.md)
is approved for the specified **unstarted** 4.3.1.9 image only. It is
inactive on the reviewed main commit. The current A-5 and A-8 rows cover
the old digest under the same startup restriction. Starting TB anywhere
voids the relevant rows, including an initialization job or rehearsal.
The old PostgreSQL A-7 rows also prohibit deployment of that image.

The existing promotion procedure retires A-5 and A-8 and, where still
valid, activates A-9 with TB stopped. Keep the inactive proposal as historical evidence.
If active, A-9 must cease to be relied on **before** startup. Preserve its
receipt and retire the active copies through a reviewed change with valid
replacement dispositions for every continuing blocker. If proposing a
direct alternative to that promotion sequence, obtain an explicit change
to the reviewed plan first. Never edit A-9 into a runtime waiver.

### Keep promotion separate from deployment

Before merging either pin change, confirm with the hosting owner that
nothing will automatically apply the changed chart during the hold.
Record the reviewed source revision, effective overrides and reconciliation
status, or evidence that there is no consumer. If the effect of a merge
is uncertain, hold the promotion until the owner can establish separation.

On the reviewed base, [chart defaults](../../charts/edgepulse-thingsboard/values.yaml)
enable TB and disable only the optional initialization job. The
[workload template](../../charts/edgepulse-thingsboard/templates/workload.yaml)
can still render a one-replica Deployment. The
[database template](../../charts/edgepulse-thingsboard/templates/database.yaml)
renders a CNPG Cluster independently. The [Twinfra values](../../charts/edgepulse-thingsboard/values-twinfra.yaml)
override storage only. These files describe possible effects of applying
the chart. No live reconciliation state has been verified.

## Advisory record for the owner

Scope is the [reviewed 4.3.1.9 image and platform manifest](IOT-WO-08-promotion-review-2026-12-03.md)
and its bundled Tomcat 10.1.61. These are the published [Apache ratings](https://tomcat.apache.org/security-10.html)
and the [recorded candidate results](https://github.com/amazen33/EdgePulse/pull/75).
The package abbreviations below mean `tomcat-embed-core` and
`tomcat-embed-websocket`. The candidate column is historical.

| Advisory | Package | Advisory subject | Apache | Candidate | A-9 | Development applicability |
| --- | --- | --- | --- | --- | --- | --- |
| CVE-2026-116561 | core | Jakarta Authentication | Low | Critical | Yes | Undetermined |
| CVE-2026-118028 | core | RewriteValve | Important | Critical | Yes | Undetermined |
| CVE-2026-106012 | core | Servlet forwarding and role references | Low | High | Yes | Undetermined |
| CVE-2026-116600 | websocket | OpenWebBeans integration | Important | High | Yes | Undetermined |
| CVE-2026-116830 | core | HTTP/2 | Important | High | Yes | Undetermined |
| CVE-2026-117517 | core | Follow-up to CVE-2026-25854 | Low | High | Yes | Undetermined |
| CVE-2026-118233 | core | HTTP upgrade | Low | High | Yes | Undetermined |
| CVE-2026-118436 | core | CGI servlet | Moderate | High | Yes | Undetermined |
| CVE-2026-121649 | core | ExpiresFilter caching | Important | Unknown | No | Undetermined |

The two rating systems serve different purposes. Keep the existing gate
rating and record any discrepancy, particularly for CVE-2026-116561.
Unknown was the earlier scanner value for CVE-2026-121649. It has no A-9
row. Reassess it on current evidence and stop for a separate disposition
if it blocks. Do not add CVE-2026-76183 to the eight approved rows. Review
the full advisory set and exact image for each replacement.

**Evidence still missing for every runtime disposition.** Record each
advisory's current status, exact package and digest, first-seen date,
reviewed evidence reference, effective configuration revision, limits of
the evidence, residual risk, accountable reviewer and dated disposition.
Separate packaged defaults, intended deployment settings and live
observations. None of these rows has verified live evidence here.
Undetermined remains open. Network isolation alone cannot close a row.

Apply [ADR 0014](../adr/0014-supply-chain-scanning.md), including recorded
JVM reachability evidence, per-severity lifetime limits and KEV blocking.
Each Critical requires individual evidence and fresh owner approval.
A review conclusion alone cannot suppress a gate result. Preserve the
original clocks. A new name for the same risk cannot extend December 23.

## Proposed review sequence

The two decisions below are proposed safeguards for this development run.
They have no effect until reviewed and adopted. Existing policy and the
owner's authority over all live actions remain in force.

### 1. Whether to permit a limited first start

**Pending.** First supply the following evidence without starting TB.

| Requirement | Current evidence or outstanding owner action |
| --- | --- |
| Twinfra hosting | Obtain WO-39 merge and application receipts, plus the owner's day-one admission spike acceptance. Neither was verified in this review. |
| Chart and admission | The [chart location](../../charts/edgepulse-thingsboard/README.md) exists on main. Its Twinfra values are static. Require reviewed staging, image locks, generated Argo CD Application, applicable Twinfra admission checks and OpenShift-compatible render results. |
| Images | Bind both admitted index and platform digests, final commits, current complete reports, licence decisions and approved ledger state. Bring forward all material residuals, including report-only findings. No KEV exception. |
| Database | Confirm support for the selected PostgreSQL major against the exact TB release. If unsupported, use the separately qualified CNPG route in the work order. Leave the platform database unchanged. |
| Environment | Owner confirms capacity and namespace. Limit the proposal to one monolith replica in `edgepulse-dev` on `cairo-1`, external CNPG, in-memory queue, at most 4 GiB for TB and 2 GiB for PostgreSQL. Record restart loss of in-flight queue data. |
| Access and data | Require default-deny ingress, laptop loopback port-forward only, no public or device exposure, synthetic tenants and data only. The owner creates `edgepulse-tb-api-key` through standard input. Store references and redacted evidence only. |
| Operating limits | Record the approved manifests, operator, exact UTC start and stop times, expiry enforcement, monitoring responsibility and authority to stop and prevent restart. Bounds cannot exceed applicable approvals. |

The owner must explicitly identify the final reviewed decision and its
hash, permitted actions, residual risks, expiry and stop authority. Link
the receipt to the reviewed change and reconcile the active ledger before
any first start. Obtain the separate live action authorization. If a
policy change is necessary, resolve it through the appropriate decision
process first. No start is permissible while evidence required in advance
is missing. Do not use a trial run to obtain that evidence.

If granted, limit the initial authorization to the named initialization
and verification window. Capture only the permitted operational evidence.
Keep staging, pilot, production, kind and other images outside its scope.
Do not let a controller silently restart the workload after the window.

### 2. Whether to continue the MS3 development run

**Pending the first decision and actual observations.** Require review of
the observed image identities, controls, configuration and discrepancies.
If evidence is inconclusive, end the run. Continued use needs its own
recorded scope and time limit. No automatic continuation or extension.

At expiry, a KEV match, unexpected exposure, image or policy drift, failed
control or lost monitoring, the designated operator must stop the run,
prevent restart through the approved Twinfra procedure, retain redacted
evidence and notify the owner. Reassess when a qualifying fixed upstream
image appears. Never revert to an image whose exceptions prohibit startup.

### Decision record to attach to each request

| Field | Status at this review |
| --- | --- |
| Decision and authorized actions | Pending. Record hold, decline or the exact permitted actions. |
| Immutable inputs and ledger | Candidate references only. Supply merged commit, manifests, effective settings hash and applicable dispositions. |
| Evidence and remaining risk | Supply links, independent review, unresolved items and a named risk owner. |
| Operating window | Unset. Record UTC bounds, operator, stop mechanism and evidence of shutdown. |
| Owner receipt | Absent. Retain dated quoted approval bound to the final proposal SHA-256 and the separate live authorization. |

An empty or pending field grants no permission.

## MS3 evidence after authorization

[IOT-WO-04 Amendment 2](IOT-WO-04-tb-ce-core-on-twinfra.md) retains the
following receipt obligations. Keep unavailable items explicitly blocked.

- Record Keycloak login and claim mapping, including whether role mapping
  works. Keep the EdgePulse tenant and authorization design separate.
- **a–c.** Record stock Kafka node validation, import-safe chain acceptance
  and synthetic telemetry and attribute behavior with and without that
  chain. The live Kafka event path belongs to MS5.
- **d.** Record credential storage facts at schema level only. Exclude values.
- **e.** The older 3.x upgrade exercise and any intermediate images need
  their own admission and authorization. A single 4.3.1.9 decision cannot
  cover them. Record each supported step, duration, counts and MR-7 digests.
- **f.** Record the authorized manual database dump and laptop restore,
  with reconciled counts. Use synthetic data and retain no dump in Git.
- **g.** Record historical import rates at one, four and eight clients under
  the import-safe chain.

Keep the Twinfra receipt pending until the evidence and owner tester
sign-off exist. Local rehearsal cannot substitute for that receipt.
Production readiness and stable release acceptance remain separate.

[MS1 Part D](IOT-WO-02-gates-and-runtime-baseline.md) can proceed in parallel
with formatting, static analysis, coverage ratchet, planted violations and
its own owner receipt. [#78](https://github.com/amazen33/EdgePulse/pull/78)
remains a separate identity test-tool admission. Neither track supplies TB
runtime permission.
