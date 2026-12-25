# Proposed ADR — Docker single-node EdgePulse evaluator

**Status:** PROPOSED. Owner decision required. This ADR is not accepted and authorizes no runtime action.

## Context

[ADR 0029](0029-local-edgepulse-development.md) permits scoped local development while
[ADR 0021](0021-twinfra-platform-and-licence-gate.md) retains Twinfra as the hosted
target. The owner is considering a separate local-EC2 single-node evaluator for
EdgePulse. The evaluator would give application teams a repeatable path to
exercise ThingsBoard CE and EdgePulse together without waiting for Twinfra.
It would share application contracts and behavior with the hosted target.

The reported local development environment is Ubuntu 26.04.1 LTS on WSL2,
systemd, native Docker Engine 29.1.3 (docker.io), Compose plugin 5.8.0 and
Linux bridge networking. Docker Desktop and Rancher Desktop integrations are
disabled. CI uses Ubuntu 24.04. These are reported inputs, not live verification.
The containers isolate application userspace; the host kernel and networking
still differ. Record both environments when collecting evidence.

## Decision requested

Adopt a Docker Engine and Compose single-node evaluator on one Linux
local-EC2 VM. Use the native WSL2 engine for development only, with no second
engine, Kubernetes or CNI in Phases 0–3. Rancher Desktop with Moby remains
an alternative development path under ADR 0029; do not switch engines
implicitly or install Rancher Desktop inside the VM.

The evaluator would have separate data, core, identity and observability
Compose projects. ThingsBoard CE stays unforked and owns device transport,
telemetry, rules and dashboards. EdgePulse uses the documented ThingsBoard
REST port for inbound operations and the stock outbound Kafka node to a raw
topic for ingestion. It does not read or write ThingsBoard internal topics
or tables. A separate MQTT broker is unnecessary for the first slice.

## Required owner action

1. Decide whether to adopt the evaluator and its bounded scope.
2. Amend ADR 0021 and the milestone level-R rules explicitly if the evaluator
   is to count toward acceptance. Preserve existing hosted receipts and
   Twinfra ownership until that decision is accepted.
3. Separately qualify exact runtime artifacts and authorize a specific run
   with an operator, window and stop authority. Architecture approval alone
   grants no permission to start workloads.

## Consequences

The evaluator can provide local functional evidence after authorization.
Single-node operation cannot establish high availability, multi-node recovery,
OpenShift compatibility or production acceptance. Twinfra remains the hosted
target unless the owner decides otherwise. The proposed profile and work order
do not change accepted ADRs, milestone rules or runtime artifacts.

See the [Phase 0 work order](../work-orders/IOT-WO-04-docker-single-node-release.md).
