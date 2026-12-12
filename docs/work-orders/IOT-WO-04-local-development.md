# IOT-WO-04 local development work package

[ADR 0029](../adr/0029-local-edgepulse-development.md) adopts the local
development direction from [PR #80](https://github.com/amazen33/EdgePulse/pull/80).
The steps below describe planned work. Start with the
[container-free identity checks](../../dev/local/README.md).
The Compose stack remains planned and runtime approval remains pending.

## First development target

From an EdgePulse checkout, demonstrate one synthetic device, one reading,
one rule outcome and one dashboard value in TB CE. Then demonstrate an
implemented EdgePulse operation against the same test tenant and record
exactly which adapter served it. A TB-only demo and an EdgePulse test
against a fixture must each be labelled separately.

No Twinfra checkout, cluster, DNS, vault, account or work-order completion
is required for the proposed local path. Normal access to admitted public
build inputs may still be needed. No real device credentials or tenant data.

## Deliver small independent PRs

| Order | Work and proposed files | Evidence required |
| --- | --- | --- |
| 1. Start without containers | Use the existing Java 21 Maven reactor. Map the identity operation and its current adapters. Add synthetic contract fixtures and expected results under test resources. Document the implemented subset in `dev/local/README.md`. | `mvn -B -f pom.xml verify`, REST/gRPC agreement, tenant separation, correlation and deterministic fixture results. Mark unavailable operations pending. |
| 2. Prepare the local harness | Propose `dev/local/compose.yaml`, non-secret settings, reviewed image lock, preflight and cleanup under `dev/local/`. Keep the default action validation only. | Offline configuration tests cover missing admission, unknown engine, wrong digest, expired approval, prohibited exposure, cleanup ownership and absence of Twinfra dependencies. No service starts in validation. |
| 3. Exercise TB and storage once cleared | Use the eligible unforked TB monolith, in-memory queue and a separately admitted standalone PostgreSQL image compatible with the chosen TB release. Use a dedicated local volume. | Verify the device reading, rule outcome and dashboard value against fixture IDs. Confirm persisted data after restart. Restore into a separate empty database and compare counts and canonical digests. Record in-flight queue loss limitations. |
| 4. Add identity and integration | Add separately qualified Keycloak with synthetic identities. Exercise login and record claim mapping. Connect an actual EdgePulse operation through the approved port once implemented under its work order. | Demonstrate tenant-scoped results and correlation. Record identity gaps and unsupported paths. Never infer a working adapter from a mock. |
| 5. Make the result reproducible | Repeat from clean owned state and publish a redacted local report under `docs/rehearsals/`. | Record commit, engine and Compose versions, platform, image digests, effective non-secret configuration hash, fixture version, expected and observed results, exclusions and cleanup. Another developer can repeat without Twinfra. |

Work on fixtures, adapters within authorized scope and static checks can
continue while runtime admission is pending. Run normal PR, licence,
supply-chain, Java, naming and release checks. Retain human review. No
automatic live CI job is proposed. Keep MS1 quality work independent.

## What can run

| Component | Decision before use |
| --- | --- |
| Existing Java tests | Use the approved baseline and synthetic test inputs. They need neither the local Compose stack nor an accepted Twinfra receipt. |
| TB CE | **Hold everywhere**, including initialization. The approved A-9 terms require TB to remain stopped. Prefer an eligible fixed upstream release. Otherwise resolve every blocker under existing policy and obtain a fresh owner decision explicitly covering local execution. A Twinfra-only decision cannot transfer. |
| PostgreSQL | The currently excepted image cannot be deployed. [#77](https://github.com/amazen33/EdgePulse/pull/77) assesses a CNPG image. Confirm standalone entrypoint, storage and licensing separately. Do not assume that admission covers a different image. Retain the PGDG coverage decision in [#71](https://github.com/amazen33/EdgePulse/pull/71). |
| Keycloak and helpers | Inventory and qualify each exact image, including any simulator or database utility. Prefer existing approved tooling. No implicit admission from a Twinfra pin. |
| EdgePulse identity | Keep [#78](https://github.com/amazen33/EdgePulse/pull/78) isolated. Its proposed offline test tool cannot be connected to this network or shipped. Review a separate application runtime for connected tests. |

Apply the [promotion evidence requirements](IOT-WO-08-promotion-review-2026-12-03.md)
to each applicable artifact, including verified publication, full cooling-off,
licences, SBOM, current checks and KEV blocking. Register every new consuming
path. If the existing inventory misses local inputs, extend coverage through
review before using them. Keep the local lock distinct from deployment pins.
Record every difference, its reason and the tests to repeat.

## Local operating boundary

- Validate the selected local engine, context, endpoint overrides, Linux
  platform, available resources and owner-approved scope. Stop on mismatch.
  Never change the engine, cluster, WSL configuration or global context.
  Leave the paused kind path untouched.
- Use a unique project name, private service network and loopback-only host
  access where required. No public ingress, host networking, privileged
  workloads, engine socket mounts or automatic restarts. Keep state isolated.
- Use fresh synthetic secrets via the approved local secret mechanism.
  Commit references only. If a suitable provider is missing, block dependent
  runs. Do not copy Twinfra secrets or retain raw logs, rendered secrets,
  tokens, database dumps or personal data in evidence.
- Before first use, obtain explicit local run authorization identifying the
  reviewed inputs, allowed actions, operator, time window and stop authority.
  Stop on expiry, invalid admission, unexpected exposure or lost controls.
  Record shutdown. Restrict cleanup to this run's verified resources.
  Preserve unrelated state and require explicit permission before deleting
  persistent data. Never use global pruning.

## Later hosting verification

Keep a portable case list and record environment differences at handoff.
Replay against the selected hosted profile when available. The existing
[hosted order](IOT-WO-04-tb-ce-core-on-twinfra.md) still governs Twinfra
WO-39, admission, chart and Argo CD integration, older-version upgrade
permissions, facts a through g and owner sign-off. CNPG recovery, cluster
controls, high availability and production performance need separate
evidence. Local development can continue while those results remain pending.
