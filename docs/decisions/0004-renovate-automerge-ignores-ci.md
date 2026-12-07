# 0004 Renovate branch automerge ignores CI

Date: 2026-12-02

## Status

Accepted. Supersedes [0002](0002-accept-renovate-automerge-without-ci-gate.md).

## Context

[0002](0002-accept-renovate-automerge-without-ci-gate.md) restored a `push`
trigger on `renovate/**` so `Lint`/`Validate` ran before Renovate merged
minor/patch/digest/pin branches. In practice the queue still stalled: Renovate
only merges on a later run, the hourly cron is throttled by GitHub (gaps of
9-20h), and the `main` ruleset requires branches to be up to date
(`strict_required_status_checks_policy`). Frequent pushes to `main` left every
`renovate/*` branch behind, forcing rebase, CI, and another Renovate run.

These updates only change a tag/digest, so the CI gate adds little. The Renovate
app is an always-on bypass actor on the `main` ruleset.

## Decision

- `renovate-config/default.json5` sets `ignoreTests: true` on the
  minor/patch/pin/digest/pinDigest automerge rule, so Renovate merges without
  waiting for status checks and relies on its ruleset bypass.
- `ci-pr.yml` no longer triggers on `push` to `renovate/**`.
- Major updates still open a PR and run CI.

## Alternatives Considered

1. Keep the CI gate and add a `workflow_run` trigger for Renovate (PR #121,
   closed). Roughly doubles Renovate runs and still needs a rebase cycle per
   merge.
2. Disable `strict_required_status_checks_policy`. Weakens the gate for every
   PR.
3. `rebaseWhen: conflicted`. Fails under the strict ruleset policy.

## Consequences

Positive:

- No CI minutes spent on Renovate branches; branches merge in the same run.

Tradeoffs:

- Tag/digest updates reach `main` without `Lint`/`Validate`. A bad update is
  handled by per-package constraints and
  the rollback runbook (vault: `projects/homelab/runbook-rollback`).
- The shared config applies to every repo Renovate autodiscovers under this
  owner.

## Follow-Up

- Confirm the bypass lets a stale branch merge after the first run.
