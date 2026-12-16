# Agent Instructions

Flux CD GitOps repo. Merging to `main` is a production change.

## Vault

The Obsidian vault is the source of truth. Read `brief` first. Everything else on demand.

- Open a page by slug: `list_notes` (name filter) gives its path. Take the one ending in `/<slug>`, then `read_note`. Unsure of the slug → search `folder='wiki/homelab'`.
- Browsing → the hub `wiki/homelab/homelab` lists every page.
- New or changed app → `deploy-new-app`, `flux-app-pattern`.
- Stack overview → `homelab-architecture`.
- Rollback or recovery → `homelab-rollback`.
- Verification → `homelab-workflows`.
- CI, Renovate, PR rules → `homelab-ci-and-renovate`, `renovate`, `pr-required-workflow`.
- Limits, QoS, placement → `workload-capacity-qos-and-placement`.
- Something looks wrong but may be intentional → read that page's "Why / history" before "fixing" it.

Read `SCHEMA` and `ME` only when you write to the vault. Never edit wiki pages. Hand off with `vault-handoff` to `raw/inbox/`.

## Verification

```sh
nix shell nixpkgs#yamllint --command yamllint --strict -c .yamllint.yaml apps/ bootstrap/

nix shell nixpkgs#docker --command docker run --rm \
  -v "$PWD:/github/workspace" -w /github/workspace \
  ghcr.io/home-operations/flate:0.7.3 test --path .github/flux-local
```

A plain `kustomize build` skips `dependsOn` and `postBuild.substitute`. It is not validation.

## Authority gate

Changing anything externally observable in production → confirm an existing convention or a vault page settles it. A default, or "it happened to be set this way", is not authority. Otherwise stop and ask.

That covers ingress hosts and ports, storage classes, PVC sizing, security contexts, replica counts, resource limits, secret handling, namespace layout and chart version pins.

## Stop and ask

- Deleting or resizing a PVC/PV, or any data-loss risk. `prune: true` deletes live resources when a manifest is removed.
- Changing Secret/SOPS handling or `.sops.yaml`.
- Deleting a namespace or a CloudNativePG `Cluster`/`Database`.
- Changing CI or Renovate automerge behavior. Hand off a dated entry for `homelab-ci-and-renovate` and ask the owner.
- Any change the repo does not settle.

## Done

`flate test` and `yamllint --strict` pass locally. For risky changes, say what would confirm a clean live reconcile: `flux reconcile` output, HelmRelease and Kustomization `status.conditions`, pod status. CI only proves manifests render.
