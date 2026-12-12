# IOT-WO-02: Licence gate, supply-chain gate and runtime baseline

**Status:** Approved for implementation (follows ADR 0014 and 0021). Start after IOT-WO-01 merges. In Codex's queue it comes after Twinfra WO-34, unless the owner says otherwise.
**Author:** Claude · **Implementer:** Codex · **Repository:** IOT-EE · **Branches:** `codex/iot-wo-02-<part>`, one PR per part.

## Part A: licence gate (ADR 0021 Decision 3)

1. Port Twinfra's licence checker and register schema from `E:\vCloud` into `security/`.
   - Copy them with attribution, and keep the same classes, SPDX evaluation, baseline and ratchet (Twinfra ADR-0030, ADR-0042 and ADR-0044).
   - Do not modify Twinfra.
2. Register every Maven dependency, at compile, runtime and test scope, from a CycloneDX SBOM. Use the CycloneDX Maven plugin (Apache-2.0), registered too. Also register every build and CI tool.
3. CI fails on unregistered or blocked components. Findings that can't be closed go into `security/licence-baseline.json` under the 90-day rule.

## Part B: supply-chain gate (ADR 0014)

1. Pin Grype, Syft and OSV-Scanner at the versions Twinfra pins.
   - OSV-Scanner scans the Maven SBOM and lockfiles.
   - Grype and Syft run against images. The first image appears with IOT-WO-04; until then the job is wired in and passes on "no images".
2. Add a nightly workflow that opens or updates **one** issue in place, and implement Twinfra's exception rules: 30, 60 and 90 days, evidence required, KEV blocks.

## Part C: runtime baseline (ADR 0021 Decision 5)

1. Move to Java 21 LTS: `maven.compiler.release` 21, CI JDK 21 (Temurin, pinned).
2. Move Spring Boot and Spring Cloud to the newest release train that is in open-source support and whose newest patch is at least 14 days old.
   - Cite the support calendar you checked in the PR.
   - **If this needs a major-version jump (Spring Boot 4 or Jakarta changes), stop and report** with the list of breakages before changing code.
3. Keep every ArchUnit rule and planted-violation test green. Change no behaviour.

## Part D: quality gate

1. Add formatting, static analysis and coverage to `mvn verify`.
   - Candidates: Spotless with google-java-format (Apache-2.0) and Error Prone (Apache-2.0).
   - Coverage: JaCoCo is EPL-2.0. Check it against Twinfra ADR-0042 (build-time tools). If it isn't permitted, report alternatives; don't add it.
2. Set the coverage threshold at the current level, so the ratchet starts from today. Add one planted-violation test per tool.

## Acceptance

- CI is green, with the licence gate, the supply-chain gate and the quality gate all blocking.
- `mvn verify` passes on Java 21.
- The PR lists every registered component with its licence class.

## Amendment 1 (2026-10-19): start now, plus implementation rulings

**Status:** Approved (owner, 2026-10-19). Item 1: "I lift the 'after Twinfra WO-34' queue order". Items 2 to 7: approved as written.

1. **Queue order lifted.** Start now. The WO-34 ordering was queue priority, not a technical dependency, and nothing here touches Twinfra.
2. **Read Twinfra, never change it.** Read the licence checker, register schema, policy, exception rules and tool pins from Twinfra's **`origin/main`** with `git -C E:/vCloud show origin/main:<path>`, after a `git -C E:/vCloud fetch`.
   - Never check out, switch, stash or edit anything in `E:\vCloud`: its working tree belongs to another task (on 2026-10-19 it was on `codex/wo-32-actionlint-syft`).
   - Record the Twinfra commit you ported from in the attribution header.
3. **Part order and PRs.** Do the parts in the order **A, B, D, C**, one PR per part on `codex/iot-wo-02-<part>`, each branched from `main` after the previous part has merged.
   - C goes last, because its Spring step may stop for an owner decision (item 6). Java 21 should not wait behind that.
   - After each PR, report and wait.
4. **Imports into the register (Part A):**
   - every entry in `contracts/migration/v1/TOOLS.md`;
   - `dev/kind/pins.json`, including the kind node, Cilium, CNPG, TB and PostgreSQL images and the Helm, kubectl and kind binaries;
   - every GitHub Action, by SHA.
   - **JUnit, JaCoCo and any EPL-2.0 component** is classified under Twinfra's policy class for test or build-time tools (`build-tool`) only if ADR-0042 and ADR-0054 permit it. Otherwise list it as a finding with alternatives, and don't change the test framework in this order.
   - Add the publication dates missing from `pins.json` (Cilium, CNPG, Helm, kubectl, PostgreSQL); this was a PR #44 review nit.
