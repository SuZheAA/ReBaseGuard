# P309-r2 Codex Cloud qualification and execution design

## Status and decision boundary

This design changes the proposed qualification host from the AWS worker to an OpenAI-hosted Codex Cloud Linux workspace. It covers the worker-tier drill, the official qualification, the grant package, and the later exactly-once target execution. It does not itself issue a grant or consume the production marker.

The current r2 branch remains the reviewed Cloud candidate at `revision`. The current state has zero new Γ309 evaluations, no grant, no production marker, and no pending-result ref.

The 2026-10-03 owner instruction to use Codex Cloud and include execution supersedes the earlier overnight instruction that said the Cloud Session was not an acceptable official host. That supersession must be preserved as a new verbatim owner amendment before any freeze or qualification. The existing scientific bytes, exactly-once sites, and target grant boundary remain in force.

## Goals

* Complete the r2 worker drill, freeze, single official qualification, independent review, and grant package on Codex Cloud.
* Support the later target execution through the existing grant, marker, pending-result, and sealed-result path.
* Enforce a combined ingress plus egress budget of 200,000,000,000 decimal bytes for traffic visible inside the Cloud workspace. Stop at 190,000,000,000 bytes to retain a 10 GB safety margin for in-flight data and accounting uncertainty.
* Restrict network access to the exact GitHub and Codex control domains required by the environment.
* Keep all bulk repository, qualification, and execution data inside the Cloud workspace or GitHub; the Mac is not a data relay.
* Preserve the no-retry, no-resumption, exactly-once semantics. A post-marker failure remains `EXECUTION_INDETERMINATE`.

## Non-goals

* Treating the Mac as an official qualification or execution host.
* Replacing the scientific producer, verifier, guard, grant schema, marker names, result schema, or target protocol.
* Running a target evaluation before a valid owner-approved grant is committed at the frozen head.
* Assuming that Codex Cloud's product account or billing limits are a 200 GB network quota. The runtime budget is an in-workspace byte budget; provider-side control traffic is outside the bytes visible to the workload and must be reported as an unmeasured limitation.

## Host model

The Cloud environment uses the `large` OpenAI-hosted sandbox size (4 vCPU and 16 GB memory). The environment template uses restricted network access and an explicit allowlist. The template must expose a Linux `/proc` view, a stable workspace identity, CPython 3.11.15, glibc, and enough disk for the full clone and scratch data.

The current AWS-specific IMDS requirement becomes a provider adapter. The Cloud adapter records hashes of the environment identity, boot id, machine id, hostname, interpreter and glibc. It refuses continuity if the boot, machine, workspace identity, interpreter or glibc changes. The adapter records that the workspace is containerized and binds the Cloud environment template and environment identity hash in the launch record; this is an explicit amendment to the current `not_in_container` requirement.

Codex Cloud is treated as single-tenant for this run. There is no cell-308 checkout, process set, or foreign workload in the workspace. The Cloud configuration therefore uses an empty foreign-root set and an explicit `single_tenant_cloud=true` field. The Q-HOST monitor still checks continuity and other ReBaseGuard processes, but does not invent cell-308 observations. The new field is validated and included in the independent review.

## Launch and data flow

1. Provision one reusable Codex Cloud environment from the pinned r2 branch. The clone is made directly from GitHub inside the workspace. No repository archive or full clone crosses the Mac.
2. Run the read-only Cloud host audit and the restricted-network preflight. The audit writes only a compact JSON record with hashed identities, runtime facts, disk, memory, process visibility, and traffic counters.
3. Start `cloud-drill` through the new Cloud supervisor. It creates a fresh scratch root, a process group, a launch record, a traffic monitor, and the existing worker-tier topology drill. The drill remains development evidence until the independent review accepts the Cloud delta.
4. Generate the r2 freeze on the same Cloud environment after the drill and pre-freeze review. The freeze manifest pins the Cloud interpreter, glibc and environment identity adapter.
5. Start `cloud-official` once through the supervisor. It runs the existing qualification runner with the new host adapter and traffic monitor. It never retries or resumes.
6. Preserve the full qualification evidence in the Cloud workspace, run the independent qualification review, and prepare the proposed authorization package. Checkpoint pushes are performed only through the reviewed checkpoint tool.
7. After the owner grant decision, commit a valid `P309_GRANT.json` at the frozen head. The execution wrapper starts only from that grant commit and checks the existing pre-marker admission, runtime pins, host binding, and empty marker namespace.
8. Run exactly one `cloud-execute` process group with the target inputs already present in the Cloud workspace or fetched through the restricted allowlist. The existing driver arms the marker once, persists the pending result once, and writes the sealed result through the existing paths. The traffic monitor remains active for the whole execution.
9. If execution seals successfully, run the existing post-execution checks and checkpoint the result. If the monitor, supervisor, workspace, runtime, or host identity fails after marker consumption, preserve the evidence and classify the result as `EXECUTION_INDETERMINATE`; do not retry.

