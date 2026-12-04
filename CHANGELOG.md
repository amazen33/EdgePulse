# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
See [RELEASING.md](RELEASING.md) for the release streams.

Sections `0.3.0` to `1.0.0` are back-filled from the IOT-EE milestone tags (tag messages only).

## [Unreleased]

### Changed

- Record the local development decision from [#80](https://github.com/amazen33/EdgePulse/pull/80) as ADR 0029 and link the container-free identity checks. Hosted acceptance and runtime holds remain unchanged.
- Propose independent local EdgePulse development on Rancher Desktop or Docker, preserving hosted acceptance and the existing startup hold.
- Separate the [PostgreSQL and ThingsBoard promotion reviews](docs/work-orders/IOT-WO-08-promotion-review-2026-12-03.md)
  from the [proposed MS3 first-start decision](docs/work-orders/IOT-WO-04-ms3-first-start-review-2026-12-03.md).
  Existing image pins, exceptions and the startup hold remain unchanged.
- Document the IOT-WO-08 TB promotion checklist and a published-SBOM
  precheck of CNPG PostgreSQL `18.7-202611230809-minimal-trixie`, which
  contains the glibc and krb5 fixed package versions. Full candidate scan,
  signature verification and qualification remain pending; no pin or
  active exception changes in this preparation.
- IOT-WO-02 Part C (Amendment 6): move the identity service to Spring Boot
  4.1.2 and Spring Framework 7.0.10, a supported Spring line, with Tomcat
  11.0.27, Jackson 3.1.7, Micrometer 1.17.2 and Commons Logging 1.4.0.
  Remove the unused Spring Cloud BOM and the Tomcat 10.1 overrides. Replace
  `application.yml` with `application.properties` so SnakeYAML leaves the
  shipped runtime, and move test-only libraries to test scope. Record
  ADR-0054 qualification for the 30 new runtime components, review six new
  imported BOM licences, retire departed legacy admissions removal-only, and
  remove the 16 `IOT-WO-02 Part C` vulnerability exceptions. MS1 still
  needs Part D and its receipt.
- Fetch the pinned Maven 3.9.11 archive from Maven Central after
  `archive.apache.org` became unreachable. The version and SHA-256 pin are
  unchanged, and the bootstrap still verifies the hash before use.
- Retry the pinned Maven 3.9.11 download in `security/bootstrap_maven.py`
  after the transient HTTP 404 and HTTP 429 failures of 2026-11-12 and
  2026-11-16. It makes at most four attempts with exponential backoff
  (2, 4 and 8 seconds) and honours `Retry-After`, capped at 30 seconds. It
  retries only HTTP 429, HTTP 5xx, timeouts and connection errors, plus one
  HTTP 404. A SHA-256 mismatch fails at once, and the last error fails the
  job. The version, URL and SHA-256 pin are unchanged. Mocked-`urlopen`
  tests are in `security/tests/test_bootstrap_maven.py`.
- Sync the main-and-release ruleset file with the live required checks (licence-gate, supply-chain-gate).

### Security

- IOT-WO-08 item 1: scan TB CE 4.3.1.9 (index digest `3795fa72…`) against
  the pinned 4.3.1.8 digest. The draft qualification record is not eligible
  before 2026-12-08. Net improvement passes: there are no new fixable
  Critical/High identities and no KEV. All 24 A-5 findings are fixed, but
  the 8 Tomcat 10.1.61 findings remain. `tools/ci/tb_refresh_evidence.py`
  now reads a reviewed candidate record with an exact-digest package proof
  (one copy per proven package, covering every removed or retained fixable
  identity) and binds the record's release to the TB application archive
  in the scanned image. The net-improvement rule is unchanged. Add proposal A-9: the eight A-8
  Tomcat rows on the 4.3.1.9 digest, expiring 2026-12-23. The owner
  approved its hash on 2026-11-28 after an independent review; it is not
  active until the reviewed promotion. No pin, chart, register or
  active-exception change.

- IOT-WO-08 A-8: activate eight owner-approved TB 4.3.1.8 rows for its
  bundled Tomcat 10.1.61 (CVE-2026-116561 and CVE-2026-118028 Critical,
  blocking since 2026-11-26; six Highs due 2026-12-10), as exact proposal
  copies with only `approvedBy` changed, expiring 2026-12-23 with A-5.
  Starting TB voids them.

- IOT-WO-08 item 1: partial refresh of the CNPG PostgreSQL pin to
  `18.7-202611122305-minimal-trixie` (cool-off ends 2026-11-26T23:16:17Z),
  with a new ADR-0054 record; `supplyChain` passes on the green gate rerun
  45668871265 (2026-11-25) with the A-7 rows.
  The scan clears the apt and zlib1g findings and shows no new fixable
  High/Critical or KEV. Remove the 35 A-6 rows for the old digest
  removal-only (59 to 24 entries), retire its register record, and
  activate the owner-approved A-7 (32 glibc and krb5 High rows for the new
  digest, exact proposal copies with only `approvedBy` changed, expiring
  2026-12-14; 24 to 56 entries). PostgreSQL 18.7 brings 52 server CVE fixes that the scanners
  cannot see.

- IOT-WO-08 A-5 and A-6: remove the eight TB 4.3.1.8 exception copies
  (A-1 to A-4) that expired on 2026-11-19, removal-only. From the 2026-11-23
  scan, activate the owner-approved A-5 (24 TB rows, 4 Critical and 20 High,
  expiring 2026-12-23) and A-6 (35 PostgreSQL High rows, expiring
  2026-12-14), as exact proposal copies with only `approvedBy` changed. A-6
  replaces the four A-3/A-4 PostgreSQL rows. Starting TB or deploying the
  PostgreSQL image voids its rows. PostgreSQL server CVEs are not seen by
  the scanners and are not covered.

- IOT-WO-08 item 3: record dated owner reasons, under the ADR 0028
  staleness rule, for Cilium v1.20.3 and v1.20.4 on the three Cilium
  harness images, which stay on Twinfra's 1.20.2 lock while the kind
  rehearsal is paused. This clears the staleness failures from 2026-11-15
  and 2026-11-23. Cilium v1.20.5 is not covered and blocks from
  2026-12-18 UTC; KEV still blocks.

- IOT-WO-08: retire the 19 High exception rows for the replaced TB 4.3.1.6
  digest removal-only (32 to 13 entries). They match no scanned input since
  PR #56, and any row left after its 2026-11-19 expiry would fail every
  scan from 2026-11-20. The record keeps each row and its block hash.

- IOT-WO-08: replace the os-maven-plugin build extension with OS-activated
  profiles for the protoc classifiers, clearing plexus-utils 3.1.0
  (CVE-2025-67030) from the executed build tools. Retire its twelve
  build-tool register records removal-only and remove the one cleared
  `IOT-WO-08` exception (32 to 31 entries).

- IOT-WO-08 A-4: activate six owner-approved High bridge rows for
  CVE-2026-109518 (`apt` 3.0.3) and CVE-2026-76844 (`zlib1g`) on TB 4.3.1.8
  and CNPG PostgreSQL 18.6, which block from 2026-11-19 and 2026-11-20
  (exact proposal SHA-256, only `approvedBy` changed; tb-node rows expire
  2026-11-19, PostgreSQL rows 2026-11-30; starting TB or deploying the
  PostgreSQL image voids its rows). CVE-2026-76844 on tb-node is not covered.

- IOT-WO-08 A-3: activate the two owner-approved CVE-2026-85091 High
  exceptions for `zlib1g` on TB 4.3.1.8 and CNPG PostgreSQL 18.6, blocked
  since the Debian fix appeared on 2026-11-09 (exact proposal SHA-256, only
  `approvedBy` changed; TB row expires 2026-11-19, CNPG row 2026-11-30;
  deploying either image voids its row).

- IOT-WO-08 A-2: activate the two owner-approved CVE-2026-91415 High
  exceptions for the TB 4.3.1.8 OpenJDK packages (exact proposal SHA-256,
  only `approvedBy` changed, expiry 2026-11-19, void if TB starts anywhere),
  bridging until the IOT-WO-09 runtime image clears them.

- IOT-WO-08: pin identity runtime Guava to 33.7.2-android and the Protobuf
  generator plugin classpath to 33.7.2-jre for CVE-2026-102554, retaining
  the gRPC annotation exclusions and independent runtime/plugin inventories.

- IOT-WO-08 Amendment 4: exclude Markdown prose from harness caller
  reachability while retaining workflow, script, action and direct image
  guards, with three regression tests.

- SEC-01: add the EdgePulse security disclosure policy with release-stream
  status and repository scope, and link it from the README.

- IOT-WO-08 Amendments 2 and 3: propose the TB CE 4.3.1.8 supplier
  qualification and two individual, unapproved OpenJDK Critical dispositions;
  retain full Linux image comparison evidence and reject new fixable
  Critical/High identities. Pause the kind rehearsal and remove its node
  from active inputs while its KEV remains; retain a weekly candidate scan
  and the 14-day restoration duty. No exception is activated by the proposal.

- IOT-WO-02 Part C, Java-only step: target Java 21 and pin CI Temurin
  21.0.12.1+1 (setup-java SemVer 21.0.12+101.0.LTS), with verified official
  archive hashes and a build-tool register entry. Spring and all application
  dependency versions remain unchanged; the supported Spring trial is separate.

- PR #51 developer review: include workflow-level environment references in
  the ADR 0028 job guard, with planted write/secret and read-only regressions.

- IOT-WO-08 / ADR 0028: mechanically isolate five test-harness images in
  EdgePulse supply-chain wiring, retain KEV blocking and add release-staleness
  blocking; report fixed Critical/High findings without the 266 harness
  exceptions. Shipped inputs keep their strict policy and licence records.

- IOT-WO-08: refresh identity's gRPC to 1.84.0 with Protobuf 3.25.9;
  prove and exclude annotation-only JSpecify and Animal Sniffer artifacts,
  and preserve the exact legacy Error Prone annotations 2.28.0 admission.
  Remove CVE-2025-55163's cleared exception after the pinned scan.
- IOT-WO-06 / ADR 0027: use BOM-managed Log4j 2.26.1 for identity runtime
  logging, with a console-only correlation-ID pattern and runtime-classpath
  provider/context/request-log tests; remove Logback and reverse bridges.
  The 2026-10-21 ruling adds POM-only BOM inventory and removal-only legacy
  retirement guards in EdgePulse wiring, with planted-violation tests.
- IOT-WO-02 Part B: wire checksum-pinned Syft, Grype and OSV-Scanner over
  digest-pinned image inputs, Maven reactor BOMs/resolved trees and lockfiles.
  Preserve the ADR 0014 policy and an evidence-only legacy SBOM backfill guard;
  scan results and any remaining acceptance blockers accompany the PR.
- IOT-WO-02 Amendment 5: patch supported Tomcat 10.1 and gated build/test
  dependencies, evaluate a dated minimal PostgreSQL image, and retain
  out-of-support runtime lines for Part C with explicit dated findings.

### Added

- Owner direction 2026-10-22: record the EdgePulse team without OpenCode,
  retain human approval and receipt authority, provide Copilot review guidance,
  and synchronize standing MS1 progress and the Part C-before-D sequence.

- IOT-WO-02 Part A: a separate licence gate, the Maven/component register and
  planted-violation checks under ADRs 0024ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0026, ported from Twinfra `0d95007`.
  Supply-chain, quality and runtime-baseline work remain in later parts.

### Removed

- IOT-WO-07: retire the 61 frozen own-infrastructure files and their non-required
  infrastructure workflow under ADR 0021; history remains in `archive/iot-ee-own-infra`.
  Remove their exclusively used tools, licence records and six obsolete evidence gaps.
  Application code, archive tags and environment state are unchanged.

## [2.0.0-alpha.4] - 2026-10-19

- MS2 migration contract v1 was accepted ([acceptance receipt](docs/acceptance/ms2-migration-contract-v1-2026-10-19.md)).

### Added

- IOT-WO-03: migration contract `v1.0.0-draft` (MR-1 to MR-14), test-only
  contract kit, provenance-compatible envelope fields and synthetic reference
  fixtures. Additive changes only within v1; licence and supply-chain gates
  remain pending IOT-WO-02. No service or live integration is implemented.

- Prepare IOT-WO-04 Amendment 3's namespaced TB CE chart, pinned isolated kind
  harness, restricted-v2 render and context-guard checks, and local rehearsal
  record. Live steps require separate owner approval; no milestone receipt.

## [2.0.0-alpha.3] - 2026-10-18

- MS0 Reset was accepted ([acceptance receipt](docs/acceptance/ms0-reset-2026-10-18.md)). Same content as 2.0.0-alpha.1; tags v2.0.0-alpha.1 and v2.0.0-alpha.2 were never released (see below).

## [2.0.0-alpha.2] - 2026-10-18

> Not released. Tag v2.0.0-alpha.2 was pushed on 48a314a before this section existed; its release run failed. Superseded by 2.0.0-alpha.3.

## [2.0.0-alpha.1] - 2026-10-18

> Not released. Tag v2.0.0-alpha.1 points at a80e73e, the PR #40 head before the squash merge, which is not on main; its release run failed. Superseded by 2.0.0-alpha.3.

- MS0 Reset was accepted ([acceptance receipt](docs/acceptance/ms0-reset-2026-10-18.md)).

### Added

- IOT-WO-01 Part B decision records: ADRs 0014 and 0020ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“0023, the approved
  milestone plan, snapshot draft dispositions and aligned architecture pointers.
  Runtime integration, infrastructure freeze, Python archival and renaming remain
  separate work orders.
- Release streams (Dev, Candidate, Stable): `RELEASING.md`, this changelog,
  `compatibility.yaml`, the `release-checks` and `release` workflows, and the rulesets in
  `.github/rulesets/`.

### Changed

- IOT-WO-05: rename active Maven, Java/proto, Spring configuration and
  contract identifiers to EdgePulse under ADR 0023; align standing documents
  and add the blocking naming gate with exact historical-reference exemptions.
  MS0 remains open until the owner signs its receipt and tags `v2.0.0-alpha.1`.

- IOT-WO-01 Part C: mark retained infrastructure frozen under ADR 0021;
  archive the Python M0-M8 specification in tag `archive/python-spec-final`,
  remove it from the active checkout and CI, and retain the required Java gate.
  Active reference documentation points to the archive; MS0 still requires
  IOT-WO-05 and its receipt. No deployment or identifier rename is included.

- The version is now `2.0.0`, the next base version: EdgePulse continues after the IOT-EE
  tags (`v0.3.0`ÃƒÂ¢Ã¢â€šÂ¬Ã¢â‚¬Å“`v1.0.0`). It was `0.1.0-SNAPSHOT` in the root and module poms.

## [1.0.0] - 2026-09-23

- M9 Track B: Java platform bootstrap: contracts/, architecture/, services/identity walking
  skeleton. First green Java platform gate; every ADR 0013 mechanism mechanically enforced.

## [0.10.0] - 2026-09-23

- Python reference implementation frozen and relocated to spec/ (ADR 0012 Decision 7). Last
  Python-only state before Java work.

## [0.9.0] - 2026-09-23

- Post-M8: WORM S3 adapter graduation + ADR 0011 (Java platform pivot) + ADR 0012 (M9 scope).
  Last Python-feature state.

## [0.8.0] - 2026-09-22

- M8: inert Deployment Studio: plan/validate-only, immutable profile registry, mechanical
  isolation.

## [0.7.0] - 2026-09-22

- M7: optional monetization behind a default-off runtime flag + mechanical billing isolation.

## [0.6.0] - 2026-09-22

- M6: immutable evidence, legal hold, replay/reconciliation for DR.

## [0.5.0] - 2026-09-22

- M5: firmware signing, provenance, staged canary/broad rollout + rollback.

## [0.4.0] - 2026-09-22

- M4: reporting read-model + APISIX/auth gateway contract, 200/200.

## [0.3.0] - 2026-09-22

- M3: ingestion + outbox + Kafka relay + shadow-parity, 150/150.
