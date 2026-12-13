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
Current Rancher engine is containerd. Kubernetes and the proxy are disabled.
The December 13 offline Compose parse remains recorded.
```

## Rancher Desktop environment

### Latest read-only host check, 13 December 2026

| Item | Verified state |
| --- | --- |
| Rancher engine | `containerd` |
| Built-in Kubernetes | Disabled |
| Rancher WSL proxy | Disabled. No proxy address configured. |
| WSL | Ubuntu integration enabled. Ubuntu stopped. `rancher-desktop` running. |
| Windows Docker API | The `default` context points at `npipe:////./pipe/docker_engine`. The pipe is unavailable. |
| Smart App Control | Enabled |

`rdctl list-settings`, `wsl --list --verbose` and the Docker version query
were read-only. This check left the engine and Ubuntu state as found. The
container counts below describe the earlier Moby snapshot. A future Moby
session needs a fresh endpoint and container check under the existing
approval process.

### Earlier Moby preflight snapshot, 13 December 2026

| Item | Verified value at that check |
| --- | --- |
| Rancher Desktop client | `v1.25.0` |
| Container engine | `moby` |
| Built-in Kubernetes | `kubernetes.enabled = false` |
| WSL integration | `Ubuntu` enabled, `Running` |
| WSL distributions | `Ubuntu` Running, `rancher-desktop` Running, `rancher-desktop-data` Stopped |
| Docker server | `29.9.2`, `linux/amd64` |
| Docker CLI | `C:\Program Files\Rancher Desktop\resources\resources\win32\bin\docker.exe` |
| Docker context | `default`, `npipe:////./pipe/docker_engine` |
| Configured resources | 2 GB memory, 2 CPUs |
| Smart App Control | Enabled, `VerifiedAndReputablePolicyState = 1` |

The closeout recheck used `rdctl list-settings`, `wsl --list --verbose`,
`docker context inspect`, `docker version`, and `docker ps -a`. It
confirmed API reachability without invoking Compose. Authenticode reported
`Valid` for `Rancher Desktop.exe`, `rdctl.exe`, and `docker.exe`, and
`NotSigned` for `docker-compose.exe`.

### Containers

| Item | Value |
| --- | --- |
| Running containers matching EdgePulse, ThingsBoard or PostgreSQL | 0 |
| Containers with Kubernetes names or labels | 28, all exited |

The 28 exited containers are retained as evidence. They are not part of the
approved profile and must not be removed without owner authorization.

### Compose

```text
Reported version: Docker Compose v5.7.0
Plugin:   C:\Program Files\Rancher Desktop\resources\resources\win32\docker-cli-plugins\docker-compose.exe
SHA-256:  f5dc759702aec5c0602e247aa861d14853216e3f481c4eaaf83621a035ecf92f
Signature: NotSigned
```

The earlier environment report recorded `docker compose version` as
`v5.7.0`. The closeout recheck verified the Windows file path, SHA-256, and
signature without executing it. This is the same unsigned binary recorded
in the [App Control diagnosis](../../dev/local/COMPOSE.md). On 13 December
the owner approved installing the signed Linux build recorded below, so an
approved offline tool path now exists. Approval for anything that executes a
project is still pending, and no Compose project has been run.

### Signed Compose client, 13 December 2026

Owner-approved scope: offline validation only. Installation changed no
workload, image, pin or engine state.

| Item | Value |
| --- | --- |
| Package | `docker-compose-plugin` `5.8.0-1~ubuntu.26.04~resolute` |
| Source | Docker APT repository, suite `resolute`, key `9DC8 5822 9FC7 DD38 854A E2D8 8D81 803C 0EBF CD88` |
| Package SHA-256 | `0c4d949aa8508ddcebcbe62614c4879887d472c7031c8eb254b7439a6ec6c16f` |
| Binary SHA-256 | `b8840f5008c447f41fce0a57ae3adeab42c89b1eb6e6012524bcabbfb4ffbaf6` |
| Installed path | `/usr/libexec/docker/cli-plugins/docker-compose` |
| Version | `v5.8.0`, confirmed by direct execution |
| Embedded Go | `go1.27.4` |
| Engine | none added; the package `Enhances: docker-ce-cli` only |

The package `.deb` hash matched the signed `Packages` index before
installation, and the installed binary hash matches the extracted artifact.

Recorded offline parse on 13 December 2026, before the later engine check.
The exact Compose file parsed with exit code 0. The latest host check did
not repeat the parse.


```sh
/usr/libexec/docker/cli-plugins/docker-compose \
  -p edgepulse-review -f dev/local/compose.yaml config --quiet
# exit 0
```

Dispatch note: `docker compose` still resolves to the Rancher bundled
`v5.7.0` binary. The Ubuntu integration writes `cliPluginsExtraDirs` into
`~/.docker/config.json`, pointing at the Rancher
`resources\linux\docker-cli-plugins` directory, and that list outranks both
`~/.docker/cli-plugins` and `DOCKER_CLI_PLUGIN_EXTRA_DIRS`; `docker info`
reports the signed package under `ShadowedPaths`. An isolated `HOME` without
that config resolved `docker compose` to the signed `v5.8.0` build, which
confirms the precedence. Rancher rewrites the file on integration restart,
so it was left untouched and the signed client is invoked by absolute path.
The package also installs no `/usr/bin/docker-compose` symlink.

The eligible build embeds `go1.27.4`, which carries six Go standard library
advisories fixed only in `go1.27.5`. Installation therefore authorizes
offline `config` parsing only. `up`, `run`, `build` and `pull` remain
withheld, and runtime admission still needs a `go1.27.5` rebuild, a fresh
scan and owner approval.

## Gate results

Hosted results were verified for PR [#83](https://github.com/amazen33/EdgePulse/pull/83)
head `4a144028f5d7273019935e6ea92d7356cb9461d5`.

| Gate | Result |
| --- | --- |
| Hosted Java and naming | [Pass](https://github.com/amazen33/EdgePulse/actions/runs/49043348173); 214 identity and 61 contract tests, zero failures, errors or skips |
| Offline Compose preflight | 11 tests passed both locally and in hosted Java; the local readiness check returned the expected blocked exit code 2 |
| Release checks | [Pass](https://github.com/amazen33/EdgePulse/actions/runs/49043348161) |
| Licence | [Pass](https://github.com/amazen33/EdgePulse/actions/runs/49043348168) |
| OpenShift static render and changed paths | [Pass](https://github.com/amazen33/EdgePulse/actions/runs/49043348210) |
| Candidate assessment | [Completed successfully](https://github.com/amazen33/EdgePulse/actions/runs/49043348175); report identifies the image blockers |
| Supply chain | [**Fail**](https://github.com/amazen33/EdgePulse/actions/runs/49043348166); scan completed with 1,621 findings across six images |
| Kind smoke | [**Skipped**](https://github.com/amazen33/EdgePulse/actions/runs/49043348210/job/150854854029) under the existing pause |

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
  policy, with no per-app override; the signed Ubuntu package above
  substitutes for it in offline validation only.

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

1. Approve any Compose session that executes a project. The client is
   selected and installed; only offline `config` parsing is authorized.
2. Set the disposition for the
   ThingsBoard coverage gap after the exception expiry.
3. Authorize any future local runtime run separately, with an operator,
   inputs, actions, window and stop authority.

## Not authorized

No container, image, chart, Twinfra workload, kind harness or Compose
project was started, built, published, promoted or deleted for this
record. No exception, pin, licence record or milestone receipt changed.
Smart App Control stays enabled. No stable `v2.0.0` tag follows from this
note.
