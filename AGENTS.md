# Agent Instructions

Flux CD GitOps repo: merging to `main` is a production change.

## Where knowledge lives

The Obsidian vault is the source of truth for the homelab. Start every session
by reading `SCHEMA` (rules), `ME` (owner), `index` and `brief` (the current-facts
digest); the vault's own design and conventions are in `vault-design`.

- Homelab entry point: `wiki/homelab/homelab` (the hub lists every homelab
  page), then `wiki/homelab/homelab-architecture`, `wiki/homelab/flux-app-pattern`,
  `wiki/homelab/deploy-new-app`, `wiki/homelab/homelab-rollback`,
  `wiki/homelab/homelab-workflows`.
- Rationale lives in vault topic pages' "Why / history":
  `wiki/homelab/homelab-ci-and-renovate`, `wiki/general/renovate`,
  `wiki/general/pr-required-workflow`,
  `wiki/homelab/workload-capacity-qos-and-placement`.
  Check the hub and the topic page before "fixing" something that looks
  intentional.
- Wiki pages live in `wiki/<project>/` (`homelab`, `dotfiles`, `general`,
  `vault`); search with `folder='wiki/homelab'` when the project is known.

Do not edit vault wiki pages. Hand off via vault-handoff to raw/inbox/ only.

## Verification

```sh
nix shell nixpkgs#yamllint --command yamllint --strict -c .yamllint.yaml apps/ bootstrap/

nix shell nixpkgs#docker --command docker run --rm \
  -v "$PWD:/github/workspace" -w /github/workspace \
  ghcr.io/home-operations/flate:0.7.3 test --path .github/flux-local
```

A plain `kustomize build` skips `dependsOn` and `postBuild.substitute`: not validation.

## Authority gate

Before changing anything externally observable in production (ingress
hosts/ports, storage classes, PVC sizing, security contexts, replica counts,
resource limits, secret handling, namespace layout, chart version pins),
confirm an existing convention or a vault topic page settles it. A
default, or "it happened to be set this way", is not authority. Otherwise
stop and ask.

## Stop and ask before

- Deleting or resizing a PVC/PV, or any data-loss risk (`prune: true` deletes
  live resources when a manifest is removed).
- Changing Secret/SOPS handling or `.sops.yaml`.
- Deleting a namespace or a CloudNativePG `Cluster`/`Database`.
- Changing CI or Renovate automerge behavior; hand off a dated entry for the
  vault topic page (`wiki/homelab/homelab-ci-and-renovate`) via vault-handoff
  and ask the owner.
- Any change where the repo doesn't state which option is correct.

## Definition of done

`flate test` and `yamllint --strict` both pass locally. For risky changes, state
what would confirm a clean live reconcile (`flux reconcile` output, HelmRelease/
Kustomization `status.conditions`, pod status); CI only proves manifests render.
