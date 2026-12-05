# Develop EdgePulse locally

Start with the identity permission query. These tests run without a
container engine, cluster, external identity provider or Twinfra checkout.
Use synthetic inputs. Maven needs access to approved build inputs or a
populated local cache.

## Run the existing Java checks

From the repository root, verify the selected toolchain against the
[Java baseline](../../docs/runtime/java21-baseline.md) and
[CI workflow](../../.github/workflows/ci.yml). Record differences. Do not
change machine-wide settings to match CI.

```powershell
mvn -version
mvn -B -f pom.xml verify
```

On Windows, use `pwsh -NoProfile -File dev/local/verify-java.ps1` for
the full reactor with the EdgePulse-specific JDK. For first-time setup,
use the Windows x64 ZIP in the [reviewed tool record](../../security/evidence/iot-wo-02-c/temurin-21-2026-10-22.json).
Compare its SHA-256 with the recorded digest before extracting to
`%LOCALAPPDATA%\EdgePulse\toolchains\temurin-21.0.12.1+1\selected\`.
Keep the archive's `jdk-21.0.12.1+1` directory there. The script checks
the installed vendor and runtime version, uses that directory for Maven
and restores the caller's environment. It does not download tools or
verify archive provenance for you.

Require a successful reactor and inspect the module test summaries.
If a local application-control rule blocks a generated tool, retain the
failure and report hosted CI separately. Leave the rule in place.

| Evidence | What to expect |
| --- | --- |
| [TransportQueryEquivalenceTest](../../services/identity/src/test/java/com/edgepulse/platform/identity/adapter/in/TransportQueryEquivalenceTest.java) | MockMvc and in-process gRPC map the same query and result through a recording use case. No deployed endpoint is exercised. |
| [GetTenantPermissionsServiceTest](../../services/identity/src/test/java/com/edgepulse/platform/identity/application/GetTenantPermissionsServiceTest.java) | Synthetic cases cover same-tenant permissions, an unassigned subject, cross-tenant denial and revocation on the next request. |
| [CorrelationIdContextTest](../../services/identity/src/test/java/com/edgepulse/platform/identity/correlation/CorrelationIdContextTest.java) | Check correlation context behavior within its tested scope. |

The operation is `GetTenantPermissionsUseCase`. The available
`InMemoryRoleAssignmentRepository` supplies no durable storage.
The original mapping cases use a test double. A pass establishes neither
ThingsBoard integration nor live federation or end-to-end correlation.

Keep a redacted record of commit, OS, Java and Maven versions, command,
counts, failures, skips and evidence source. Separate local and hosted
results. Never retain raw credentials, tokens or personal data.

## Replay the synthetic permission cases

[Shared cases](../../services/identity/src/test/resources/local/tenant-permissions.csv)
supply the tenant, target subject and expected ordered permission list.
Both adapters call the same application service under a fixed clock. The
test substitutes signature verification with synthetic claims and uses
in-memory assignments. It checks each response independently against the
fixture, including the echoed tenant and subject.

| Case | Expected result |
| --- | --- |
| Assigned administrator | Manage and read, in order |
| Assigned viewer | Read only |
| Same viewer in the other tenant | Empty list |
| Unassigned subject | Empty list |

For a focused rerun after the reactor prerequisites are available, use

```powershell
mvn -B -f pom.xml -pl services/identity -am test "-Dtest=TransportQueryEquivalenceTest,GetTenantPermissionsServiceTest,CorrelationIdContextTest" "-Dsurefire.failIfNoSpecifiedTests=false"
```

Confirm all three suites ran in the identity module. The reactor flag lets
upstream modules lack these named suites. Always run the full verify command
for acceptance. The original transport mapping cases retain their recording
double. The application suite separately checks tenant denial. Correlation
coverage remains at context level. Live identity, storage and TB are pending.

## Next integration step

The [work package](../../docs/work-orders/IOT-WO-04-local-development.md)
plans a validation-first Compose harness and
then separate TB, persistence and identity cases. There is no runnable
Compose stack in this change. Do not start TB, initialize its database,
or reuse the isolated identity test image for connected workloads.
Local runtime approval and image admission remain outstanding.
