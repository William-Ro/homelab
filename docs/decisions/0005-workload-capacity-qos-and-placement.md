# 0005 Workload capacity: critical-tier QoS and node placement

Date: 2026-12-05

## Status

Proposed

## Context

On 2026-12-05 the `hermes` gateway pod (`ai-system`) was OOM-killed. The kill was
**node-scoped, not a cgroup limit**: the pod's RSS (~560 MiB) was far under its
3 GiB limit, and the lifecycle ledger recorded `suspected_oom=False`,
`oom_kill_scope=host`. The node (`node-02`) ran out of physical RAM.

`node-02` carries the AI stack (`hermes`, `litellm`, `kubesearch-mcp`) *and* the
two largest media bursters (`jellyfin`, `sabnzbd`, 4 GiB limits each) *and*
observability (`mimir-ingester`, `alloy`). Summed container memory **limits** on
the node (~33 GiB) exceed its ~19 GiB allocatable, so a simultaneous burst
(transcode + unpack + an agent turn) exhausts RAM even though steady-state usage
looks fine (~42%).

The kernel OOM killer picks the container with the highest `oom_score`
(= *%memory used on the node* + `oom_score_adj`), and **`oom_score_adj` is
derived from the pod's QoS class, not its PriorityClass**:

| QoS | oom_score_adj |
| --- | --- |
| Guaranteed (`requests == limits`) | −997 (near-immune) |
| BestEffort (no requests) | 1000 |
| Burstable | `min(max(2, 1000 − 1000 × memRequest / nodeMem), 999)` |

`hermes` and `litellm` are Burstable with small memory requests (512 Mi / 768 Mi
on a ~19 GiB node → adj ≈ 974 / 961). That is *why* the OOM killer chose them
over the larger media jobs — a small request makes a pod an attractive target.

The cluster `descheduler` cannot fix this: it is utilization-based and acts only
at its 5-minute sweep (blind to sub-interval bursts), cannot evict pods pinned by
`requiredDuringScheduling` nodeAffinity, and only *evicts* — the kube-scheduler
then re-places by **requests**. No repo convention or decision record settled
capacity/QoS/placement, so this record establishes one.

## Decision

1. **Critical tier = Guaranteed QoS.** Workloads whose loss degrades the cluster
   or the agent (`ai-system` first: `hermes`, `litellm`) set `requests == limits`
   for **CPU and memory on every container, including init containers** — a single
   non-Guaranteed container, or a resource-less init container, makes the whole
   pod Burstable. This yields `oom_score_adj = −997`, so the node OOM killer
   takes a Burstable media/batch pod instead.
2. **Keep the largest bursters off the critical node.** `jellyfin` was pinned to
   `node-02` (the AI node) by hostname for no recorded reason; it moves to
   `node-01`. Node-pool labels (`homelab.reli.cc/pool: ai|media|system`) are the
   intended direction once nodes carry them (nodes are provisioned outside this
   repo).
3. **The descheduler stays a safety net**, not the mechanism. It is not tuned or
   relied on to prevent OOM.

## Alternatives Considered

1. **Custom PriorityClass on the critical tier.** Rejected as the primary fix: a
   custom PriorityClass does **not** change `oom_score_adj` (only the QoS class,
   or the special `system-node-critical`, does), so it would not stop the kernel
   OOM killer. It remains useful for kubelet eviction and scheduler preemption.
2. **Raise the pod memory limits.** Rejected: the kill was node-scoped, so a
   higher limit changes nothing and worsens overcommit.
3. **Rely on the descheduler.** Rejected — see Context.
4. **Remove `jellyfin`'s node pin entirely.** Rejected for now: it could re-land
   on `node-02`; an explicit node is deterministic until node pools exist.

## Consequences

Positive:

- The AI tier survives node memory pressure.
- Less burst contention on `node-02`.

Tradeoffs:

- Guaranteed QoS requires CPU **limits**, which can throttle (CPU limits are
  otherwise avoided in this repo). Values are set well above observed usage.
- Guaranteed requests reserve their full amount on the node.

## Follow-Up

- Right-size requests from measured peaks with VPA in recommendation mode
  (`updateMode: "Off"`) or Goldilocks, then commit the values — the scheduler
  places by requests, so honest requests are the root fix for over-packing.
- Extend Guaranteed QoS to the rest of the critical tier (CoreDNS, observability,
  CNPG) and record the tier in one place.
- Introduce node-pool labels and pin by them instead of hostname.
- Trim inflated media limits (`jellyfin`/`sabnzbd` 4 Gi) and evaluate kubelet
  `--system-reserved` / `--eviction-hard` headroom on `node-02`.
- Remove the unused `longhorn-critical` PriorityClass (storage is
  `democratic-csi`).
