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
