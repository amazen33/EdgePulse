# Develop integration branch

**Owner decision:** approved 2026-12-25. This is a CI-routing and branch
policy decision only. It does not accept an architecture change, alter a
product gate, authorise a container start, or unblock deployment.

## Purpose

`develop` is a non-release integration branch for day-to-day EdgePulse work
while the shared container image baseline remains blocked by unresolved
Critical/High findings and expired exception rows. It lets application work
and tests integrate without weakening release or image-admission controls.

## Branch protection

- The branch is protected by the live GitHub ruleset `develop-integration`,
  recorded in `.github/rulesets/develop-integration.json`.
- The ruleset applies only to `refs/heads/develop` and has no bypass actors.
  It forbids deletion and non-fast-forward updates and requires pull requests.
- Required checks on `develop` are `java-platform-bootstrap`, `licence-gate`,
  `naming-gate` and `release-checks`.
- `supply-chain-gate` still runs on every push and pull request to `develop`.
  It remains visible in checks and artifacts, but is not a required check on
  `develop` while the shared image baseline is blocked. A failing
  `supply-chain-gate` on `develop` is never an admission decision.

## Boundaries that remain unchanged

- `main` and `release/**` remain protected by `main-and-release`, with all
  five required checks: `java-platform-bootstrap`, `licence-gate`,
  `naming-gate`, `release-checks` and `supply-chain-gate`. There is no bypass.
- `develop` is not a release stream. It produces no release tags, deployment
  authority, runtime start, promotion receipt or acceptance evidence.
- Promotion from `develop` to `main` or `release/**` is a separate PR and must
  pass the full strict ruleset, including a fresh `supply-chain-gate`.
  Merging into `develop` never authorises a merge or deployment elsewhere.
- Existing expired exception rows remain expired. This policy does not renew,
  extend, replace or remove them, and does not change the ThingsBoard
  stop/fork rules or PostgreSQL promotion requirements.
- Deployment, PostgreSQL and ThingsBoard promotion remain blocked. The
  reporting fix in PR #87 and the expired ThingsBoard row disposition remain
  separate owner decisions.

## Rollback

Remove or narrow the `develop-integration` ruleset only by an explicit owner
decision recorded in the repository. Revisit this policy when the shared
image baseline is restored and the strict promotion path can resume.
