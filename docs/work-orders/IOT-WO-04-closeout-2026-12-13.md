# Local development week closeout, 13 December 2026

**Evidence record only. Deployment stays blocked.** This note records the
local environment state, the gate results and the open decisions for the
week ending 13 December 2026. It grants no runtime authority, enables no
service, changes no pin, exception or milestone state, and accepts no
milestone. [ADR 0029](../adr/0029-local-edgepulse-development.md) and the
[local work package](IOT-WO-04-local-development.md) remain the authority.

## Headline

```text
Static gate results recorded.
Rancher engine verified, Compose approval pending.
```

## Rancher Desktop environment

Read-only inspection from PowerShell. No workload was started, stopped,
installed or reconfigured to produce this record.

| Item | Verified value |
| --- | --- |
| Rancher Desktop client | `v1.25.0` (`rdctl version`) |
| Container engine | `moby` |
| Built-in Kubernetes | `kubernetes.enabled = false`; configured version `1.37.3`, not started |
| Kubernetes ingress | `localhostOnly = false` (unchanged; no k3s process) |
| Allowed images | Disabled |
| WSL integration | `Ubuntu` enabled, `Running` |
| WSL distributions | `Ubuntu` Running, `rancher-desktop` Running, `rancher-desktop-data` Stopped |
| Docker server | `29.9.2`, OS `Rancher Desktop WSL Distribution`, driver `overlayfs` |
| Docker CLI | `C:\Program Files\Rancher Desktop\resources\resources\win32\bin\docker.exe` |
| Docker context | `default`, `npipe:////./pipe/docker_engine` |
| VM resources | 2 GB memory, 2 CPUs, `qemu` |
| Smart App Control | Enabled, `VerifiedAndReputablePolicyState = 1` |

The Docker API was reachable from the Windows CLI for this check
(`docker info` returned server `29.9.2`).

### Containers

| Item | Value |
| --- | --- |
| Running containers | 0 |
| Running EdgePulse containers | 0 |
| Exited containers | 28, all `k8s_*` residue from the earlier enabled Kubernetes state |

The 28 exited containers are retained as evidence. They are not part of the
approved profile and must not be removed without owner authorization.

### Compose

```text
Command:  docker compose version
Shell:    PowerShell, Windows
Result:   Docker Compose version v5.7.0
Plugin:   C:\Program Files\Rancher Desktop\resources\resources\win32\docker-cli-plugins\docker-compose.exe
Vendor:   Docker Inc. v5.7.0 (reported by docker info ClientInfo.Plugins)
SHA-256:  f5dc759702aec5c0602e247aa861d14853216e3f481c4eaaf83621a035ecf92f
Signature: NotSigned
```

Compose executes on this host, but the executed binary is the unsigned
Rancher Desktop plugin already recorded in [COMPOSE.md](../../dev/local/COMPOSE.md).
The trusted-tool requirement is therefore **not** satisfied by a signed
artifact. This is an open item, not a clearance: Compose v5.7.0 is recorded
as reported by that executable in that shell, and no Compose project was
run.

## Gate results

Recorded for PR [#83](https://github.com/amazen33/EdgePulse/pull/83) head
`a35ccb7`, the last head before this documents-only commit. Each result is
kept separate; the set is not green.

| Gate | Result |
| --- | --- |
| Hosted Java (`java-platform-bootstrap`) | Pass |
| Naming (`naming-gate`) | Pass |
| Release checks (`release-checks`) | Pass |
| Licence (`licence-gate`) | Pass |
| OpenShift render (`openshift-render`) | Pass |
| Candidate assessment (`assess`) | Pass; report identifies the image blockers |
| Changed paths (`changed-paths`) | Pass |
| Supply chain (`supply-chain-gate`) | **Fail** |
| Kind smoke (`kind-smoke`) | **Skipped** |

The failing supply-chain gate and the skipped kind smoke block any claim of
a green pipeline, promotion readiness or runtime readiness.

## Remaining blockers

- ThingsBoard publication clock and the exception coverage gap recorded in
  the [promotion review](IOT-WO-08-promotion-review-2026-12-03.md).
- `gosu` 1.20.0 built with Go 1.24.6 in the standalone PostgreSQL
  candidates: three fixable Critical and 32 fixable High findings per
  digest, plus three patchable High BusyBox findings on Alpine 3.24.
- glibc below the Debian fixed version in the report-only PGDG probe; that
  probe is evidence, not gate clearance.
- Unsigned Windows Compose plugin under an enforced Smart App Control
  policy, with no per-app override.

## Pull request state

| PR | State this week | Authority |
| --- | --- | --- |
| [#83](https://github.com/amazen33/EdgePulse/pull/83) | Stays open as evidence; this closeout is attached to it | Human review and merge |
| [#71](https://github.com/amazen33/EdgePulse/pull/71) | Report-only, with the raw `CVE-2017-8806` match retained | None; not a gate |
| [#85](https://github.com/amazen33/EdgePulse/pull/85) | Prepared removal-only change for exactly 32 `A-7` rows; earliest run **15 December 2026, 02:00 Cairo** | Owner timing |
| [#73](https://github.com/amazen33/EdgePulse/pull/73) | Documents-only, awaiting human merge to issue IOT-WO-09 | Existing checks plus human merge |

`5 January 2027` is a **conditional earliest eligibility date** for the
rebuilt ThingsBoard digest. It is not a commitment. The hold extends if
publication, cooling-off, scanning or qualification slips.

## Watch list

- Standalone Docker PostgreSQL for a patched `gosu`.
- CNPG for the Debian package fixes.
- ThingsBoard for a fixed compatible digest.

## Owner decisions still open

1. Accept the unsigned Compose plugin as a local-only caveat, or require a
   signed Compose path before any local run.
2. Accept an evidence or candidate release only, with no stable tag.
3. Continue the upstream watch above, and set the disposition for the
   ThingsBoard coverage gap after the exception expiry.
4. Authorize any future local runtime run separately, with an operator,
   inputs, actions, window and stop authority.

## Not authorized

No container, image, chart, Twinfra workload, kind harness or Compose
project was started, built, published, promoted or deleted for this
record. No exception, pin, licence record or milestone receipt changed.
Smart App Control stays enabled. No stable `v2.0.0` tag follows from this
note.
