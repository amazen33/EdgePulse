# IOT-WO-09: EdgePulse ThingsBoard runtime image (replaces the A-5 bridge)

**Status:** Owner-approved on 2026-12-12. The [runtime-image ADR](../adr/XXXX-proposed-tb-runtime-image.md) records the approval and 14-day digest publication clock. Human merge issues the work order.
**Author:** Claude · **Implementer:** Codex, as the Enterprise Senior cloud engineer · **Branches:** `codex/iot-wo-09-build` (Part A), `codex/iot-wo-09-swap` (Part B)
**Decision:** the TB runtime-image ADR (proposed); ADR 0014 / Twinfra ADR-0049; ADR 0020 Decision 1; ADR 0028 Decision 3; Twinfra ADR-0054.
**Start gate:** The owner approved the revised ADR, and PR #70 has merged. Start Part A under the issued work order with qualified inputs. Keep deployment blocked.
**Deadline:** A-5 and A-8 expire on 2026-12-23. The approved publication clock puts Part B after that date. Keep deployment blocked and take any expired-row disposition through a separate owner review.

Everything here is a target. No image exists, and no item claims a capability until its PR merges with the evidence named below.

## Why

Use the exact 4.3.1.9 release digest named in the ADR as the byte source. The December 12 candidate scan still has OpenSSL, glibc and bundled Tomcat findings. This work remediates the Debian packages and preserves the upstream TB files. The owner selected this scope on December 12.

## Source preflight, 2026-12-12

