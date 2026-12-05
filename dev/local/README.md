# Develop EdgePulse locally

Start with the identity permission query. These tests run without a
container engine, cluster, external identity provider or Twinfra checkout.
Use synthetic inputs. Maven needs access to approved build inputs or a
populated local cache.

See the [offline Compose preflight](COMPOSE.md) for the proposed topology,
image holds and ownership checks. It cannot launch services.

## Run the existing Java checks

From the repository root, verify the selected toolchain against the
[Java baseline](../../docs/runtime/java21-baseline.md) and
[CI workflow](../../.github/workflows/ci.yml). Record differences. Do not
change machine-wide settings to match CI.

```powershell
mvn -version
mvn -B -f pom.xml verify
```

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
Transport equivalence uses a test double. A pass establishes neither
ThingsBoard integration nor live federation or end-to-end correlation.

Keep a redacted record of commit, OS, Java and Maven versions, command,
counts, failures, skips and evidence source. Separate local and hosted
results. Never retain raw credentials, tokens or personal data.

## Next integration step

The [work package](../../docs/work-orders/IOT-WO-04-local-development.md)
plans shared synthetic fixtures, a validation-first Compose harness and
then separate TB, persistence and identity cases. There is no runnable
Compose stack in this change. Do not start TB, initialize its database,
or reuse the isolated identity test image for connected workloads.
Local runtime approval and image admission remain outstanding.
