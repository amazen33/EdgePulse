# IOT-WO-08 PostgreSQL expiry disposition

Owner decision recorded on 2026-12-12. Keep PostgreSQL and ThingsBoard stopped.

## Evidence on main

Main `b7bc65f5b9be07e2224278f9e1dea28f5aad3777` pins CNPG PostgreSQL
`18.7-202611122305-minimal-trixie`, index
`sha256:b98ae0b74a12f20ccff32219be0e33fdd35c7e2e8e73c8bff9173f1128e167d1`.
The [December 11 nightly](https://github.com/amazen33/EdgePulse/actions/runs/48848218480)
records 31 blocking High findings on that digest, including 27 OpenSSL and
four glibc. A-7 covers 32 other findings, eight glibc and 24 krb5.
Its [approved evidence](../../security/evidence/vulnerability-exceptions/pg-18-7-bridge-2026-11-23.md)
restricts the bridge to the exact undeployed image.

The report JSON SHA-256 is
`9a3e17fa568b6bfefb4458c0885789eb1716dbd06e3f86edb27f1cf85104fea5`.
The downloaded artifact SHA-256 is
`c450ba61241848d496bb9a4fa4f252d406a0708481a0dc5c240296dd3cb708ed`.

The validator uses UTC dates and rejects a row when `expires < on`.
The 32 A-7 rows are within their date through 2026-12-14 UTC, then the
gate rejects the ledger from **2026-12-15 00:00 UTC / 02:00 Cairo**.
Expired rows can abort the gate before a new report is written. If that
happens, cite the abort and the last complete report separately.

## Candidate disposition

| Candidate | Verified result |
| --- | --- |
| [November 23 assessment](https://github.com/amazen33/EdgePulse/pull/77) | The [December 12 rerun](https://github.com/amazen33/EdgePulse/actions/runs/46177978579/attempts/3) reports 27 fixable High OpenSSL and eight fixable High glibc findings. The older package proof cannot establish current clearance. |
| December 7, `18.7-202612070809-minimal-trixie` | The [publisher's digest](https://github.com/cloudnative-pg/postgres-containers/pkgs/container/postgresql) has the fixed OpenSSL `3.5.10-1~deb13u1` and krb5 `1.21.3-5+deb13u2` packages. The four glibc packages are `2.41-12+deb13u5`, below the `deb13u6` fix. |

The December 7 index is
`sha256:549fb90bb0f5ec531b2e26fb3181f94f616e57d3e9661437522f0532860672c9`.
Its SBOM binds linux/amd64
`sha256:4f8d030cd461fb13257be5b44cd64dbe0cd84d8984b8cc2b9526b659f0bb7ad7`.
The digest-bound publication evidence is 2026-12-07T08:24:24Z.
Fourteen days end **2026-12-21 08:24:24 UTC / 10:24:24 Cairo**. The
[fixed glibc input](https://snapshot.debian.org/package/glibc/2.41-12%2Bdeb13u6/)
first appeared December 8 at 17:36:12 UTC. No verified fully fixed digest
can clear its publication cool-off by the A-7 expiry.

## Owner decision and removal timing

- The owner directed: “Let A-7 expire without renewal, prepare the removal-only PR”. Keep deployment and promotion blocked.
- Keep the removal-only PR in draft through 2026-12-14 UTC. Apply the removal at or after 2026-12-15 00:00 UTC / 02:00 Cairo. The [archive](../../security/evidence/iot-wo-08/retired-pg-18.7-a7-rows-2026-12-15.json) records the approved 32 rows and their block hashes. The PostgreSQL image remains pinned and subject to the strict gate.
- Qualify a replacement only after its own 14-day publication window,
  full comparison and licence review. Verify `postgresql-18` and `libpq5`
  separately using the report-only evidence in [#71](https://github.com/amazen33/EdgePulse/pull/71).
  The December 7 image carries PostgreSQL `18.7-1.pgdg13+5` and libpq
  `19.0-2.pgdg13+1`. Reconcile their advisory coverage on the selected digest.

At expiry the proposed ledger drops from 64 to 32 rows. The retained rows preserve their bytes and order.
