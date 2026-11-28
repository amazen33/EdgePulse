# CNPG PostgreSQL 18.7-202611230809 candidate assessment

IOT-WO-08 item 1. **Draft assessment; five supplier criteria proposed pass;
admission and the promotion supply-chain criterion pending.**
The [precheck](cnpg-postgresql-18.7-202611230809-precheck-2026-11-28.json)
was merged in [PR #76](https://github.com/amazen33/EdgePulse/pull/76).
This assessment adds a Linux comparison of the two complete images without
changing active inputs, register records or exceptions.

## Exact image pair

| Field | Pinned baseline | Candidate |
| --- | --- | --- |
| Tag | `18.7-202611122305-minimal-trixie` | `18.7-202611230809-minimal-trixie` |
| Index digest | `sha256:b98ae0b74a12f20ccff32219be0e33fdd35c7e2e8e73c8bff9173f1128e167d1` | `sha256:c8caac9817d2b5e5e66297a3ccf86d9fcbd68f097aa6cc00161d83f9635e88cc` |
| PostgreSQL server package | `18.7-1.pgdg13+2` | `18.7-1.pgdg13+5` |
| glibc | `2.41-12+deb13u4` | `2.41-12+deb13u5` |
| krb5 | `1.21.3-5+deb13u1` | `1.21.3-5+deb13u2` |
| libpq5 | `18.7-1.pgdg13+2` | `19.0-2.pgdg13+1` |

The package values above initially come from the digest-verified upstream
SPDX attestations retained by the precheck. The new Linux job independently
checks all ten packages in each image using the pinned Syft SBOM. It rejects
missing packages, duplicate copies, different versions, an incomplete proof
of any fixable Critical/High package, a different repository, or a server
outside 18.7. It reuses the existing TB comparison's net-improvement rule.

## Scan evidence

[Linux comparison run 46176609026](https://github.com/amazen33/EdgePulse/actions/runs/46176609026)
passed on `f6ba25a1c349b021d937ce7171e11e09f8339613`. Its artifact was
downloaded, hash-checked against GitHub and inspected. The
[machine receipt](cnpg-postgresql-18.7-202611230809-scan-2026-11-28.json)
retains the run, archive and individual file hashes, package versions,
scanner versions and all 32 A-7 identities matched to the baseline.

| Observation | Baseline | Candidate |
| --- | ---: | ---: |
| All reported findings | 503 | 375 |
| Fixable Critical/High identities | 32 | 0 |
| Report-only no-fix Critical | 1 | 1 |
| Report-only no-fix High | 111 | 111 |
| New Critical/High identities, including no-fix | n/a | 0 |
| Blocking findings / KEVs | n/a | 0 / 0 |

All **32 A-7 identities are verified absent on the candidate**, with their
fixed package versions independently proven in the Syft SBOM. This is a
candidate reduction; **zero active rows have been retired**. A-7 remains
active on the old digest and expires 2026-12-14.

The remaining Critical is `libxml2` / CVE-2026-6653, with no fix reported
by this database snapshot. The unchanged policy makes no-fix findings
report-only; the passing scan does not mean the image is vulnerability-free.
The comparison used Grype database `v6.1.10`, built
`2026-11-28T06:20:09Z`, and KEV catalogue `2026.11.27`.

Artifact SHA-256: `a669bf9e00bf3b7c104a190d7d5148987e5428f280b0a67677ed097ec0ae6d3d`.
Candidate canonical SBOM SHA-256:
`a7413ffdab5d01c0dbf715553107e7d7f736be86995790c857726339d8f1695e`.

The job retains both complete Syft/CycloneDX inventories, Grype results,
the shared advisory database metadata, current KEV bytes, exact package
proofs and comparison/report JSON. It uses the existing scanner pins and
policy evaluator. A passing assessment is a candidate result; the complete
platform scan and reviewed ADR-0054 record are required at promotion.
The platform's ordinary PR scan also
[passed](https://github.com/amazen33/EdgePulse/actions/runs/46176608929)
on this head, with the active baseline unchanged; it is not a platform
scan of promoted candidate inputs.

## Bundled libpq and advisory coverage

The server remains on 18.7. The bundled client library changes to 19.0.
The official [19.0 release](https://www.postgresql.org/docs/release/19.0/)
is dated 2026-11-19. PostgreSQL's
[protocol documentation](https://www.postgresql.org/docs/19/protocol.html)
documents backward compatibility with protocol 3.0, and its
[security policy](https://www.postgresql.org/support/security/)
states that a new major release includes all earlier security fixes.
These primary-source statements support compatibility/advisory review;
no client/server runtime test or deployment is claimed.

The official [PostgreSQL 19 security table](https://www.postgresql.org/support/security/19/)
contained zero CVE references when read on 2026-11-28. This dated observation
requires a fresh review at promotion. PostgreSQL 18 and 19 are supported
major lines; the newer libpq package is covered explicitly in the
[qualification draft](cnpg-postgresql-18.7-202611230809-qualification-2026-11-28.json).

The pinned scanners' PGDG server/libpq coverage gap remains open in
[PR #71](https://github.com/amazen33/EdgePulse/pull/71). This assessment
does not add a CPE pass, choose a first-seen anchor or change gate rules.
The report explicitly carries that limitation. Scanner silence alone
cannot establish the absence of PostgreSQL or libpq vulnerabilities.

## Publication and qualification gates

The precheck recorded a signature bundle whose subject matches the exact
candidate index, with a Rekor integrated time and created annotation of
2026-11-23T08:25:23Z. A later **successful cosign 3.1.6 verification**
validated the claim, trusted certificate chain and transparency proof,
enforcing the exact `bake_targets.yml@refs/heads/main` workflow identity,
GitHub OIDC issuer and source commit `f717faecf9c35847402333b1007320f728c74cee`.
The [verification receipt](cnpg-postgresql-18.7-202611230809-signature-2026-11-28.json)
records the command, tool/checksum/trust-root hashes, and retained public
JSON/log receipts. No insecure or skip option was used. This task-local
verifier is outside the pinned CI toolchain.

The verified 14-day cooling-off end is **2026-12-07T08:25:23Z**
(10:25:23 Africa/Cairo). The merged precheck is preserved as a historical
observation; this receipt supersedes its pending signature status. The
build-created timestamp alone is not publication proof.

The qualification draft proposes maturity, governance, activity/support,
security process and adoption as passing, each bound to freshly retrieved
primary-source hashes. The operator Scorecard is **9.5**, dated 2026-11-27;
the container repository endpoint still returns HTTP 404, so no image-specific
Scorecard score is claimed. Its 58 adopter rows, 9,674 stars and 825 forks
are project-wide signals only. The `supplyChain` criterion stays pending
the eligible promotion, full platform scan and human review.

Before promotion, refresh upstream/advisory checks, verify publication and
the exact digest, complete all six ADR-0054 criteria with evidence, and
obtain human review. Retire only A-7 rows proven cleared in the fresh full
platform scan, retaining their original blocks and hashes. Any residual or
new blocker needs its own owner disposition; A-7 is neither extended nor
transferred. Deploying the currently excepted image voids its rows.

The [TB preparation, PR #75](https://github.com/amazen33/EdgePulse/pull/75),
remains separate and frozen at `afc9572`; A-9 activation is still deferred.