## Cloud supervisor interface

Add a provider-neutral supervisor module used by `cloud-drill`, `cloud-official`, `cloud-host-rerun`, and `cloud-execute`.

The supervisor accepts a mode, an immutable host configuration, a scratch root, a traffic budget file, and the command to run. It creates an exclusive launch record before the child starts. The record includes the mode, command hash, process-group id, environment identity hash, traffic baseline, budget, threshold, and configuration hashes. Secrets and full paths outside the P309 root are redacted.

The supervisor starts the child in a new session/process group, monitors the group and traffic counters, and sends SIGTERM followed by SIGKILL to the group on a fail-closed condition. It records the reason before stopping. A supervisor death, loss of the traffic monitor, or inability to read counters is itself a failure. There is no fallback to an unsupervised process.

The existing systemd launcher remains available for a future compliant self-hosted Linux worker, but Cloud qualification and execution use the new supervisor mode. The mode is recorded so Cloud evidence cannot be mistaken for AWS or systemd evidence.

## Traffic budget

The Cloud adapter reads byte counters from every non-loopback interface visible in `/proc/net/dev`, records the initial counter set, and samples the sum of received plus transmitted bytes at a fixed interval. Counter rollback, missing interfaces, integer overflow, or unreadable counters fails closed. The monitor writes start, sample, threshold and stop events to a JSONL file with monotonic timestamps.

The configured hard budget is `200000000000` bytes and the operational stop threshold is `190000000000` bytes. At or above the threshold, the monitor signals the supervisor. Before marker consumption this produces a non-consuming failure. After marker consumption it produces `EXECUTION_INDETERMINATE`, preserving the single-use semantics. The launch record, attempt report, and final handoff include the counters and threshold.

The Cloud environment network policy is restricted to exact domains required for GitHub clone/fetch/push and the Codex control channel. Package installation is disabled after setup; dependencies are pinned and prepared once. The design does not claim that provider-side harness traffic is covered by the in-workspace counters, so that limitation is disclosed in the host audit and review.

## Failure semantics

* Any failed host preflight, restricted-network setup, identity check, process-group setup, or traffic-counter read refuses before the run directory can start an attempt.
* Any Cloud workspace deletion, session expiry, supervisor death, monitor gap, runtime change, or traffic threshold ends the current attempt with no retry.
* A pre-marker failure leaves the production namespace empty and records zero target evaluations.
* A post-marker failure preserves the marker and pending evidence and is `EXECUTION_INDETERMINATE`; it cannot be converted to a fallback or retried.
* A missing or invalid grant, a wrong frozen head, a marker collision, or an execution-host mismatch refuses before marker arming.
* If Codex Cloud cannot keep a session alive for the full qualification or target execution window, the run stops before marker arming and the handoff remains at the grant-package stage. It is never represented as a successful execution.

## Validation and review

The implementation requires a new delta review because it changes host semantics and the owner instruction. The validation sequence is:

1. Unit tests for provider identity continuity, single-tenant isolation, process-group cleanup, traffic-counter parsing, counter rollback, budget threshold, and pre/post-marker failure classification.
2. Static scan and pin review showing no changes to the scientific producer/verifier, exactly-once sites, grant checks, or production names.
3. A Cloud drill with a synthetic traffic-budget trip before marker consumption and a synthetic supervisor failure after marker consumption. These are development controls, never target evidence.
4. A full Cloud worker drill with the actual environment template, followed by the independent delta review and pre-freeze review.
5. Freeze and one official qualification on the same Cloud environment, followed by independent qualification review.
6. Grant-package validation without a marker. Only after a separate owner grant decision may the execution wrapper be exercised.
7. For execution, a pre-marker dry admission, exactly-once marker/pending/result checks, post-execution verification, traffic report, and a final checkpoint.

The success endpoint for qualification is `READY_FOR_OWNER_GRANT_DECISION`. The success endpoint for execution is one sealed `P309_RESULT.json` with exactly one target evaluation and the production marker naming the grant commit. No result is accepted if the traffic budget, supervisor, host identity, or post-execution checks fail.

## Known external constraints

OpenAI-hosted Codex Cloud provides a Linux workspace and documented container sizes, but it does not document a built-in 200 GB network quota or a guaranteed systemd PID 1. The traffic budget and supervisor are therefore application-level controls, and the new owner amendment must accept the containerized provider model. If the Cloud environment cannot supply the required long-running window or the required GitHub credentials, the implementation must stop before official qualification rather than silently downgrade the evidence.
