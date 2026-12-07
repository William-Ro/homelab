# Agent Instructions

Flux CD GitOps repo: merging to `main` is a production change.

## Where knowledge lives

- Obsidian vault (read `SCHEMA` first): `projects/homelab/index`, then
  `architecture`, `flux-app-pattern`, `deploy-new-app`, `rollback`, `workflows`.
- Rationale lives in vault topic pages' "Why / history":
  `projects/homelab/ci-and-renovate`, `entities/renovate`,
  `concepts/pr-required-workflow`, `concepts/workload-capacity-qos-and-placement`.
  Check `projects/homelab/index` and the topic page before "fixing" something
  that looks intentional.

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
- Changing CI or Renovate automerge behavior; update the vault topic page
  (`projects/homelab/ci-and-renovate`) with a dated entry and ask the owner.
- Any change where the repo doesn't state which option is correct.

## Definition of done

`flate test` and `yamllint --strict` both pass locally. For risky changes, state
what would confirm a clean live reconcile (`flux reconcile` output, HelmRelease/
Kustomization `status.conditions`, pod status); CI only proves manifests render.
