# PGDG PostgreSQL coverage gap in the supply-chain gate

Evidence for the proposed
[IOT-WO-02 Amendment 7](../../../docs/work-orders/IOT-WO-02-gates-and-runtime-baseline.md#amendment-7-proposed-2026-11-23-pgdg-postgresql-coverage).
Recorded **2026-11-23**. This is a static reading of an existing CI artifact
and public pages. No image was pulled, run or deployed. No gate rule,
exception, pin or scanner is changed here. The
[machine record](pgdg-coverage-gap-2026-11-23.json) has the hashes, the
package records and the 52 CVEs.

## Finding

The gate never reports PostgreSQL server or libpq CVEs for the CNPG image
`ghcr.io/cloudnative-pg/postgresql@sha256:37ade18d…`
(`18.6-202610050823-minimal-trixie`). PostgreSQL 18.7 (2026-11-12) fixes 52
CVEs that affect 18.6. By the CNA's CVSS v3 scores, 38 are High, 12 Medium,
2 Low and none Critical. 43 are in the core server, 6 in the client and 3 in
contrib modules. None is in CISA KEV catalog 2026.11.20. The gate shows none
of them. A passing PostgreSQL row therefore does not show that the server has
no known CVEs.

## Source

Supply-chain gate run
[45132416685](https://github.com/amazen33/EdgePulse/actions/runs/45132416685)
(PR #70 head `ae3fa423`), artifact `edgepulse-supply-chain-45132416685`.
Syft 1.52.0 and Grype 0.119.0 were used with DB schema v6.1.10, built
2026-11-23T06:28:32Z.

- The Syft SBOM has 140 artifacts, all `deb`. The distro is Debian 13.7
  (trixie).
- The PGDG packages are `postgresql-18`, `postgresql-client-18` and `libpq5`
  at **`18.6-1.pgdg13+2`**, plus `postgresql-common` and
  `postgresql-client-common` at `293.pgdg13+1`.
  - Syft writes them as `pkg:deb/debian/…?distro=debian-13.7`.
  - The only sign of PGDG origin is the `.pgdg13` version suffix. The
    maintainer field is the same as in Debian, and dpkg status records no
    repository origin.
- Grype found 479 matches, all from the `dpkg-matcher` in namespace
  `debian:distro:debian:13`. **None is for a PostgreSQL or libpq package.**
- No other image in the artifact has a third-party-repository OS package.

## Why matching fails

1. **Distro namespace: this is the cause.** Grype's dpkg matcher (v0.119.0,
   `grype/matcher/dpkg/matcher.go`) searches only the image's distro
   namespace. It looks up the exact package name and each source package
   name, so `postgresql-18` is searched for all three binary packages.
   Debian trixie ships PostgreSQL 17: the Debian security tracker lists
   `postgresql-17` 17.12-0+deb13u1 for trixie, and `postgresql-18` only for
   forky and sid (18.7-1). So `debian:13` has no `postgresql-18` records to
   match.
2. **No PGDG data source.** Grype's vulnerability DB has no apt.postgresql.org
   provider. The PostgreSQL security page links no machine-readable feed
   (CSAF, OSV or JSON).
3. **CPE fallback is off for dpkg, by design.** The dpkg matcher uses CPEs
   only for end-of-life distros (`use-cpes-for-eol`, false here). Even if it
   used them, Syft's generated CPEs would not match:
   - they use products such as `postgresql-18` and `libpq5`, but NVD uses
     `postgresql:postgresql`;
   - they carry the Debian version string, not the upstream version.
4. **Syft drops the binary classifier's result.** Syft ran its `postgresql`
   binary classifier with
   `exclude-binary-packages-with-file-ownership-overlap: true`, so binaries
   owned by a dpkg package are removed. Not verified: whether the classifier
   matched the server binary before it was removed.
5. **The version scheme is not the cause.** A port of dpkg's `verrevcmp`
   gives `18.6-1.pgdg13+2 < 18.7-1` and `18.7-1.pgdg13+1 > 18.7-1`. A Debian
   fix version would compare correctly if a record existed.

## Checks for the proposal

These were checked on 2026-11-23, from public pages:

- Grype 0.119.0 accepts a bare CPE input (`grype/pkg/cpe_provider.go`,
  prefix `cpe:`). The stock matcher matches by CPE when `stock.using-cpes` is
  true, which is the gate's effective setting.
- The sampled CVEs are CVE-2026-6460, -120151, -116330 and -14661.
  - NVD shows them as *Awaiting Analysis*, with no configurations.
  - Anchore's `nvd-data-overrides` already gives each one
    `cpe:2.3:a:postgresql:postgresql:*` with the bounds `>= 18, < 18.7`.
- Not verified:
  - the other 48 CVEs;
  - whether the 2026-11-23 DB snapshot contains these overrides;
  - whether Grype reports a fix version for CPE matches;
  - whether the DB holds `postgresql-18` under `debian:14` or
    `debian:unstable`. Vunnel's release map emits forky as `14` and sid as
    `unstable`.

  Amendment 7's probe must answer these questions before any finding counts
  toward the gate.

## Proposed disposition of the PostgreSQL server findings

This is for the owner's decision. It is separate from A-6, which covers only
the Debian OS packages and records this gap as uncovered.

- **Identity.** The finding is on the CNPG PostgreSQL image at `37ade18d…`,
  package `postgresql-18` at `18.6-1.pgdg13+2`. It also covers `libpq5` and
  `postgresql-client-18`, which come from the same source. The 52 CVEs are
  fixed upstream in 18.7. None is in KEV, and none is Critical; 38 are High
  by the CNA's CVSS.
- **Disposition: remediate by refresh, with no exception.**
  - The fix is the partial CNPG refresh to `18.7-202611122305` that A-6
    already names, eligible 2026-11-27.
  - It is due by the A-6 owner checkpoint, **2026-12-07**. That is 14 days
    after the first recorded observation (2026-11-23, this record), which
    matches the High-with-fix window that Amendment 5 would apply.
  - The refresh PR must show, through the probe, that `postgresql-18` is at
    18.7 and that none of the 52 CVEs is still affected.
- **Until then: known, uncovered and report-only.**
  - The gate cannot emit these findings, so no exception can attach to them,
    and none is needed.
  - A-6's condition applies here too: deploying the image voids this
    disposition.
  - If any of the 52 enters KEV, the refresh is expedited under ADR 0014's
    rule, which is an owner decision.
- **If the refresh misses 2026-12-07,** the owner decides. Either an
  evidenced exception proposal is made once Amendment 7 emits the findings,
  or the image stays blocked. This record proposes no exception.

## Report-only follow-up, 2026-12-12

The owner directed: “continue #71 in report-only mode.” Gate enforcement
and the first-seen anchor await a separate decision.

The [PR probe](https://github.com/amazen33/EdgePulse/actions/runs/48994530755)
and [push probe](https://github.com/amazen33/EdgePulse/actions/runs/48994528031)
evaluated the current CNPG index
`sha256:b98ae0b74a12f20ccff32219be0e33fdd35c7e2e8e73c8bff9173f1128e167d1`.
Both produced probe JSON SHA-256
`ab8675b19838a240a8f073bd37663b85f372a6fcfe06cea400d0f102d7753119`
with the Grype DB built on 2026-12-12T06:22:59Z.

- The trixie dpkg matcher produced zero matches for the 18.7 server,
  client and libpq packages. The subset evaluated against the Debian 14
  namespace had zero matches. The earlier
  [18.6 control](https://github.com/amazen33/EdgePulse/actions/runs/45718525481)
  found all 52 advisories with available fixes.
- The 18.7 CPE route returned CVE-2017-8806. The
  [Debian tracker](https://security-tracker.debian.org/tracker/CVE-2017-8806)
  identifies the affected product as the historical `postgresql-common`
  scripts. The current SBOM has `postgresql-common` and
  `postgresql-client-common` `294.pgdg13+2`, above Debian's fixed
  trixie version `278+deb13u1`. The raw CPE hit stays in the report.
  Coverage for the other `postgresql-common` advisories remains open.
- The verified December 7 [candidate SBOM](https://github.com/cloudnative-pg/postgres-containers/pkgs/container/postgresql)
  binds index `sha256:549fb90bb0f5ec531b2e26fb3181f94f616e57d3e9661437522f0532860672c9`
  to linux/amd64 `sha256:4f8d030cd461fb13257be5b44cd64dbe0cd84d8984b8cc2b9526b659f0bb7ad7`.
  It contains server and client `18.7-1.pgdg13+5` and libpq
  `19.0-2.pgdg13+1`. The regression fixture covers a separate
  `postgresql-19` source group for libpq. See the exact-digest result below.

Both current probe runs reported the 60 existing image gate blockers.
Their coverage output does not participate in the gate result.

### December 7 exact-digest candidate

The [isolated hosted Linux run](https://github.com/amazen33/EdgePulse/actions/runs/49004419357)
used the pinned Syft and Grype binaries and one valid Grype DB built at
`2026-12-12T06:22:59Z`. Syft's manifest matched the publisher's
linux/amd64 digest above. The downloaded
[artifact](https://github.com/amazen33/EdgePulse/actions/runs/49004419357/artifacts/16629389231)
matched `sha256:2fd6ec05ce94f0979ea05e0bc290bda981d6f17e95f80e559f2af45ccd3bfad8`. The Syft SBOM SHA-256 is
`79bc684162dfb7f617c20f8012deb8629d9c9d881ae4476bd8445a2e986421ae`, and the probe JSON SHA-256 is
`63f4f37de22f9281e6aa554352dfac32fe88cca1dea151f935fcf56979c8a7ff`.

| Group bound to the Syft SBOM | Trixie dpkg matches | Debian 14 route | Upstream CPE route |
| --- | ---: | ---: | --- |
| `postgresql-18`, server and client `18.7-1.pgdg13+5` | 0 | 0 | CVE-2017-8806, no fix version returned |
| `postgresql-19`, `libpq5` `19.0-2.pgdg13+1` | 0 | 0 | CVE-2017-8806, no fix version returned |

None of the 52 previously recorded PostgreSQL 18.6 advisories matched
either group. The sole CPE match in both groups concerns the historical
`postgresql-common` scripts. This image carries `postgresql-common` and
`postgresql-client-common` `297.pgdg13+1`, above the fixed version listed
by [Debian](https://security-tracker.debian.org/tracker/CVE-2017-8806).
The raw reports preserve the match. The trixie matcher has zero records
for the two PGDG source groups, so these results document the coverage
gap. Assessment remains report-only. The image still carries glibc
`2.41-12+deb13u5` and deployment remains blocked.
