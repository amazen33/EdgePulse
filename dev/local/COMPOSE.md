# Offline Compose preflight

[ADR 0029](../../docs/adr/0029-local-edgepulse-development.md) allows local
development independently of Twinfra. This is the static part of the
[local work package](../../docs/work-orders/IOT-WO-04-local-development.md).
**Runtime is blocked.** No launcher, image selection or first start is included.

## Validate from the repository root

```sh
python -B dev/local/test_preflight.py
python -B dev/local/preflight.py
docker compose -p edgepulse-review -f dev/local/compose.yaml config --quiet
python -B dev/local/preflight.py --readiness
```

The Python checks use the standard library. The optional Compose command
parses the file without starting a daemon or pulling an image. The file uses
JSON syntax within YAML. Its active services map is empty. Compose ignores
the extension containing the proposed topology, so the Python validator
checks that extension separately. Neither check proves the services work.

A valid static plan returns 0. Invalid input returns 1. The last command
deliberately returns 2 for a valid but blocked plan. Optional engine and
timezone-aware expiry inputs describe intent only. They cannot authorize
execution or verify a running engine. CI runs only the offline Python checks.

## Admission still required

The lock selects no images. The private network, limits, database volume
and dependency order are design inputs. Initialization, health checks,
secret references and application wiring still need separate review.

| Component | Required evidence before use |
| --- | --- |
| PostgreSQL | Qualify a standalone image. The [CNPG assessment](https://github.com/amazen33/EdgePulse/pull/77) does not transfer. |
| ThingsBoard | The [candidate](https://github.com/amazen33/EdgePulse/pull/75) digest pair is for comparison only. Preserve the no-start hold, including database initialization. Obtain a disposition valid during execution and explicit first-start authority. |
| Keycloak | Review an exact image, synthetic realm and claim mapping. |
| Identity | Qualify a connected application image separately. Keep the [isolated test tool](https://github.com/amazen33/EdgePulse/pull/78) offline. |

For every consuming path verify provenance, platform manifest, publication
and full cooling-off, licences, SBOM, fresh scans and exception validity.
Image assessment, promotion and runtime approval require separate evidence.
Before execution verify the actual local Linux endpoint, context overrides,
resources and secret provider. Use one approved engine. For Rancher Desktop
use Moby with Kubernetes disabled. Require an owner receipt specifying the
operator, inputs, actions, window and stop authority. No hosted acceptance
or release readiness follows from this check.

## Local Docker execution path

Run EdgePulse development from this checkout using one Docker Compose
project. Rancher Desktop Moby, Docker Engine and approved Docker Desktop
are the engine options in ADR 0029. This work does not require Twinfra
credentials, a Kubernetes cluster or Argo CD. Keep one Compose definition
and record the actual engine and endpoint selected for the run.

On 2026-12-12 the Windows Docker CLI reported no `compose` subcommand.
Rancher Desktop's installed `docker-compose.exe` was blocked by Windows
Application Control when invoked directly. An approved Compose client and
verified local Linux engine endpoint are needed before runtime testing.
All 11 Python preflight tests passed. The readiness check correctly returned
2. No engine was contacted by the preflight.

### Standalone image prechecks, 2026-12-12

| Image | Verified linux/amd64 evidence | Decision |
| --- | --- | --- |
| [PostgreSQL 18.7 trixie](https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-trixie) | Index `sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328`, manifest `sha256:32f5fdbf4d27ebe0d4552313126a593400f40b21bff207e43617b2305838bce3`. Docker Hub reports a November 26 tag push. | The digest-bound SBOM shows glibc `2.41-12+deb13u5` and OpenSSL `3.5.9-1~deb13u1`. The fixed security packages are `deb13u6` and `3.5.10-1~deb13u1`. [glibc advisory](https://security-tracker.debian.org/tracker/DSA-6693-1) [OpenSSL advisory](https://security-tracker.debian.org/tracker/DSA-6682-1) |
| [PostgreSQL 18.7 bookworm](https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-bookworm) | Index `sha256:e742a2668255221388004f3a42b6150a2103f5054ab3a4a93ae9e4f01e551c35`, manifest `sha256:e7213419f07ddec4185ba84d357ab644cf19c52e7ef95ac59ff37cb6c8e1c763`. Docker Hub reports a November 24 tag push. | The SBOM shows updated OpenSSL and glibc `2.36-9+deb12u14`. Debian lists `2.36-9+deb12u15` as the glibc fix. [Debian advisory](https://security-tracker.debian.org/tracker/DLA-4975-1) |
| [PostgreSQL 18.7 Alpine 3.25](https://hub.docker.com/v2/repositories/library/postgres/tags/18.7-alpine3.25) | Docker Hub reports the current index was pushed December 10. | Digest age completes December 24 at the earliest. Verify its current packages, supply-chain and licence results, and the storage and recovery behavior before selection. |
| [Keycloak 26.8.2](https://quay.io/repository/keycloak/keycloak?tab=tags) | Index `sha256:b12c63c23040beff917078db3d32acfefae21383dc96362cd4b47dd7a9e3ec43`, manifest `sha256:410dba713cf9941eb26caf66ab3e382d7a5600b478906f476345503432cfaa51`. This index replaced an earlier digest under the same tag on December 7 at 09:14:27 UTC. | The current index reaches 14 days on December 21 at 11:14:27 Cairo. Record its independent scan, licence qualification and synthetic realm review before selection. [Upstream database support](https://www.keycloak.org/server/db) |

The Debian-based PostgreSQL image configs both declare `/var/lib/postgresql` and the
official image entrypoint. Verify the non-root initialization method and
the dedicated-volume restore before running a connected fixture. These
are local candidate checks. The admission lock still has an empty
selection.

### Local acceptance order

1. Verify the approved Compose client, Docker endpoint and the reviewed
   image lock. The first run record needs the operator, exact permitted
   inputs, UTC window and stop authority.
2. After explicit local approval, test admitted standalone PostgreSQL
   with synthetic records on the project's private volume. Record
   persistence and restore into a separate empty database.
3. After ThingsBoard clears its own hold, run TB with one synthetic device,
   one reading, one rule outcome and one dashboard value.
4. Add admitted Keycloak and a separately admitted connected identity
   image. Prove one implemented tenant-scoped operation and document the
   actual adapter and evidence. Preserve the Twinfra-independent checkout.

## Ownership preview

Optional `--cleanup-plan FILE` reads a redacted JSON inventory. Supply
`project` (edgepulse- followed by 32 lowercase hex digits), `recorded`
(unique full container IDs), and `observed` (objects with id, kind and
labels). Include only the Compose project and service labels. The preview
requires a one-to-one match of the recorded IDs to containers labelled
for this project and known services. It ignores unrelated projects.
Missing, duplicate or conflicting ownership blocks the preview.

The output depends on the supplied inventory. It cannot authenticate
ownership or authorize deletion. Nothing is removed. Independently verify
live ownership before any future cleanup and obtain explicit permission
before deleting persistent data.