5. **Naming-gate follow-ups (from the PR #39 review), in Part D:**
   - strip the exact phrase "formerly IOT-EE" before matching, instead of exempting its whole line;
   - stop exempting `CHANGELOG.md` and `RELEASING.md` as whole files, and check every line added after this change, keeping existing history lines exempt by exact content.
   - Extend the self-tests to match.
6. **Spring (Part C).** The Spring Boot 3.x line in use (3.3.4) is likely past open-source support, so the newest supported train is probably Spring Boot 4.x. That is the work order's **stop condition**.
   - Make the Java 21 change first: `maven.compiler.release` 21 and Temurin 21 pinned in CI, with no Spring change. Open its PR.
   - Then, on a separate branch, try the Spring upgrade **without merging it**, and report the full breakage list and the support calendar you checked. The owner decides the next step.
7. **Formatting (Part D).** If google-java-format reformats existing files, put that in its own commit, "style: apply google-java-format (no behaviour change)", separate from the tooling commit, so review can treat it as mechanical. Tests and counts must be unchanged.

## Amendment 2 (architect, 2026-10-19): EPL build tools and the Maven ecosystem

**Status:** Approved (owner, 2026-10-19), together with the ADR `XXXX-proposed-build-tool-licences-and-maven-ecosystem.md`, which the owner accepted on 2026-10-19. It lands as `docs/adr/0024-build-tool-licences-and-maven-ecosystem.md`.
**Why:** Codex stopped Part A correctly on 2026-10-19, at Twinfra `0d95007`. ADR-0042's `build-tool` class omits EPL-2.0 (JUnit, JaCoCo), and Twinfra's register and checker have no `maven` ecosystem.

1. **Part A adds that ADR to `docs/adr/`** as `0024-build-tool-licences-and-maven-ecosystem.md` (accepted, next free number), word for word except the title's number, and updates `docs/adr/README.md` (next free number 0025). If 0024 is taken by then, use the next free number and say so.
2. **Port, then extend.** First a commit that ports Twinfra's checker, schema and policy unchanged, with attribution and the source commit. Then a separate commit with the two EdgePulse extensions, each marked with that ADR:
   - EPL-2.0 in the `build-tool` allow-list;
   - the `maven` ecosystem: a collector from the CycloneDX SBOM plus `mvn dependency:tree`, and the build-tool test (test scope or build plugin, not reachable from compile or runtime, not packaged).
3. **Planted-violation tests for the extensions:**
   - an EPL-2.0 dependency at `compile` scope fails;
   - the same at `test` scope passes as `build-tool`;
   - an unregistered Maven dependency fails;
   - a test-scope dependency that becomes reachable at runtime fails.
4. **No change to Twinfra, and no framework or coverage swap.** JUnit stays, and JaCoCo is allowed for Part D.

## Amendment 3 (architect, 2026-10-20): test-only modules and the Jakarta annotation exception

**Status:** Approved (owner, 2026-10-20), together with the ADR `XXXX-proposed-test-only-modules-and-jakarta-annotation-exception.md`, which the owner accepted on 2026-10-20. It lands as `docs/adr/0025-test-only-modules-and-jakarta-annotation-exception.md`.
**Why:** Part A stopped on 2026-10-20 with JUnit (EPL-2.0) at compile scope in the test-only `architecture` module, and `jakarta.annotation-api` (EPL-2.0 OR GPL-2.0 WITH Classpath-exception) shipped through Spring Boot.

1. **Continue on the existing branch.** Keep commit `eec61fa` (the unchanged port) on `codex/iot-wo-02-a`, and add the ADR 0024 and ADR 0025 extensions as the second commit.
2. **ADR 0025 in Part A.** Add it as `docs/adr/0025-…` after 0024. The index's next free number becomes 0026.
3. **Test-only modules.**
   - The register lists `architecture` and `contract-tests` as test-only.
   - The gate checks that each listed module has its Enforcer test-scope rule and that no module depends on it outside test scope.
   - Planted-violation test: a module that depends on `architecture` at compile scope fails.
4. **Jakarta exception.**
   - Register `jakarta.annotation:jakarta.annotation-api` as a named runtime exception: EPL-2.0 elected, unmodified, the upstream source URL for the exact version, and ADR 0025.
   - Planted-violation test: a different EPL-2.0 artifact at compile scope in identity still fails.
5. **Everything else stays as Amendment 2 says.** If another blocked component appears, stop and report.

## Amendment 4 (architect, 2026-10-20): build-tool licence families

**Status:** Approved (owner, 2026-10-20), together with the ADR `XXXX-proposed-build-tool-licence-families.md`, which the owner accepted on 2026-10-20. It lands as `docs/adr/0026-build-tool-licence-families.md`.
**Why:** Part A stopped a third time, on eight Maven plugin dependencies: EPL-1.0 (Aether, Sisu), and CDDL OR GPL-2.0 WITH Classpath-exception (`javax.annotation-api` 1.2, `javax.servlet-api` 3.1.0). Naming licences one by one keeps stopping the work.

1. **Add ADR 0026** after 0024 and 0025. The index's next free number becomes 0027.
2. **Implement the family rule** (ADR 0026 Decision 1) for `build-tool` only, with `OR` expressions resolved to a recorded elected option.
3. **New stop rule for this work order:** stop only for a licence in ADR 0026 Decision 2 (blocked, proprietary, account-gated, none or unknown), or for a **shipped** component outside the permitted list and the named exceptions. Register everything else under the families, and continue.
4. **Planted-violation tests,** added to Amendment 3's:
   - an EPL-1.0 plugin dependency passes as `build-tool`;
   - the same EPL-1.0 artifact reachable from a shipped classpath fails;
   - an AGPL build plugin fails;
   - a component with no licence fails.

### Ruling (architect, 2026-10-20): enterprise-grade records for existing runtime dependencies (ADR-0054)

This uses the ported checker's own `legacy-pending` mechanism. No checker change.

1. **Part A registers today's shipped (runtime) dependencies** with `enterpriseGrade: {"status": "legacy-pending", "due": "2027-04-20"}`, and lists each in `security/licence-policy.json` under `ladder.legacy` with its fingerprint, tier and the same due date. That is six months, the same backfill length Twinfra used. Build-tool and test-only entries need no enterprise-grade record.
2. **Owner approval:** the PR description lists the full legacy set (coordinates, version, tier, due date). The owner's approval of the Part A PR is the approval of that list, and the PR description records it. The due date can't be extended later.
3. **Parts B and C produce the evidence:**
   - Part B's supply-chain gate provides the `supplyChain` criterion;
   - Part C's upgraded or new runtime components need **full** ADR-0054 records (all criteria `verified`), because a changed component leaves the legacy list automatically.
   - No new runtime component may use `legacy-pending`.
4. **Watch item:** by the due date, `jakarta.annotation-api` (tier 3, ADR 0025) needs a full tier-3 record: owner approval (ADR 0025), a climbing record, `unmodified` and a notice. If the schema's tier-3 `separateUnit` requirement can't truthfully be met for a linked API JAR, report it in the Part A PR, so a follow-up ADR lands before the due date. Don't record a false value.
5. **Planted-violation tests:**
   - a legacy entry with a changed fingerprint fails;
   - a legacy entry with an extended due date fails;
   - a new runtime dependency with `legacy-pending` fails.

### Ruling (architect, 2026-10-20): known permissive forms in the build-tool class

This clarifies ADR 0026 Decision 1; no new decision. A `build-tool` component may carry any **known permissive** licence. That is one less restrictive than the families ADR 0026 already allows (for example Apache-1.1, BSD-style licences without an SPDX ID, and explicit public-domain dedications), under these conditions:
1. **Exact source evidence:** the licence or dedication text from that exact artifact version (in the JAR, the POM or the tagged source), with a link and the date read.
2. **A recorded identifier:** the SPDX ID where one exists (`Apache-1.1`). Otherwise a `LicenseRef-<name>` ID (for example `LicenseRef-dom4j-1.1`, `LicenseRef-public-domain-aopalliance`, `LicenseRef-public-domain-xz-1.9`), with the full text stored under `security/licences/`.
3. **Still blocked:** anything ADR 0026 Decision 2 blocks. A text that is ambiguous, conditional or missing counts as **unknown** and stops the work.
4. **Shipped components are unchanged:** these forms are not allowed for anything shipped without a new decision.
5. **Planted test:** a `LicenseRef-` build-tool entry without a stored text file fails.

Components covered today: `oro:oro:2.0.8` (Apache-1.1), dom4j 1.1 (BSD-style), `aopalliance:aopalliance:1.0` (public domain) and XZ for Java 1.9 (public domain). Upstream to Twinfra with ADR 0026 Decision 4.

### Ruling (architect, 2026-10-20): Maven plugin inventory scope and invocation guard

Evidence (Codex trace, 2026-10-20): `dom4j:dom4j:1.1` reaches the plugin graph only through `doxia-site-renderer:1.11.1 → velocity-tools:2.0`. The plugins that bring it in are `maven-site-plugin:3.12.1` (`site`), `maven-invoker-plugin:3.7.0` (only in the inactive `enforcerNegativeTest` profile) and `maven-dependency-plugin:3.7.0` (no bound execution). The workflows run only `mvn -version` and `mvn -B -f pom.xml verify`.

1. **Scope.** The Maven build-tool inventory covers the plugins, with their full plugin classpaths, that **gated commands execute**: every `mvn` or `./mvnw` invocation in `.github/workflows/`, with the profiles those invocations activate. That includes the licence gate's own collector commands. Plugins that Maven binds only to phases or profiles no gated command reaches are out of scope.
2. **Record the excluded set; don't hide it.** List each out-of-scope plugin in `security/maven-unexecuted-plugins.json`: coordinates, binding, reason, and the evidence date. These are not register components and get no licence class.
3. **Invocation guard (it blocks).** The licence-gate job parses every workflow `run:` step for Maven invocations, and compares their goals, phases and `-P` profiles with an allow-list in `security/licence-policy.json` (`gatedMavenCommands`). Anything new fails until the inventory is re-evaluated: for example `mvn site`, `-P enforcerNegativeTest`, or a new `dependency:` goal.
4. **The collector must not run `maven-dependency-plugin:3.7.0`.** Establish module scope and reachability from **per-module** CycloneDX BOMs (`makeBom` per module: their component scopes and dependency graph), not from the aggregate BOM's labels.
   - If per-module BOMs can't establish reachability, propose a newer `maven-dependency-plugin` whose plugin classpath contains no `dom4j:1.1`, with its graph as evidence. Don't adopt it before the architect reviews it.
   - Every plugin the collector does run is in scope (item 1) and is registered.
5. **`enforcerNegativeTest` stays a manual diagnostic.** It is not a gated command. If it is ever added to CI, the guard fails, and dom4j 1.1 comes back for a decision.
6. **Planted tests:**
   - a workflow step running `mvn site` fails the guard;
   - a step activating `-P enforcerNegativeTest` fails;
   - a new plugin bound to `verify` whose classpath holds an unregistered component fails;
   - a listed unexecuted plugin that becomes bound to `verify` fails.

### Ruling (architect, 2026-10-20): resolved-scope fallback and the Logback finding

1. **Adopt `maven-dependency-plugin:3.11.0` for the collector** (Apache-2.0, POM published 2026-05-24, no dom4j in its 51-component graph).
   - Add only its exact `dependency:tree` invocation to `gatedMavenCommands`.
   - Register its whole executed classpath under the families (ADR 0026, and the permissive ruling). If anything in it is blocked, stop.
   - `maven-dependency-plugin:3.7.0` stays in `maven-unexecuted-plugins.json`.
2. **Scope authority.** Maven's **resolved** per-module tree decides scope and reachability. CycloneDX supplies component identity, licence and hashes.
   - A component in the resolved tree but missing from the BOM fails the gate.
   - A scope disagreement where the resolved tree is clear isn't a failure: it is recorded in the gate report.
   - The planted scope-conflict test changes to assert that resolution, plus a case where the tree and BOM sets differ, which fails.
3. **Logback finding (outside Part A's scope).** The identity POM declares `ch.qos.logback:logback-classic` directly at `test` scope. Maven's nearest-wins mediation then probably removes Logback from the runtime classpath, contrary to that line's comment.
   - In the Part A PR, report the resolved scope, and whether the packaged identity artifact contains Logback.
   - **Change no behaviour in Part A.** Classify by the resolved tree.
   - The fix is a separate, owner-approved follow-up. Logback is `EPL-1.0 OR LGPL-2.1`, so shipping it needs its own runtime licence decision, like ADR 0025, before or with the fix.

### Ruling (architect, 2026-10-20): attaching Part B evidence to legacy entries

The legacy fingerprint (`licence_ladder.fingerprint`) covers every register field except `tier` and `enterpriseGrade`. The schema forbids `criteria` alongside `legacy-pending`. The checker and schema stay unchanged.

1. **Image SBOMs, with a re-fingerprint for evidence only.** For the seven images whose `image-sbom` baseline entries expire on 2027-01-18:
   - add `imageSBOM` (path and SHA-256) to the register entry;
   - update **only** that entry's `sha256` in `ladder.legacy`;
   - remove the `image-sbom:` baseline entry.
   - Its `tier` and `due` (2027-04-20) stay unchanged.
2. **Guard test.** For each re-fingerprinted entry, the old and new register entries must differ **only** by the added `imageSBOM` key: the same coordinates, digest, licence, class and tier, and the same due date in policy. A planted case that changes anything else alongside `imageSBOM` must fail. List the seven old and new fingerprints in the PR. The owner's approval of the Part B PR re-approves those seven.
3. **Supply-chain criterion evidence is not attached to legacy entries.** Store each runtime component's scan evidence under `security/evidence/supply-chain/`: the SBOM digest, the Grype and OSV results, the tool versions, the date, and the pass result under ADR-0049. When full ADR-0054 records are written (Part C, IOT-WO-06, or the backfill before 2027-04-20), their `supplyChain` criterion links to that file. This replaces the second sentence of the Part B prompt's item 3.
4. Everything else in Part B stands, including the stop rule for unfixable Critical or High findings.

## Amendment 5 (architect, 2026-10-20): Part B day-one findings under ADR-0049

**Status:** Approved (owner, 2026-10-20), including the item 3 waiver: "I waive the 14-day cooling-off for the Tomcat KEV fix if needed".
**Why:** The first scan ([run 39427228778](https://github.com/amazen33/EdgePulse/actions/runs/39427228778)) found 74 Critical and 559 High findings (scanner severities), 270 of them with no fix available, and one KEV (CVE-2025-24813, Tomcat 10.1.30 in identity). The Part B prompt's stop rule ("any unfixable Critical or High") was stricter than ADR-0049, which this amendment applies instead.

1. **Policy as written in ADR-0049.**
   - Findings with **no fix available** are report-only: no exception, and they stay visible in the nightly issue.
   - A fixed Critical blocks. A fixed High blocks 14 days after it is first seen, or at once if a PR introduces it.
   - KEV findings are never excepted.
2. **Fix now, in Part B** (versions at least 14 days old, except as item 3 says):
   - **Identity runtime:** override the Spring-managed versions with patched versions within the same minor lines (Tomcat at least 10.1.35, plus any other managed library with an in-line fix). No Spring Boot or Spring Framework line change; that is Part C.
   - **Maven plugins and test-scope dependencies:** bump to fixed versions.
   - **Images:** move to the newest digest at least 14 days old for the kind node, the three Cilium images, the CNPG operator and the CNPG PostgreSQL image. For PostgreSQL, evaluate CNPG's **minimal** image flavour, and report the reduction. The TB image stays at 4.3.1.6 unless a newer 4.3.1.x patch at least 14 days old exists; never fork or rebuild TB.
   - **Rescan,** then update the licence-register pins and `imageSBOM` entries using the re-fingerprint ruling, and record supply-chain evidence.
3. **KEV expedite.** The owner waives the 14-day cooling-off for the Tomcat fix, if the KEV-fixed patch is younger than 14 days (ADR-0049 expedite rule).
4. **The initial exception list** covers only what remains **with** a fix available after item 2:
   - one entry per Critical (30 days at most), and Highs grouped per image and package (60 days at most);
   - each entry referencing the remediation work order that applies the fix: **IOT-WO-08**, image and dependency refresh, due 2026-11-19 (the 30-day Critical limit). Findings that need a newer Spring line reference **IOT-WO-02 Part C** instead.
   - The owner approves the list in the Part B PR.
5. **Order change:** Part C (Java 21, then the Spring line decision) moves **before** Part D, because the identity service's remaining Spring-line findings can only be fixed by a supported Spring line.

### Ruling (architect, 2026-10-20): Amendment 5 patches on lines out of public support

1. **Only supported lines are upgraded in Part B.** Upgrade a runtime component only if its line is in public support, so that a **full, verified** ADR-0054 record is true. Tomcat 10.1 qualifies; build-tool, test and image work is unaffected.
2. **Lines out of support stay unchanged:** Spring Framework 6.1.x, Spring Boot 3.3.x and Jackson 2.17.x (and any other runtime component in the same position). They keep their `legacy-pending` record and fingerprint unchanged. No `activitySupport` pass is recorded, and no legacy admission is extended.
3. **Their fixable findings go into the initial exception list referencing IOT-WO-02 Part C**: one entry per Critical (30 days at most), and Highs grouped per package (60 days at most).
   - Part C's **due date is 2026-11-19**, the 30-day Critical limit. Part C moves to the supported Spring Boot line, which on today's support calendar is the 4.x line.
   - Its stop-and-report breakage analysis must arrive early enough for that date. The owner decides the Spring path as soon as Part B merges.
4. **The PR lists each out-of-support component:** current version, newest public patch and its date, the support end date with its source, the findings, and the Part C reference.

## Amendment 6 (architect, 2026-10-31): merge-ready Part C, the Spring Boot 4.1 line

**Status:** Approved (owner, 2026-10-31).
**Deadline:** the 16 `IOT-WO-02 Part C` exceptions expire **2026-11-19**. The PR must be open by **2026-11-07** and merged by the **2026-11-12** checkpoint.

### Trial results (branch `codex/iot-wo-02-c-trial`, commits `e5cf4d3`, `3f7eaa6`, `9f48881`)

- **Target:** Spring Boot **4.1.2**. Spring Boot 4.1.x and Spring Framework 7.0.x have OSS support until 2027-07-31 (spring.io; calendars in `security/evidence/iot-wo-02-c/trial-2026-10-31/`). Spring Boot 3.x has no OSS-supported line left.
- **Build:** `mvn clean verify` passes with 214 identity and 61 contract tests, including REST/gRPC equivalence, ArchUnit and the separate-JVM runtime-logging probes. The Java and naming gates pass on Linux CI.
- **Findings** (Grype on the identity runtime SBOM, Linux CI run 41227933548): `main` has 43 findings (1 Critical, 16 High); the trial has **1** (1 High: Guava GHSA-xxph-c9ww-hj94, also present on `main` and not caused by the upgrade). **All Spring MVC, Spring Boot and Jackson 2.17.2 findings behind the 16 Part C rows are gone.**

### Scope of the merge-ready PR (start from the trial branch, rebased on `main`)

1. **Keep the trial's code changes as they are:**
   - Spring Boot 4.1.2; the unused Spring Cloud BOM removed; Tomcat 11.0.27 from Boot's BOM (the Tomcat 10.1.60 overrides removed);
   - `spring-boot-starter-webmvc-test` replaces `spring-boot-starter-test`;
   - JSpecify excluded under the IOT-WO-08 annotation-only ruling (evidence: `jspecify-1.0.1-annotation-only.json`);
   - the Log4j 2.26.1 override kept (Boot 4.1.2 manages 2.25.5, below the ADR 0027 floor);
   - `protobuf-java-util` pinned to `protobuf.version` (Boot 4.1's BOM would split the protobuf family);
   - **SnakeYAML out of the shipped runtime:** `application.yml` becomes `application.properties` with the same keys, and SnakeYAML is excluded. It can't pass ADR-0054's governance or security-process criteria.
   - **Test-only libraries move to test scope:** `json-schema-validator`, `jackson-databind` 2.x and `jackson-dataformat-yaml` serve only `CfgSchemaValidationTest`, and no main code uses them. They return to compile scope, with full records, when main code reads `cfg.yaml`.
   - **Already admitted versions kept:** `gson` 2.10.1, `j2objc-annotations` 1.3, `slf4j-api` 2.0.16, and gRPC 1.84.0 (`grpc-bom` imported before Spring Boot's BOM).
2. **Licence gate:**
   - review every newly imported BOM's licence declaration in `security/maven-bom-licence-evidence.json`, as the trial did for Jetty 12.1.14. The next one is the BOM declaring "EPL-2.0 or GPL-2.0 with Classpath exception". Build-tool BOMs may carry the ADR 0026 families;
   - **full verified ADR-0054 records** for every new or changed shipped runtime component: the Spring Boot 4.1.2 modules, Spring Framework 7.0.10, Tomcat 11.0.27, Micrometer 1.17.2, Jackson 3.1.7 (`tools.jackson`) and the annotations it uses, `commons-logging` 1.3.6, `protobuf-java-util` 3.25.9, and anything else the final resolved tree shows;
   - **removal-only retirement** of legacy entries whose components leave the runtime;
   - stop and report any component whose record can't truthfully pass.
3. **Supply-chain gate:** remove the 16 `IOT-WO-02 Part C` rows, citing the trial's scan and the PR's own gate run as evidence. The Guava High isn't Part C: it goes to IOT-WO-08 (a refresh, or an exception with first-seen evidence before its 14-day threshold).
4. **Documentation:** the runtime baseline note (Spring Boot 4.1.2, Spring Framework 7.0.10, Java 21); the status lines in `CLAUDE.md`, `AGENTS.md` and `README.md`; a CHANGELOG entry. No new ADR: ADR 0021 already requires a supported Spring line, and this amendment records the rest.

### Acceptance

- `mvn clean verify` passes, with 214 identity and 61 contract tests or more.
- CI is green on every required check (`java-platform-bootstrap`, `naming-gate`, `release-checks`, `licence-gate`, `supply-chain-gate`), with no `IOT-WO-02 Part C` exception left.
- Every new runtime component has a full verified record. Nothing is recorded without evidence.
- When it merges, MS1 needs only Part D (the quality gate) and its receipt.

### Review dispositions (owner, 2026-11-02, PR #60)

- **Commons Logging 1.4.0** replaces the 1.3.6 named in item 2: accepted. It is the project's current release, and the build and runtime-logging tests pass.
- **Spring Session BOM 4.1.1:** the POM declares "Broadcom Foundation License" with no URL; the exact-tag `LICENSE.txt` is Apache-2.0. Apache-2.0 accepted for this POM-only import, which is never on a classpath. Re-check at the next Spring Boot upgrade.
- The 22 Spring Boot, Spring Framework and Micrometer records pass maturity only once ADR 0014's 14-day cool-off ends on 2026-11-05. No waiver.

## Amendment 7 (proposed, 2026-11-23): PGDG PostgreSQL coverage

**Status:** Proposed. On 2026-12-12 the owner authorized continued report-only probing. The proposed use of the derived Grype input for enforcement and the fail-closed coverage rule await a separate decision.
**Implementer:** Codex, after approval, on branch `codex/iot-wo-02-pgdg-coverage`.
**Why:** the [coverage evidence](../../security/evidence/supply-chain/pgdg-coverage-gap-2026-11-23.md) shows that the pinned Grype checks the CNPG image's PGDG packages (`postgresql-18`, `postgresql-client-18`, `libpq5` at `18.6-1.pgdg13+2`) only against Debian trixie, which ships PostgreSQL 17. So no PostgreSQL server or libpq CVE reaches the gate. PostgreSQL 18.7 fixes 52 of them: 38 High by the CNA's CVSS, no Critical, and none in KEV 2026.11.20.

**No ADR change:** ADR 0014 Decision 1 says Grype scans images and SBOMs. Decision 2 already puts bundled dependencies in scope. This amendment adds a Grype input derived from the reviewed Syft SBOM, run with the same pinned binary and database snapshot. A general policy for third-party OS repositories would need an ADR. This amendment covers only PGDG.

### Options considered

| Option | Result | Disposition |
| --- | --- | --- |
| 1. Use CPE matching for dpkg packages | Grype 0.119.0 uses CPEs for dpkg only on end-of-life distros. Syft's generated CPEs (`postgresql-18`, Debian version strings) would not match NVD's `postgresql:postgresql` anyway. | Rejected |
| 2. Keep Syft's binary-classifier packages (turn off file-ownership overlap exclusion) | Changes every reviewed image SBOM and the licence gate's `imageSBOM` hashes. It also adds generic binaries for all images, and NVD ranges cannot see Debian and Ubuntu backported fixes, so false positives follow. | Rejected |
| 3. **PGDG upstream CPE pass** | For each PGDG server package, the same pinned Grype and database snapshot scan `cpe:2.3:a:postgresql:postgresql:<upstream>`. PGDG builds upstream minor releases, so the minor version is the fix level. NVD and Anchore's overrides already carry `>= 18, < 18.7` ranges for the sampled CVEs. | **Recommended** |
| 4. Match the PGDG subset against Debian forky or sid (`--distro`) | Gives real Debian fix versions, and dpkg ordering of `.pgdg13+N` works. But `postgresql-18` leaves sid and forky once Debian moves to PostgreSQL 19 (19 RC2 came out on 2026-11-12), and coverage would then disappear without notice. | Fallback for fix data only (item 3) |
| 5. Another scanner, or a PGDG feed | There is no PGDG or PostgreSQL machine-readable feed. Another scanner would change ADR 0014, which excludes Trivy. | Rejected |
| 6. Report-only disclosure or a minor-version staleness rule | Honest, but gives no CVE IDs and no KEV join. A staleness rule would add postgresql.org as a new unpinned source. | Interim only (item 5) |

### Scope (once approved)

1. **PGDG upstream pass,** in `tools/ci/edgepulse_supply_chain.py` only. The ADR-0049 port `tools/ci/supply_chain.py` is not changed.
   - From each scanned SBOM, including baseline inputs, select the dpkg packages whose version matches `^(\d+)\.(\d+)-[0-9A-Za-z.]+\.pgdg\d+\+\d+$` and whose source package (or name) is `postgresql-<major>` with the same major. The upstream version is `<major>.<minor>`.
   - Run the pinned Grype once per image and source package, on `cpe:2.3:a:postgresql:postgresql:<upstream>:*:*:*:*:*:*:*`.
     - Use the scan's `GRYPE_DB_CACHE_DIR` and `GRYPE_DB_AUTO_UPDATE=false`.
     - Do not run a second database update.
     - Keep the raw output as `<digest>.pgdg.grype.json`.
   - Record each match against the image target, using the SBOM identity (package `postgresql-18`, version `18.6-1.pgdg13+2`), with scanner `grype` and `packageClass` `deb (PGDG, upstream CPE)`.
     - Severity and fix come only from Grype's output.
     - `classify_image_findings` sets "introduced" and first-seen as it does for other findings, so ADR 0014's rules and the exception rules apply unchanged.
   - The reviewed SBOM bytes are read, never rewritten, so the licence gate is unaffected.
2. **Coverage rule (new, fail-closed).** Every dpkg package with a `.pgdg` version in a scanned image must be handled by item 1 or listed in a new reviewed map, `security/os-package-coverage.json`, which names its matching route and evidence. Otherwise the gate fails with "uncovered third-party OS package". This rule:
   - keeps `postgresql-common` and `postgresql-client-common` honest: the probe shows whether Debian trixie records cover them;
   - catches later additions, such as CNPG's `standard` flavour with PGDG extensions, or a new PostgreSQL major.
3. **Probe first.** Before any PGDG finding counts, item 1 runs in report-only mode for the current digest and the next 18.7 candidate, and the output is attached. The report-only probe (`tools/ci/edgepulse_pgdg.py`, with regression tests in `tools/ci/tests/test_edgepulse_pgdg.py`) already runs in the gate from the proposal PR onward. It records the loss point (dpkg-pass matches and the database's rows per OS) and the upstream CPE route with a fixed-version control. It also records a Debian 14 route. Acceptance:
   - the PR records how many of the 52 CVEs match, and each of the four sampled CVEs matches;
   - Grype reports `fix.state: fixed` with `18.7`;
   - the 18.7 candidate has none of the 52.

   If Grype gives no fix versions for CPE matches, the findings are report-only under Amendment 5 item 1 and could never block. In that case **stop and report**. The owner then decides on option 4 for fix data, or on another route.
4. **Report.** The Markdown report gets one line per image for the PGDG pass: the packages, the derived upstream version and the match count. A zero is then visible, not silent.
5. **Interim.** Until this amendment takes effect, the evidence record is the disclosure. A passing PostgreSQL row does not cover PostgreSQL server or libpq CVEs. Nothing here adds an exception or changes a pin or gate rule.
6. **Docs:** add the PGDG pass and the coverage rule to the gate section of `security/README.md`, and add a CHANGELOG entry.

### Gate impact and order

- On digest `37ade18d…`, item 1 would add up to 52 findings. The PR does not introduce them, because the digest is unchanged. Under Amendment 5, each High with a fix then blocks 14 days after it is first seen.
- **Owner decision:** the first-seen anchor. The default is the first run that evaluates these findings, using the state in tracking issue #52. The alternative is the 18.7 publication date, 2026-11-12, which would make the Highs block at once. Do not backdate without that decision.
- CNPG build `18.7-202611122305` (`b98ae0b7…`) clears cool-off at 2026-11-26T23:16:17Z. If the IOT-WO-08 refresh to it lands first, or within 14 days of item 1, none of the 52 should block.
  - The refresh does not change the glibc and krb5 rows, because their versions are the same in that build.

### Proposed disposition of the 52 server findings

This is for owner decision. A-6 in IOT-WO-08 covers only the Debian OS packages.

- **Remediate by refresh, with no exception.** The fix is the partial CNPG refresh to `18.7-202611122305` that A-6 names (eligible 2026-11-27), due by the A-6 owner checkpoint on **2026-12-07**. That is 14 days after the first recorded observation on 2026-11-23. The refresh PR must show, through the probe, that `postgresql-18` is at 18.7 and that none of the 52 CVEs is still affected.
- **Until the refresh:** the findings are known, uncovered and report-only, and no exception can attach to them.
  - A-6's undeployed condition applies here too.
  - A KEV listing of any of the 52 expedites the refresh, as an owner decision.
- **If the refresh misses 2026-12-07,** the owner decides between an evidenced exception (once item 1 emits the findings) and keeping the image blocked.

### Acceptance

- Planted tests in `tools/ci/tests/` cover:
  - deriving the CPE and the upstream version;
  - findings that keep the SBOM identity;
  - an unknown PGDG package that fails the gate;
  - no database update during the pass;
  - non-PGDG packages left untouched.
- The supply-chain gate artifact shows the PGDG pass for the CNPG image, with its match count and fix states.
- Scanners, `security/toolchain.lock.json` and ADR 0014 are unchanged. No exception is added.

### Not in scope

- **Twinfra.** Its ADR-0049 engine may have the same gap for PGDG-based images. This was not checked, because Twinfra is read-only here.
- **Other third-party OS repositories.** Item 2's map handles them when they appear.
