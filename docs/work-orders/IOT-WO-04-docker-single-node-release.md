# IOT-WO-04 — Docker single-node evaluator

**Status:** Proposed Phase 0 planning only. Owner decision and separate runtime
authorization required. No workloads, images or deployment artifacts are changed
by this package.

## Objective and boundaries

Prepare a repeatable single-node Linux evaluator of EdgePulse around ThingsBoard
CE. This is independent of Twinfra development. It does not replace Twinfra,
accept a milestone, qualify an image or authorize a deployment. The proposal
requires [ADR approval](../adr/XXXX-proposed-docker-single-node-deployment.md)
and an explicit decision on ADR 0021 and [MILESTONES](../../MILESTONES.md)
before any change to hosted acceptance rules.

## Target topology

- One Linux local-EC2 VM running Docker Engine and Compose. Use separate
  Compose projects and private networks for data (standalone PostgreSQL and
  Kafka KRaft), core (ThingsBoard CE, EdgePulse ingestion and ThingsBoardPort
  adapters, TLS reverse proxy), identity (Keycloak), and observability.
  Define explicit shared networks only where services must communicate.
- Expose only HTTPS 443 and MQTT/TLS 8883 externally. Database, Kafka and
  internal APIs remain private. Keep ThingsBoard unforked. Use its documented
  REST API for commands and the stock outbound Kafka node for the raw topic.
  EdgePulse validates and deduplicates events before canonical publication;
  it never consumes internal ThingsBoard topics. No cross-system atomicity
  is assumed.
- Use Linux ext4 named volumes for PostgreSQL and Kafka, never /mnt/e or
  other Windows-mounted paths. Write backups outside WSL2; define a separate
  off-VM destination for the evaluator and verify restore before acceptance.
- Reported development host: Ubuntu 26.04.1 LTS on WSL2 with systemd,
  Docker Engine 29.1.3 (docker.io), Compose plugin 5.8.0 and Linux bridge
  networking. Desktop integrations are disabled. Kubernetes and CNI are
  excluded from Phases 0–3. Record actual versions when testing. CI uses
  Ubuntu 24.04; containers isolate userspace while kernel and host networking
  differ. Rancher Desktop/Moby with Kubernetes disabled is an alternative
  development path, not the VM runtime. Use one engine at a time.

## Resource and operating plan

Budget the VM only after measuring the selected image set. Record CPU,
memory, disk capacity, peak usage and free backup space for each phase.
Start planning with a single PostgreSQL instance and one Kafka broker;
size for the agreed synthetic load and stop if the budget is exceeded.
Define service readiness checks and startup dependencies. Keep secret values
out of repository files and evidence; use approved references. Record backup
retention, restoration time and upgrade/rollback procedures before a run.
Collect service health, logs and metrics with correlation IDs and redacted
evidence. The single-node design has a single failure domain.

## Delivery phases

| Phase | Scope | Acceptance evidence |
| --- | --- | --- |
| 0 | Owner decision, artifact qualification and run plan | Linked owner decisions, exact image identities and publication evidence, approved scope and explicit hold until prerequisites are met |
| 1 | Minimal ThingsBoard CE, PostgreSQL, TLS and synthetic MQTT plus REST adapter | One synthetic device reading, rule outcome and dashboard value agree; one implemented EdgePulse operation returns the expected result; persistence survives restart |
| 2 | Kafka KRaft and raw-to-canonical ingestion | One synthetic event reaches the canonical topic; replay causes no second effect; correlation is retained |
| 3 | Single-node evaluation hardening | Keycloak login and mapping demonstrated; backup restored to a separate instance with matching synthetic counts and digests; upgrade and rollback rehearsed; agreed load and recovery targets recorded and met |
| Later | HA and hosted acceptance | Separate design and authorization for three Kafka brokers, multiple ThingsBoard nodes, HA PostgreSQL and load balancing; hosted receipts and soak remain required |

The first demo is the Phase 1 proof with exact artifacts, expected and observed
results and exclusions recorded. A single-node stable evaluator would also
require Phase 2 and 3 evidence, repeatability, resource limits, reviewed runbooks
and owner acceptance. It is not HA or a stable EdgePulse product release.
Unsupported operations remain explicitly pending.

## Decision and blocker matrix

| Item | Current evidence and boundary | Owner decision / next step |
| --- | --- | --- |
| Hosting | [ADR 0021](../adr/0021-twinfra-platform-and-licence-gate.md) and [ADR 0029](../adr/0029-local-edgepulse-development.md) retain hosted acceptance | Adopt or reject this evaluator; explicitly amend hosted evidence rules if appropriate |
| ThingsBoard | [#75](https://github.com/amazen33/EdgePulse/pull/75) and the [promotion review](IOT-WO-08-promotion-review-2026-12-03.md) record the Tomcat blocker; existing exception conditions require ThingsBoard to remain stopped | Await a qualified upstream image or a separately authorized policy-valid disposition; obtain a fresh first-start decision |
| PostgreSQL | [#77](https://github.com/amazen33/EdgePulse/pull/77) records the CNPG candidate; [#71](https://github.com/amazen33/EdgePulse/pull/71) keeps PostgreSQL server and libpq coverage separate. A-7 expired | Qualify a standalone PostgreSQL image and resolve the coverage decision separately; no automatic CNPG admission |
| Execution | [First-start review](IOT-WO-04-ms3-first-start-review-2026-12-03.md) holds startup | Approve exact artifacts, operator, time window, stop authority and environment before any run |
| Integration | [Local work package](IOT-WO-04-local-development.md) describes container-free checks and planned integration | Continue synthetic fixtures, adapter design and static documentation in parallel |

## Owner checklist

- [ ] Decide the single-node profile and its relationship to Twinfra.
- [ ] Decide amendments to ADR 0021 and level-R milestone evidence rules.
- [ ] Review exact artifacts, provenance, admission and applicable waiting periods.
- [ ] Resolve the ThingsBoard and standalone PostgreSQL blockers separately.
- [ ] Authorize a bounded evaluation window, operator and stop authority.
- [ ] Review evidence and acceptance receipts after any authorized run.

No step in this proposal starts a service. Preserve the existing startup hold,
exception records and Twinfra responsibilities.
