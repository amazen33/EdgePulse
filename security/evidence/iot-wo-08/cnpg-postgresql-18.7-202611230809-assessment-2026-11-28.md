# CNPG PostgreSQL 18.7-202611230809 candidate assessment

IOT-WO-08 item 1. **Draft assessment; admission and qualification pending.**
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

**Pending the first successful Linux comparison.** No exception reduction
is claimed until its artifact is inspected. The 32 A-7 rows remain active
on the old digest and expire 2026-12-14.

The job retains both complete Syft/CycloneDX inventories, Grype results,
the shared advisory database metadata, current KEV bytes, exact package
proofs and comparison/report JSON. It uses the existing scanner pins and
policy evaluator. A passing assessment is a candidate result; the complete
platform scan and a full ADR-0054 record are required at promotion.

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

The pinned scanners' PGDG server/libpq coverage gap remains open in
[PR #71](https://github.com/amazen33/EdgePulse/pull/71). This assessment
does not add a CPE pass, choose a first-seen anchor or change gate rules.
The report explicitly carries that limitation. Scanner silence alone
cannot establish the absence of PostgreSQL or libpq vulnerabilities.

## Publication and qualification gates

The precheck records a signature bundle whose subject matches the exact
candidate index, with a Rekor integrated time and created annotation of
2026-11-23T08:25:23Z. Its provisional 14-day cooling-off end is
**2026-12-07T08:25:23Z**. Cryptographic signature and transparency-proof
verification remain pending. The build-created timestamp alone is not
publication proof.

Before promotion, refresh upstream/advisory checks, verify publication and
the exact digest, complete all six ADR-0054 criteria with evidence, and
obtain human review. Retire only A-7 rows proven cleared in the fresh full
platform scan, retaining their original blocks and hashes. Any residual or
new blocker needs its own owner disposition; A-7 is neither extended nor
transferred. Deploying the currently excepted image voids its rows.

The [TB preparation, PR #75](https://github.com/amazen33/EdgePulse/pull/75),
remains separate and frozen at `afc9572`; A-9 activation is still deferred.
