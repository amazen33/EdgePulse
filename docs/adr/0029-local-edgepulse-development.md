# ADR 0029 — Local EdgePulse development independent of Twinfra

**Accepted for architecture.** The owner confirmed approval after merging
[PR #80](https://github.com/amazen33/EdgePulse/pull/80) on 4 December 2026.
The [original proposal](https://github.com/amazen33/EdgePulse/blob/e5fb66bea0da6aac2a1ab31316907af95ba99e2c/docs/adr/XXXX-proposed-local-edgepulse-development.md)
records the scope. This amends ADR 0021 only for development location.
Image admission, live action authority and milestone receipts remain separate.

## Context

[ADR 0020](0020-tb-ce-operational-core.md) makes upstream ThingsBoard CE
the operational core. [ADR 0021](0021-twinfra-platform-and-licence-gate.md)
places development on Twinfra. Waiting for a shared cluster delays feedback
on application contracts, persistence and device behavior. Developers
should be able to reproduce those results from one EdgePulse checkout.

## Decision

Amend the development location in ADR 0021 and add the
[local work package](../work-orders/IOT-WO-04-local-development.md)
to IOT-WO-04. Allow scoped implementation, review and local
integration without scheduling Twinfra work, acquiring its credentials,
checking out its repository or waiting for WO-39. Carry unresolved hosting
checks forward explicitly. Later application work still needs its own
authorized scope.

Use one [Compose](https://docs.docker.com/compose/) definition against a
local Linux container engine. Prefer [Rancher Desktop with Moby](https://docs.rancherdesktop.io/ui/preferences/container-engine/general/)
on Windows, with built-in Kubernetes disabled. Allow Docker Engine or an
owner-selected, licence-compatible Docker Desktop installation as an
alternative. Use one engine at a time. Record the engine actually tested.
No second stack or automatic context switching.

| EdgePulse development owns | Twinfra integration owns later |
| --- | --- |
| Application code, versioned contracts, synthetic fixtures and repeatable functional tests | Hosting, infrastructure provisioning, platform policies and operational services |
| Local TB, standalone PostgreSQL and Keycloak configurations with admitted images | CNPG, cluster identity wiring, networking, secrets integration and observability |
| Application image contracts, Helm chart, configuration schema and expected behavior | Environment locks, generated Argo CD Application and live deployment verification |

Keep domain logic, external protocol contracts, database migrations and
test expectations common. Put endpoint names, secret references, storage
and service discovery in environment configuration. No production code
may depend on a local hostname, Compose API or Twinfra repository layout.
Keep existing tenant, correlation, evidence and licence rules. Preserve
the TB API boundary and the approved Kafka integration direction.

## Alternatives and consequences

Waiting for Twinfra offers earlier hosting fidelity but ties daily progress
to another project. A local Kubernetes cluster exercises charts but adds
operator and network dependencies and the existing kind pause. Compose
offers a smaller first integration environment. It cannot establish CNPG
behavior, cluster isolation, failover or OpenShift compatibility.

Local results are level T. Record the differences and replay the same
application cases when a hosting environment is available. Twinfra remains
a later delivery target. Its schedule does not determine local iteration.
[MS3](../../MILESTONES.md) level R, later hosted receipts and stable release
criteria retain their existing meaning. Replacing the formal MS3 hosting
requirement or removing Twinfra as a delivery target would require a
separate explicit roadmap decision.

Keep [ADR 0014](0014-supply-chain-scanning.md), all admission checks and the
[current startup hold](../work-orders/IOT-WO-04-ms3-first-start-review-2026-12-03.md).
Architecture acceptance alone cannot authorize a container start.
