# Delete-comment audit

Audit the comments in a scope, sort each into one of four buckets, act on each,
and keep the result locked in by the comment ratchet. The point is fewer
comments, and the ones that survive are load-bearing.

Run it **one scope at a time** — a single directory or file set. State the scope
before touching anything.

## The four buckets

Read each comment in context and sort it into exactly one:

- **Tautology** — restates what the code already shows (`# increment i` above
  `i++`; a label that repeats the `resources` block beneath it). Delete it.
- **Stale** — references code, versions, or behaviour that no longer exists.
  Delete it.
- **Excuse** — lets a hacky implementation stand by explaining it away
  (`# fine for now`). Delete it **and open an issue** for the hack; a deleted
  excuse with no issue is a lost fix.
- **Decision Record** — records a non-obvious, deliberate choice or constraint
  that isn't visible from the manifests. The only kind worth keeping.

When a comment is both a decision record and partly stale, keep the decision and
cut the stale part.

## Acting on a Decision Record

Most comments in this repo are decision records — keep them. Move one into
[`../decisions/`](../decisions/README.md) only when it records a *cross-cutting*
choice others might re-litigate (e.g. the QoS/placement rules in
[0005](../decisions/0005-workload-capacity-qos-and-placement.md)); app-local
constraints (a root fs that must stay writable, an image's uid) stay inline.

## Lock it in

After editing, update the baseline and commit it in the same PR:

```sh
python3 .github/scripts/check-comments.py --write   # regenerate the allowlist
python3 .github/scripts/check-comments.py           # verify it passes
```

The baseline **only ever shrinks** — see
[0006](../decisions/0006-comment-ratchet.md). Never add an entry for a comment
you could just delete.

## Also report

- **A lines-shed estimate.** Count comment-only lines in the scope and state the
  method, e.g. `grep -rc '^\s*#' <scope>`, minus `# yaml-language-server:`
  directives.

## Verification

- `python3 .github/scripts/check-comments.py` passes.
- `yamllint --strict -c .yamllint.yaml apps/ bootstrap/` passes.
- The PR contains no comment change without a matching baseline update.
