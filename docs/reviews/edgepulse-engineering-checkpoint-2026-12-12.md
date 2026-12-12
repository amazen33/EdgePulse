# EdgePulse engineering checkpoint, 2026-12-12

**Stable release and deployment are blocked.** This review covers the next
seven calendar days through December 19 Cairo. The reviewed source is
[main `b7bc65f`](https://github.com/amazen33/EdgePulse/commit/b7bc65f5b9be07e2224278f9e1dea28f5aad3777).
Use the [Dev stream](../../RELEASING.md) for reviewed engineering artifacts.
`v2.0.0-alpha.4` is the latest EdgePulse pre-release. The
[milestone records](../../MILESTONES.md) have owner receipts for MS0 and MS2.
Stable `v2.0.0` requires the accepted MS8 pilot and the same commit as the
accepted release candidate. MS1 still needs its blocking Part D quality
gate and receipt. The MS3 hosted run and the later readiness and pilot
receipts remain pending.

## Runtime and version review

| Scope | Current pin and newest verified candidate | Disposition |
| --- | --- | --- |
| ThingsBoard CE | `4.3.1.8` on main. Upstream `4.3.1.9` cleared age on December 8 at 20:34:29 Cairo. | The exact digest still has OpenSSL, glibc and Tomcat findings. The supported `4.2.2.9` line also pins Tomcat 10.1.61 and falls outside `4.3.1.x`. The 4.4 line falls outside compatibility and its BUSL licence is blocked. [Upstream releases](https://github.com/thingsboard/thingsboard/releases) [4.2.2.9 source](https://github.com/thingsboard/thingsboard/blob/v4.2.2.9/pom.xml) [#75](https://github.com/amazen33/EdgePulse/pull/75) |
| CNPG PostgreSQL | Main pins the November 12 `18.7` digest. The newest listed minimal-trixie build is `18.7-202612070809`. | The December 7 build clears age December 21 at 10:24:24 Cairo. It replaces OpenSSL and krb5 with fixed packages and still has glibc `2.41-12+deb13u5`. It needs `deb13u6` in a new digest with its own age and full scan. The previous 18.6 line reintroduces upstream PostgreSQL defects. [CNPG registry](https://github.com/cloudnative-pg/postgres-containers/pkgs/container/postgresql) [Vendor release notes](https://www.postgresql.org/docs/release/18.7/) [Exact Dec 7 probe](https://github.com/amazen33/EdgePulse/actions/runs/49004419357) |
| Java and Spring | Temurin `21.0.12.1+1`, Spring Boot `4.1.2` and Framework `7.0.10` are approved. Temurin `21.0.13.1+2` and Boot `4.1.3` with the Framework `7.0.11` line have aged at least 14 days. The Temurin release was published November 18 and the Windows ZIP was uploaded November 20. Boot and Framework patch releases were published November 19. | They are follow-up qualification candidates. Java 17 cannot meet the current Java 21 compiler and runtime contract. A Spring downgrade needs its own support, contract and licence evidence and cannot fix the blocked images. [Temurin release](https://github.com/adoptium/temurin21-binaries/releases/tag/jdk-21.0.13.1%2B2) [Boot releases](https://github.com/spring-projects/spring-boot/releases) [Framework releases](https://github.com/spring-projects/spring-framework/releases) |
| Identity dependencies | gRPC `1.84.0`, Protobuf `3.25.9`, Guava `33.7.2` and Log4j `2.26.1`. Age-qualified upstream candidates include gRPC `1.86.0` (November 24) and Guava `33.8.0` (November 2). | The resolved versions still need paired Protobuf compatibility, runtime and plugin licence evidence and a full scan for any change. These pins do not account for the current gate blockers. [gRPC releases](https://github.com/grpc/grpc-java/releases) [Guava releases](https://github.com/google/guava/releases) |
| Identity container and Compose | Drafts #78, #82, #83 and #84 have distinct scopes. | The quarantined #78 image reaches its age floor December 15 at 00:40:34 Cairo. Its exact artifact admission, review and startup authority are pending. Synthetic identity, log redaction and offline Compose are separate evidence. [#78](https://github.com/amazen33/EdgePulse/pull/78) [#82](https://github.com/amazen33/EdgePulse/pull/82) [#83](https://github.com/amazen33/EdgePulse/pull/83) [#84](https://github.com/amazen33/EdgePulse/pull/84) |
| Harness | kind `0.33.0` with Kubernetes `1.36`; kubectl `1.36.5`; Helm `3.19.0`; Cilium `1.20.2`; CNPG operator `1.30.1`. | Kind remains paused for a Brotli KEV. A kubectl client patch does not replace that node image. Same-line `1.36.7` is aged; `1.36.8` and the Helm `3.22.2` security release reach age December 23 and December 21 Cairo respectively. Cilium `1.20.5` and operator `1.30.2` were published November 17 and passed the age check and need exact-image qualification or a dated owner disposition before staleness on December 18 UTC. Operator `1.30.3` is still inside cool-off. [kubectl](https://github.com/kubernetes/kubernetes/releases/tag/v1.36.8) [Helm](https://github.com/helm/helm/releases/tag/v3.22.2) [Cilium](https://github.com/cilium/cilium/releases/tag/v1.20.5) [CNPG](https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.30.2) |
| Scanners and build | Syft `1.52.0`, Grype `0.119.0`, OSV-Scanner `2.6.0` and Maven `3.9.11`. | Newer scanner candidates `1.57.2`, `0.122.1` and `2.7.1` passed the age check. The work order ties the pins to Twinfra and reviewed scanner evidence, including Syft SBOM byte binding. Keep that control in the refresh review. [Syft](https://github.com/anchore/syft/releases/tag/v1.57.2) [Grype](https://github.com/anchore/grype/releases/tag/v0.122.1) [OSV-Scanner](https://github.com/google/osv-scanner/releases/tag/v2.7.1) |
| Hosted services | Twinfra `>=0.1.0 <1.0.0` is the target. Keycloak, Argo CD, OpenBao and other hosting services are outside the EdgePulse release pins. Keycloak `26.8.2` is an aged upstream release. | The deployed versions, WO-39 application and admission receipt, Keycloak integration, TB-to-PostgreSQL major-version compatibility and Argo consumer state remain unverified. [Keycloak release](https://github.com/keycloak/keycloak/releases/tag/26.8.2) [Hosted first-start review](../work-orders/IOT-WO-04-ms3-first-start-review-2026-12-03.md) |

Package age alone leaves licence, compatibility and scan verification open.
The registry checks found no newer compatible stable ThingsBoard tag or
CNPG PostgreSQL 18.7 minimal-trixie tag carrying the required fixes.

## Checks and evidence

- Local naming and release-structure checks passed. The pinned Helm 3.19.0
  archive checksum matched and all three chart profiles rendered. The
  restricted-v2 suite passed 11 tests. The local kind guard suite passed
  using kubectl 1.37.1 for the inert seed and mocks for workload commands.
  The chart can render a TB Deployment
  and a CNPG Cluster. A static search of main found no Argo CD Application
  or ApplicationSet manifest. External reconciliation remains unverified.
- Local Maven 3.9.11 with pinned Temurin `21.0.12.1+1` failed at the
  Windows `protoc` execution step in identity. The hosted run on #73
  carried the reviewed main application sources and passed 214 identity
  and 61 migration-contract tests. [Hosted Java](https://github.com/amazen33/EdgePulse/actions/runs/48997334583)
- Hosted licence, release and OpenShift checks on the same reviewed #73
  head passed. [Licence](https://github.com/amazen33/EdgePulse/actions/runs/48997334358)
  [Release](https://github.com/amazen33/EdgePulse/actions/runs/48997334582)
  [Render](https://github.com/amazen33/EdgePulse/actions/runs/48997334402)
- The December 12 main nightly aborted at Maven Central HTTP 429 before
  producing a report. The last complete main report, December 11, had 60
  blockers. A complete December 12 scan on the same unchanged pins in
  #73 reported 1,621 findings, 64 excepted, 29 TB and 31 PostgreSQL
  blockers, and zero KEVs within the six scanned images.
  [Aborted main run](https://github.com/amazen33/EdgePulse/actions/runs/49002047306)
  [Complete main report](https://github.com/amazen33/EdgePulse/actions/runs/48848218480)
  [Complete same-pin scan](https://github.com/amazen33/EdgePulse/actions/runs/48997334414)

## Decisions and critical path

1. Keep both workloads stopped. Review [#85](https://github.com/amazen33/EdgePulse/pull/85)
   for human removal-only merge at or after December 15 at 02:00 Cairo.
   The draft scan produced 63 PostgreSQL and 29 TB blockers after removing
   32 A-7 rows. Supply-chain CI is red and any merge decision must respect
   the repository gate. [Removal scan](https://github.com/amazen33/EdgePulse/actions/runs/48997335824)
2. Advance [#73](https://github.com/amazen33/EdgePulse/pull/73) as the
   approved ADR and work order. The exact rebuilt digest's publication
   clock starts after actual publication. If it publishes at the earliest
   verified input cutoff, the earliest cool-off ends January 5, 2027 at
   19:36:12 Cairo. Tomcat remains a separate exact-digest disposition.
   A-5 and A-8 expire December 23 UTC and the owner must decide the gap.
3. Keep [#71](https://github.com/amazen33/EdgePulse/pull/71) report-only.
   The December 7 probe separately evaluated PostgreSQL 18.7 and libpq 19.
   The sole CPE match was the historical `postgresql-common` advisory.
   The raw output remains evidence of limited PGDG coverage.
4. Confirm the actual hosting consumer and effective Argo sync settings
   before any future promotion. Keep the separate first-start decision
   pending until scoped live authorization and current artifact proof exist.
5. Proceed through the remaining milestone receipts, including MS1
   Part D, hosted MS3 and the MS8 pilot. This engineering checkpoint
   carries no release tag or runtime acceptance.
