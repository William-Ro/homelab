# Agent Instructions

Flux CD GitOps repo: merging to `main` is a production change.

## Where knowledge lives

- Obsidian vault (read `SCHEMA` first): `projects/homelab/index`, then
  `architecture`, `flux-app-pattern`, `playbook-deploy-new-app`,
  `runbook-rollback`, `workflows`.
- Decisions (ADRs): vault `projects/homelab/decisions`. Check before "fixing"
  something that looks wrong; it may be intentional.

## Verification

```sh
nix shell nixpkgs#yamllint --command yamllint --strict -c .yamllint.yaml apps/ bootstrap/

nix shell nixpkgs#docker --command docker run --rm \
  -v "$PWD:/github/workspace" -w /github/workspace \
  ghcr.io/home-operations/flate:0.7.3 test --path .github/flux-local
```

A plain `kustomize build` skips `dependsOn` and `postBuild.substitute`; it is
not validation.

## Authority gate

Before changing anything externally observable in production (ingress
hosts/ports, storage classes, PVC sizing, security contexts, replica counts,
resource limits, secret handling, namespace layout, chart version pins),
confirm an existing convention or a vault decision record settles it. A
default, or "it happened to be set this way", is not authority. Otherwise
stop and ask.

## Stop and ask before

- Deleting or resizing a PVC/PV, or any data-loss risk (`prune: true` deletes
  live resources when a manifest is removed).
- Changing Secret/SOPS handling or `.sops.yaml`.
- Deleting a namespace or a CloudNativePG `Cluster`/`Database`.
- Changing CI or Renovate automerge behavior; add a new decision record to the vault
  (`projects/homelab/decisions`).
- Any change where the repo doesn't state which option is correct.

## Definition of done

`flate test` and `yamllint --strict` both pass locally. For risky changes,
state what would confirm a clean live reconcile (`flux reconcile` output,
HelmRelease/Kustomization `status.conditions`, pod status); CI only proves
the manifests render.
