# PostgreSQL and ThingsBoard promotion review, 3 December 2026

**Decision requested later.** Review the PostgreSQL change first. Prepare the
ThingsBoard change independently. Keep both services stopped under the
current exceptions. This review changes no active input or approval.

## What is on main

At [6ea64b2](https://github.com/amazen33/EdgePulse/commit/6ea64b2701ae5162cb7f0309d3a9b13ab8386270),
the [register](../../security/vulnerability-exceptions.json) has 64 rows.
The [December 3 nightly](https://github.com/amazen33/EdgePulse/actions/runs/47006857690)
passed against those pins. The [November 28 checklist](IOT-WO-08-promotion-preparation-2026-11-28.md)
from [#76](https://github.com/amazen33/EdgePulse/pull/76) remains the promotion procedure.
The assessments below supply newer candidate evidence. Neither changes the
register. **This review retires zero rows.**

| Decision on the reviewed base | Old rows removed | New rows active | Projected total |
| --- | ---: | ---: | ---: |
| Current pins | 0 | 0 | 64 |
| PostgreSQL promotion passes | 32 A-7 | 0 | 32 |
| Then TB promotion passes with the approved no-start bridge | 24 A-5 and 8 A-8 | 8 A-9 | 8 |

Recount at each merge. The last line assumes the remaining eight still
qualify for exactly A-9. It gives no permission to start TB. A changed
digest, advisory set or exception condition requires a fresh decision.

## PostgreSQL promotion PR

**Earliest eligibility is December 7 at 08:25:23 UTC / 10:25:23 Cairo.**
The [assessment](https://github.com/amazen33/EdgePulse/blob/4af7f1c1ff402faa9d057c63885b9c388d3cf5d1/security/evidence/iot-wo-08/cnpg-postgresql-18.7-202611230809-assessment-2026-11-28.md)
binds publication to November 23 at 08:25:23 UTC and records publisher
verification. The date in a build tag alone cannot establish eligibility.

| Input | Value |
| --- | --- |
| Assessment | [#77](https://github.com/amazen33/EdgePulse/pull/77) at `4af7f1c` |
| Current index | `sha256:b98ae0b74a12f20ccff32219be0e33fdd35c7e2e8e73c8bff9173f1128e167d1` |
| Candidate | `ghcr.io/cloudnative-pg/postgresql:18.7-202611230809-minimal-trixie@sha256:c8caac9817d2b5e5e66297a3ccf86d9fcbd68f097aa6cc00161d83f9635e88cc` |
| Reviewed linux/amd64 manifest | `sha256:8c0f28c097297a9b463606759d91ce7fc3d032c372f59ac094b0f8f923e5f2c9` |
| Assessment SBOM SHA-256 | `a7413ffdab5d01c0dbf715553107e7d7f736be86995790c857726339d8f1695e` |
| Comparison | [Initial run](https://github.com/amazen33/EdgePulse/actions/runs/46176609026) and [repeat](https://github.com/amazen33/EdgePulse/actions/runs/46177978579) passed |

The assessment reports 503 → 375 findings. Package evidence accounts for
all 32 A-7 removals. One Critical and 111 High findings had no reported fix
and remain visible. The comparison alone cannot settle server coverage.

- [ ] Review the assessment independently. Recheck the publisher, selected
  platform manifest, PostgreSQL 18.7 server and the change to libpq 19.0.
  Retain compatibility and current upstream advisory evidence for both.
- [ ] Record the owner's disposition of the PGDG coverage gap.
  [#71](https://github.com/amazen33/EdgePulse/pull/71) proposes an amendment.
  Merging that document alone leaves scanner coverage unchanged. Track
  implementation, validation and the first-seen decision separately.
  Leave qualification pending wherever coverage evidence is insufficient.
- [ ] In a separate promotion, verify the glibc and krb5 package proof again
  and retire only the cleared A-7 identities. The old image cannot be
  deployed under A-7. Resolve the ledger before **December 14** expiry.

## ThingsBoard promotion PR

**Plan for December 9 Cairo.** The [candidate review](https://github.com/amazen33/EdgePulse/blob/afc95726f5a4a43cc312468983b48f506ffb5a9b/security/evidence/iot-wo-08/tb-4.3.1.9-qualification-2026-11-27.md)
records an earlier image publication than the [upstream release](https://github.com/thingsboard/thingsboard/releases/tag/v4.3.1.9)
on November 24 at 18:34:29 UTC. Fourteen full days end December 8 at
18:34:29 UTC / 20:34:29 Cairo. Recheck both timestamps and the newest
eligible 4.3.1.x patch. Use any later applicable cutoff.

| Input | Value |
| --- | --- |
| Assessment | [#75](https://github.com/amazen33/EdgePulse/pull/75) at `afc9572` |
| Current 4.3.1.8 index | `sha256:5e2c180f3c48a9f4efd3e19d2f03c41b510ff1a935f25083657e0cf046a94872` |
| Candidate 4.3.1.9 | `docker.io/thingsboard/tb-node@sha256:3795fa72d86f8cf7908f532a742447fb18a2cbb7a69d9438f87f2a0ef233c4fc` |
| Reviewed linux/amd64 manifest | `sha256:73c83bf8e30f37c5fbe5b84a3427c262f2790326ff4324b71b67a89911ad07af` |
| [Initial comparison](https://github.com/amazen33/EdgePulse/actions/runs/45916833345) SBOM SHA-256 | `822508ed4a9af61570bd10a74bdb07cec63cfa48cdda58f082415d26472596bd` |

The [candidate comparison](https://github.com/amazen33/EdgePulse/actions/runs/46156037331)
**failed** on two Tomcat Criticals. Its improvement evidence is still useful.
Findings fell from 394 to 257. All 24 A-5 identities disappeared, while
eight Tomcat identities remained. The [passing platform run](https://github.com/amazen33/EdgePulse/actions/runs/46156037282)
used the existing pins. Keep the two results separate.

- [ ] Preserve the reviewed #75 history in the promotion as specified by
  #76. Recheck all six qualification criteria and the supplier review.
  Reassess the ninth advisory outside A-9. The six retained Highs reach
  their blocking date on **December 10**. Preserve original first-seen dates.
- [ ] For a promotion with TB stopped, verify the [A-9 proposal](https://github.com/amazen33/EdgePulse/blob/afc95726f5a4a43cc312468983b48f506ffb5a9b/security/vulnerability-exception-proposals/iot-wo-08-tb-4.3.1.9-tomcat-2026-11-28.json)
  SHA-256 `2257195a05472138602b67014f2b1506560a8f6ef78cd60479ca7bc7e389bd64`.
  It is approved and inactive. If every condition still holds, retire the
  32 old TB rows and admit only the eight approved copies with the recorded
  approver. Preserve proposal bytes. Stop if the reviewed basis has changed.
- [ ] Keep TB stopped. Use the [separate first-start review](IOT-WO-04-ms3-first-start-review-2026-12-03.md)
  before any initialization, test or deployment. Address the outstanding
  owner commitment to issue the runtime-image order and ADR under A-5.
  The requested week of November 23 has passed. The proposal is still open.
  [#73](https://github.com/amazen33/EdgePulse/pull/73) proposes those documents
  and preserves application bytes. It neither promotes this image nor
  replaces embedded Tomcat. Resolve the TB rows before **December 23**.

## Evidence required in each promotion

Before either merge, verify that no automatic chart reconciliation would
start a held workload. The [chart defaults and review requirements](IOT-WO-04-ms3-first-start-review-2026-12-03.md#keep-promotion-separate-from-deployment)
matter even when the initialization job is disabled.

1. Record the actual base, candidate index and selected platform digest,
   publication evidence, eligibility instant, reviewer and decision. If a
   newer artifact wins, repeat qualification for that artifact.
2. Change [pins](../../dev/kind/pins.json), [chart values](../../charts/edgepulse-thingsboard/values.yaml)
   and the [full licence record](../../security/licence-register.json) with
   generated `imageSBOM` together. Keep other components unchanged.
3. Archive removed records with hashes. Test exact additions, removals,
   retained order and unchanged first-seen history. Validate every row's
   lifetime, including rows for retired digests. An expired row can fail
   validation before matching. Do not carry exceptions across digests.
4. Attach fresh full Linux platform and candidate results on the proposed
   inputs, including commit, run, artifact and SBOM hashes, database time,
   KEV catalogue, package proof, before/after counts and any residuals.
   Require a complete report and passing gates before recording a pass.
5. Obtain human review, Java, naming, licence, supply-chain, release,
   comparison and OpenShift render results on the final head. Keep the
   paused kind job recorded as skipped. Only the owner merges. Recheck
   main afterward and reconcile the actual ledger with the prediction.

If a deadline arrives without qualifying evidence, report the blocker to
the owner and keep use blocked. Preserve the failed evidence and resolve
expired rows through review. No date rollover, automatic renewal, fallback
to an excepted image or gate change is authorized.
