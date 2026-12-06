# 0006 Ratchet comments with a baseline allowlist

Date: 2026-12-05

## Status

Proposed

## Context

This repo is manifest-only, so YAML comments are the only prose that ships with
the config. The `delete-comment` audit found that almost every comment here is
load-bearing — it records a non-obvious constraint (CouchDB needs a writable
root fs and `;` ini syntax; unbound's `do-ip6: no`; the RWO single-replica
`Recreate`; the hermes chown/QoS rationale; the CRD-extraction helmfile's
purpose). Those are the product, not waste.

The failure mode is therefore not the comments we have, but the ones that
accrete: a label that restates the adjacent block, a stale note left behind by a
refactor, an "it's fine for now" that lets a hack stand. Nothing currently stops
a comment from being added, and `yamllint` has no "ban comments" rule.

## Decision

Ratchet comments instead of banning them outright:

1. `.github/scripts/check-comments.py` treats every YAML comment as a violation
   unless it is recorded in `.github/comment-baseline.txt`. It runs in CI on
   every PR to `main` (the `Comments` job).
2. The baseline is seeded from the current comment set. **It only ever shrinks.**
   The check fails both on a comment that is not in the baseline (new comment)
   and on a baseline entry that no longer exists (so removals must be committed).
3. The check ignores `# yaml-language-server:` editor directives and text inside
   block scalars (`key: |` / `key: >` bodies), which are embedded config-file
   content, not YAML comments.
4. Adding a comment means deleting it, or justifying it and adding it to the
   baseline in the same PR — i.e. going through
   [`docs/playbooks/delete-comment.md`](../playbooks/delete-comment.md) first.

## Alternatives Considered

1. **Ban all comments.** Rejected: it would delete the decision records that are
   the point of this repo's comment style.
2. **Ban only new comments, without the baseline.** Rejected: without a baseline
   the rule cannot ship without a big-bang deletion PR, and there is no record of
   what is grandfathered.
3. **A plain line-count budget.** Rejected: a count lets a load-bearing comment
   be traded for a tautology; the allowlist is location-specific.

## Consequences

Positive:

- New comments are deliberate; the baseline shrinks toward only load-bearing ones.
- The audit process is repeatable and enforced, not advisory.

Tradeoffs:

- Any legitimate comment addition is now a two-step change (edit + baseline).
- The baseline is line-oriented, so reflowing an existing multi-line comment
  updates its entries — expected, since it should be re-reviewed anyway.

## Follow-Up

- Shrink the baseline as comments are audited, scope by scope.
- If the baseline stops shrinking, reconsider whether it is still worth the
  friction.