The Docker Hub index and linux/amd64 manifest and configuration bytes
matched their SHA-256 digests. The source release cleared its 14-day
window on 2026-12-08 at 18:34:29 UTC. The
[December 12 Syft artifact](https://github.com/amazen33/EdgePulse/actions/runs/46156037331/attempts/3)
records the same linux/amd64 manifest. Its downloaded ZIP SHA-256 was
`a18c0f7007ea97c57f7aea935ae5877d16c899fb674dec425e8bea8f234d74d0`.

| Installed packages | Source version | Rebuild floor |
| --- | --- | --- |
| `openssl`, `libssl3t64`, `openssl-provider-legacy` | `3.5.9-1~deb13u1` | `3.5.10-1~deb13u1` |
| `libc-bin`, `libc6` | `2.41-12+deb13u5` | `2.41-12+deb13u6` |
| Embedded Tomcat | `10.1.61` | Preserve upstream bytes. The eight Tomcat findings need a separate disposition. |

Part A still needs the complete offline file manifest, verified source
licence admission and signed Debian package lock. Record the exact
selected snapshot and every dependency before producing a candidate.

### Signed Debian security package index

GnuPG verified the [2026-12-08T17:36:12Z snapshot InRelease](https://snapshot.debian.org/archive/debian-security/20261208T173612Z/dists/trixie-security/InRelease)
against the [Debian 13 security archive key](https://ftp-master.debian.org/keys.html)
`5E04A1E3223A19A20706E20F9904613D4CCE68C6`. The signed release is dated
2026-12-08T17:35:36Z. InRelease SHA-256 is
`1cd5e336e115293a9c393cd7397cba1a3dbf8910021ee0e14048ac7380f02f6c`.
The downloaded `main/binary-amd64/Packages.xz` matched the signed SHA-256
`c459697780ff82fdfaa41f268917e957113fe6683b03e569fa53eadaa61c9466`.

| Binary | Version | `.deb` SHA-256 from the signed index |
| --- | --- | --- |
| `libc-bin` | `2.41-12+deb13u6` | `dd40c7d860e114b554160c0c2834b91dd2d8f01d0ed20c7c429621aee15dd3b0` |
| `libc6` | `2.41-12+deb13u6` | `e9bb3497fa0def62266ef6300d07ce830ef52d52922352723417d3719ef87f0e` |
| `libssl3t64` | `3.5.10-1~deb13u1` | `0637cf06d62cb22ef7b285b2e9b43a2ad6c27efcd6cc477e4b17115ded573031` |
| `openssl` | `3.5.10-1~deb13u1` | `e525d011b6f9911b831260b9204e421c0fc1c3bf007b0070d4928ee7f7f4b890` |
| `openssl-provider-legacy` | `3.5.10-1~deb13u1` | `15c713d20c7a6793d71cd1fc701410d4dd263ca4dd993361387dce1d48bb0bda` |

These five signed index entries support the input cutoff. Part A still
verifies the downloaded `.deb` bytes, the rest of the dependency closure
and the source licence and file manifest.

## Rules for every item

- **Never start TB** (ADR Decision 7). Starting TB voids A-5 and A-8 and violates the A-9 no-start condition. Pulling, scanning, reading layers, building with `COPY`-only TB stages, pushing and attesting are allowed. Running any container from an image or stage that holds TB files is not.
- Never change a TB byte. If TB file parity fails, stop. Never "fix" a difference by editing TB files.
- No TB 4.4.0+ and no BUSL-1.1 component, in any form.
- The ported scanners, ladder, schemas and ADR 0014 and ADR 0028 rules stay unchanged. New checks are EdgePulse wiring, marked with the ADR.
- No `deploy/` or `.vscode/` path is committed. No force-push. Every PR lists its before and after exception and finding counts.

## Planning dates

| Date (UTC) | Step |
| --- | --- |
| 2026-12-12 | Candidate source and Debian base manifest hashes verified. Final source admission, signed package lock and offline TB file manifest await Part A. |
| 2026-12-18T05:13:18Z | Fixed OpenSSL packages reach 14 days. |
| 2026-12-22T17:36:12Z | Earliest possible Part A lock with fixed glibc. Actual input eligibility uses the selected base and signed snapshot. |
| 2026-12-23 | A-5 and A-8 expire. |
| After publication and 14 full days | Approved Part B timing. An image published at the earliest input cutoff would reach 14 days on 2027-01-05T17:36:12Z. Actual timing depends on the published digest, final scan and Tomcat disposition. |

## Scope

### Part A: build definition, tooling and gate wiring (no pin change)

1. **Preflight.** Report each result, and stop if a check fails.
   - The upstream digest resolves on Docker Hub. Record its configuration, its dpkg package list with versions, and its TB file set (ADR Decision 3.1), read offline from its layers.
   - Recheck the selected 4.3.1.9 digest against the ADR and #75. Its manifest binds config `sha256:de65d21584214ec57125ee3c4367442cba4e6af4c6d62578e395afef4b3e5446` with user `thingsboard` and command `start-tb-node.sh`. Verify the full file set, register and any newer upstream patch before the build.
   - Every fixed version in the ADR package table is in the `trixie` or `trixie-security` suite indices at the chosen `T`, not only in the archive pool. Record each package's first-seen time and suite.
   - Recheck the eligible `trixie-slim` serial recorded in the ADR and select the base at the lock date.
   - For information only: report whether ThingsBoard's `thingsboard/openjdk25:trixie-slim` has a newer digest with the fixes.
2. **Build definition** under `images/edgepulse-tb-node/`:
   - `lock.json`, holding:
     - the TB source digest;
     - the base index and `linux/amd64` digests, with their publication times;
     - the snapshot timestamp `T`;
     - every Debian package as `name=version`, with its `.deb` SHA-256 and first-seen time;
     - `SOURCE_DATE_EPOCH`;
     - the builder versions and SHA-256s.
   - The build file, with these stages, in this order:
     1. the base plus the locked packages from the snapshot (including OpenJDK and the fonts);
     2. the `thingsboard` user and group with upstream's UID and GID;
     3. `java -version` in this TB-free stage;
     4. the TB files by `COPY --from` the upstream digest, with upstream's ownership and modes, and the dpkg stanza and the passwd and group lines carried byte-identical;
     5. upstream's image configuration and the OCI labels.

     **No `RUN` after the first TB file.**
   - `tb-files.manifest.json`: the upstream TB manifest (ADR Decision 3.2).
3. **Tooling** (for example `tools/ci/tb_runtime_image.py`), with no container execution:
   - an offline OCI layer reader that applies whiteouts;
   - manifest generation and comparison;
   - configuration parity;
   - package-set parity using Debian version ordering;
   - the cool-off check against first-seen times;
   - a build-definition lint, so no `RUN` follows the TB `COPY`;
   - static ELF `DT_NEEDED` resolution (P5) and the `start-tb-node.sh` path check (P6).
4. **Planted tests**, each of which must fail. One changed TB byte; a missing TB file; an extra file under a TB directory; a changed mode or owner; a changed `User` or `Cmd`; an extra Debian package; a package older than upstream's; an input inside its 14-day cool-off; a `RUN` after the TB `COPY`; a TB source that isn't the approved 4.3.1.x digest; a TB source with any SPDX other than `Apache-2.0`; an unverifiable provenance attestation; and a reproducibility mismatch.
5. **Workflow** `.github/workflows/tb-runtime-image.yml`:
   - **On PRs:** two independent builds without pushing, then reproducibility (P8), manifest and parity checks against OCI layouts. `contents: read` only.
   - **On `main` and `workflow_dispatch`:** the same build and checks, then a separate publish job that pushes to the private `ghcr.io/amazen33/edgepulse-tb-node` with `GITHUB_TOKEN` and attests SLSA provenance and the SBOM. Only the publish job holds `packages: write`, `id-token: write` and `attestations: write`, and it runs no scanner.
   - Every action is pinned by commit SHA. New actions and tools enter the licence register (as `github-action` and build-tool records) and the toolchain lock.
6. **Gate wiring** (EdgePulse only, marked with the ADR):
   - admission checks for `ghcr.io/amazen33/edgepulse-tb-node` references (ADR Decision 5.2);
   - `tb_refresh_evidence.py` extended to compare the upstream digest with the runtime digest (ADR Decision 5.5);
   - `packages: read` on exactly the scanner jobs that pull the private image, with no other permission change;
   - the weekly watch extended to the lock's inputs (ADR Decision 5.6).

   Each change has planted tests, and the existing suites keep passing.
7. **Licence records and evidence:**
   - the Debian base `base-os` record, with all six ADR-0054 criteria;
   - the OpenJDK qualification evidence, with all six criteria;
   - build-tool and action records.

   If the checker can't accept these without a schema change, stop and report.
8. **Documents:**
   - `CLAUDE.md` and `AGENTS.md` (kept identical) add `images/` to the repository layout;
   - `security/README.md` describes the runtime-image checks;
   - `tb-extensions/manifest.yaml` corrects `pinned_at` to 4.3.1.9 and records the runtime image as the distribution of the pinned version, with the customisation lists left empty;
   - a `CHANGELOG.md` entry.

### Part B: the swap and exception disposition

9. **Evidence on the built digest.** The digest built on `main`:
   - passes P1–P9 (ADR Decision 8);
   - passes a full Linux supply-chain scan and the extended TB comparison (net improvement, zero KEV, TB-file findings identical, every A-5 identity absent).

   Record it in `security/evidence/iot-wo-09/tb-runtime-image-<date>.{md,json}`: inputs, run IDs, commit, digest, attestation IDs and Rekor log index, reproducibility result, manifest hash and report hashes.
10. **The swap:**
    - replace the upstream reference in `charts/edgepulse-thingsboard/values.yaml` and `dev/kind/pins.json` with the runtime digest;
    - the upstream digest stays only in the build lock;
    - add the runtime image's register record (class `allowed`, `Apache-2.0`, all six criteria verified, never `legacy-pending`), and move the TB record's `locations` to the lock.
11. **A-5 and A-8 disposition**, in the same PR:
    - first confirm, for each of the 24 rows, that its package and advisory identity is absent from the runtime image's scan and that the row matches no scanned input;
    - then remove exactly those 24 rows, removal-only, keeping their exact blocks and block hashes in `security/evidence/iot-wo-09/retired-a5-tb-rows-<date>.json`;
    - the A-5 and A-8 proposal files stay immutable. Archive historical rows and hashes. Review any A-8 rows separately once their digest leaves all scanned inputs. A-9 pertains to the upstream source digest only;
    - the harness regression test allows exactly these removals and keeps its pin on the proposal hash.

    If any identity is still present in the runtime image, don't remove that row silently. Stop and report. The owner decides between a new runtime-digest row with fresh evidence and waiting for a fixed input.
12. **Records:** in this work order, record the Part B merge as the first qualifying replacement under A-5 condition 3. Record what remains blocked (below), and add a `CHANGELOG.md` entry.

## Acceptance (targets)

- **This PR:** the owner approved the revised ADR on December 12. At merge, assign the next free ADR number and update `docs/adr/README.md`. Merging issues this work order.
- **Part A:**
  - CI is green: `java-platform-bootstrap`, `naming-gate`, `release-checks`, `licence-gate`, `supply-chain-gate`, `tb-refresh-evidence` and the new runtime-image workflow;
  - every planted test fails as intended;
  - two builds give one digest;
  - no `RUN` follows the TB `COPY`;
  - the manifest is committed;
  - the build on `main` publishes an attested digest.
- **Part B:**
  - P1–P9 pass on the attested digest, and the gate is green with **no TB exception on the runtime digest** (any new row needs a separate owner approval);
  - the 24 A-5 rows are removed with their evidence;
  - the register records are verified;
  - the reviewed swap satisfies both cool-off checks and the exact-digest Tomcat disposition.
- **Every PR** states that TB was not started, and lists its exception and finding counts before and after.
- **Not acceptance:** runtime parity, deployment or any milestone. Part B is a **static replacement**.

## Blocked external verification (recorded as blocked, not passed)

- **Runtime parity R1–R7** (ADR Decision 8). MS3 has not been reached, IOT-WO-04 has not started, and the kind rehearsal is paused (IOT-WO-08 Amendment 2). They are preconditions for the first start of TB from this image, and each run needs owner approval.
- **Twinfra pulling the private image,** or mirroring it into Twinfra's registry (Twinfra ADR-0028): at MS3, under IOT-WO-04.
- **OpenShift live compatibility:** MS7 (ADR 0021 Amendment 1).
- **Legal review of distributing GPL base-OS packages:** needed before the package can be made public. It stays private until then.
- **An independent rebuild outside GitHub's runners:** not available. Reproducibility is shown between two GitHub-hosted builds only.

## Stop rules

Stop and report to the owner, without working around it, if:
- any TB byte or metadata difference appears, or a needed TB path can't be read offline;
- a needed fix is not in an eligible Debian 13 package. The KEV expedite applies only to KEV or actively exploited issues, through the owner;
- two builds differ;
- a new upstream 4.3.1.x digest appears;
- the licence checker or schema can't express the records unchanged;
- any step would need TB to start.

## Owner checkpoints

- **Revised ADR:** owner approval recorded. Human merge assigns the ADR number and issues the work order.
- **Part A:** confirm the qualifying signed snapshot, immutable base and source register record.
- **Before December 23:** review the A-5 and A-8 expiry disposition if the gate remains blocked.
- **Part B PR:** the owner reviews the exact artifact, full scan and removal evidence.

## Non-goals

- No TB source build, patch, re-pack, configuration change or customisation, and no TB 4.4.0+.
- No TB start, deployment, kind rehearsal resumption or Twinfra change.
- No chart change other than the image reference. No group-0 or arbitrary-UID change to TB paths (that is IOT-WO-04's finding and would need an ADR amendment).
- No change to ADR 0014 or ADR 0028 rules, the ported tools or the schemas. No signing policy for any other image. No platform other than `linux/amd64`.
- No exception for TB-file findings. Those follow ADR Decision 5.4.
