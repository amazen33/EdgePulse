# IOT-WO-08 promotion preparation (2026-11-28)

Preparation under [IOT-WO-08](IOT-WO-08-image-and-dependency-refresh.md),
for the MS1 security foundations. This checklist records the next artifact
reviews; it grants no exception, deployment, runtime acceptance or merge.

## Reviewed inputs

- Main: `a283f3ab4003f1923b639493153952e7421ea390`, including
  [A-8 activation in PR #74](https://github.com/amazen33/EdgePulse/pull/74).
  Its active ledger has 64 rows: 24 A-5, 32 A-7 and eight A-8.
- [PR #75](https://github.com/amazen33/EdgePulse/pull/75) stays a draft at
  `afc95726f5a4a43cc312468983b48f506ffb5a9b`. Its independent review and
  owner A-9 approval are recorded there. Preserve those reviewed commits
  when preparing the promotion branch; this checklist does not change #75.
- A-9 proposal SHA-256:
  `2257195a05472138602b67014f2b1506560a8f6ef78cd60479ca7bc7e389bd64`.
  The [approval and conditions](https://github.com/amazen33/EdgePulse/blob/afc95726f5a4a43cc312468983b48f506ffb5a9b/security/evidence/vulnerability-exceptions/tb-4-3-1-9-tomcat-2026-11-28.md)
  defer activation to the reviewed promotion after cooling-off.
- At that head, the [platform supply-chain gate](https://github.com/amazen33/EdgePulse/actions/runs/46156037282)
  passes. The [candidate comparison](https://github.com/amazen33/EdgePulse/actions/runs/46156037331)
  passes 16 tests and net improvement, then fails on the two candidate
  Tomcat Criticals. That failure is retained as evidence.

## TB promotion window and entry checks

Operational target: **2026-12-09 Africa/Cairo**, after the complete
2026-12-08 cooling-off date. This later working date is a scheduling
choice, not a change to ADR 0014. The upstream
[4.3.1.9 release](https://github.com/thingsboard/thingsboard/releases/tag/v4.3.1.9)
was published on 2026-11-24 at 18:34:29Z.

- [ ] Start in the owner-authorized checkout; verify the repository and clean status.
      Preserve unrelated work and stop on unexpected dirty files.
- [ ] Fetch origin. Recheck #75's exact head and the raw proposal hash.
      A change to either requires review of the changed artifact before use.
- [ ] Recheck official TB 4.3.1.x releases, actual bundled packages and their
      publication eligibility. A different digest needs its own assessment;
      A-9's approval is specific to the reviewed 4.3.1.9 digest.
- [ ] Keep the comparison baseline at the actual current pin. Incorporate
      current main with a merge commit, retaining the reviewed #75 commits.
      The eventual promotion PR targets main. Never force-push or rebase
      the reviewed preparation branch.
- [ ] Confirm that the conditions behind the unstarted-image exceptions
      still hold. Starting TB voids those rows. A-9 expires 2026-12-23;
      its approval does not extend that date.

## One coordinated TB promotion change

Candidate index:
`sha256:3795fa72d86f8cf7908f532a742447fb18a2cbb7a69d9438f87f2a0ef233c4fc`.
The existing Linux comparison reports 24 removed fixable Critical/High
identities, eight retained and zero new ones. These are candidate results;
no active exception has been retired by this preparation.

- [ ] Change the TB entries in `dev/kind/pins.json` and
      `charts/edgepulse-thingsboard/values.yaml` together.
- [ ] Replace the old TB entry in `security/licence-register.json` with the
      full ADR-0054 record and reviewed generated `imageSBOM` binding.
      Preserve all unrelated records, legacy fingerprints and deadlines.
- [ ] Retain the exact old register entry and the 24 A-5 plus eight A-8 rows
      in removal evidence with their hashes. Remove those 32 old-digest
      rows from `security/vulnerability-exceptions.json`.
- [ ] Add exactly eight copies of the approved A-9 proposal, changing only
      `approvedBy` to the recorded owner. Keep the proposal bytes unchanged.
      Preserve every retained active row's content and order.
- [ ] Update the tests whose pre-promotion assertions intentionally require
      the old pin and inactive A-9. Add exact-copy, proposal-hash, retirement
      and retained-row checks for the admitted state. Preserve the strict
      package proof, bundled-release checks and net-improvement rule.
- [ ] Rerun the full Linux platform scan and TB comparison with fresh
      advisory/KEV data, on the exact digest. Record actual successful run
      URLs, artifact hashes, database date and SBOM hashes.
- [ ] Reassess CVE-2026-121649. Its recorded first-seen date is 2026-11-26.
      A fixable Critical blocks immediately; a fixed High reaches the
      14-day threshold on 2026-12-10. KEV blocks. A-9 does not cover it;
      a new blocker needs a separate owner disposition.
- [ ] Set `supplyChain` to `pass` only from the successful exact-digest
      gate. Complete the qualification note, work-order status, README and
      changelog with the final evidence and before/after exception counts.
- [ ] Require Java/Maven, naming, release, licence, supply-chain, TB
      comparison and OpenShift render checks to pass. Retain the explicit
      paused kind result; no local or live rehearsal is authorized here.
- [ ] Obtain human review of the complete promotion, including all six
      qualification criteria. Only the owner merges. After incorporation,
      close #75 with the promotion link if GitHub has not closed it.

If other rows are unchanged, the TB promotion reduces the ledger from
64 to 40: 32 PostgreSQL A-7 rows and eight TB A-9 rows. Recompute that count
from the actual promotion base. No gate, schema, ladder, accepted ADR or
ported tool is changed to produce a passing result.

## Earlier priority: PostgreSQL A-7 expires 2026-12-14

The [published-SBOM precheck](../../security/evidence/iot-wo-08/cnpg-postgresql-18.7-202611230809-precheck-2026-11-28.json)
finds a newer official `18.7-202611230809-minimal-trixie` index,
`sha256:c8caac9817d2b5e5e66297a3ccf86d9fcbd68f097aa6cc00161d83f9635e88cc`.
Its Linux/amd64 SBOM lists glibc `2.41-12+deb13u5` and krb5
`1.21.3-5+deb13u2`, replacing the pinned build's deb13u4/deb13u1.

This could remove the 32 A-7 rows, but **zero exception reductions have
been verified by a fresh scan**. The observed signature-bundle metadata
places its digest-specific publication bound at 2026-11-23T08:25:23Z,
giving a provisional cooling-off end of 2026-12-07T08:25:23Z. Signature
and transparency-proof verification remain pending; build time alone
does not establish eligibility.

The server stays at 18.7, while the bundled `libpq5` changes from
`18.7-1.pgdg13+2` to `19.0-2.pgdg13+1`. PostgreSQL's
[19.0 release](https://www.postgresql.org/docs/release/19.0/) is dated
2026-11-19. Client compatibility and its advisory coverage need review in
the complete image qualification.

- [ ] Prioritize a separate full Linux candidate assessment before the
      A-7 deadline: exact-digest package proof, net improvement, KEV,
      publication proof, full qualification and generated SBOM.
- [ ] Review the `libpq5` change explicitly. The
      [PGDG coverage proposal, PR #71](https://github.com/amazen33/EdgePulse/pull/71),
      remains a separate owner decision. Current scanner silence does not
      establish absence of PostgreSQL server or libpq vulnerabilities.
- [ ] If qualified, prepare the PostgreSQL refresh under IOT-WO-08 item 1,
      retiring only the rows proven cleared. Any residual or new blocker
      needs an owner decision; A-7 is not extended or transferred to a new
      digest. Deploying the currently excepted image voids its rows.

Only public registry manifests, published attestation blobs and upstream
release pages were read for this precheck. No image layers were downloaded,
no image was run and no environment was accessed. The separate PostgreSQL
assessment and the TB promotion remain outstanding work.
