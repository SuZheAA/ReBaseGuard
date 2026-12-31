# P309 official local Mac Implementation Plan

> **For agentic workers:** Use executing-plans inline, as already chosen by the owner. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Port the formal P309 host/execution machinery to the owner's Mac without bypassing freeze, qualification or owner grants.

**Architecture:** A Darwin adapter provides strict identity, network, process and runtime observations. Explicit provider dispatch preserves prior Linux paths; a supervised POSIX group runs Mac modes.

**Tech Stack:** CPython 3.11.15 stdlib, Darwin sysctl/ioreg/ps/netstat/vm_stat, POSIX wait4/RLIMIT_CPU and caffeinate.

**Spec:** docs/superpowers/specs/2026-10-03-p309-local-mac-design.md

## Global Constraints

No AWS/Vultr calls. Provider local-mac; 200000000000/190000000000 byte limits. No production grant creation, no target evaluation before admission, no retries. Preserve ratified marker/pending ASTs. Tests writing ledgers run in scratch copies. Actual qualification and independent review are required before claiming readiness.

### Task 1: Darwin observations

Files: create code/p309_mac.py and tests/test_p309_mac.py under level4/closure_proofs/p5y_k5_cell309_p309_r2.

Interfaces: parse_net_bytes(text)->dict[str,int], cpu_seconds(text)->float, provenance(cfg)->dict, continuity(base,now,cfg)->dict, runtime_identity()->dict, host_id()->str, snapshot()->dict, mem_available_gb()->float.

- [ ] Add fixtures asserting `parse_net_bytes` excludes lo0, counts each Link row once, and rejects malformed/duplicate rows; assert cpu_seconds accepts Darwin minutes/seconds and rejects garbage.
- [ ] Run `python3.11 tests/test_p309_mac.py` before adapter exists.
- [ ] Implement fixed read-only command boundaries with timeouts; never return UUIDs or command arguments in evidence.
- [ ] Run parser tests and actual read-only provenance/network/CPU audit on this Mac.
- [ ] Commit adapter and tests.

### Task 2: Formal host/runtime dispatch

Files: modify code/p309_host.py, code/p309_guard.py, code/p309_driver.py, code/make_freeze_manifest.py, code/make_freeze_params.py and host controls.

- [ ] Add local-mac schema tests rejecting Cloud/single-tenant claims and incorrect traffic limits.
- [ ] Route Darwin identity, resources, process sampling, child kill identity and CPU accounting to the adapter. Runtime equality covers provider/platform/libc rather than equal absent glibc.
- [ ] Verify guard.host_id and manifest/driver runtime agree on the real Mac. Keep Linux representations unchanged.
- [ ] Run host tests in isolated copies and refresh only reviewed scanner pins.
- [ ] Commit host portability.

### Task 3: Launcher, monitor and execution

Files: modify code/p309_cloud.py, code/p309_launch.py, code/p309_qualify.py; add focused code/p309_mac_execute.py if provider separation requires it.

- [ ] Add injected continuity callback to POSIX supervisor; test Mac record schema, pre/post-marker budget trips and group cleanup.
- [ ] Use local-mac-drill, local-mac-official, local-mac-host-rerun and local-mac-execute with strict record/provider binding; no Cloud record admission.
- [ ] Include run-specific caffeinate child; keep output in files to prevent pipe deadlocks. Check final continuity/counters and kill surviving group descendants.
- [ ] Invoke existing committed-grant preflight and driver exactly once; validate target roots; no grant writes.
- [ ] Verify refusal paths have zero target evaluations and no production refs.
- [ ] Commit launcher/monitor integration.

### Task 4: Governance and qualification preparation

Files: create governance/P309_R2_LOCAL_MAC_AMENDMENT.md, governance/R2_LOCAL_MAC_RUNBOOK.md and a factual implementation review; update freeze pins.

- [ ] Record approved Mac amendment, host CPU/resource prerequisites, sleep policy, traffic accounting limits and preserved owner grant boundary.
- [ ] Run scanner, static T1-T14, runtime equality, host/Mac tests, driver controls and deterministic parameter build using scratch copies.
- [ ] Inspect remaining pre-freeze approval gates before generating official freeze. Report unmet gates precisely; never issue independent review from the implementer.
- [ ] After valid freeze/review, run one local Mac drill and official qualification, preserve actual outcomes; prepare owner grant packet.
- [ ] After separate valid owner grant, execute once and verify/preserve result. Never infer grant from host design approval.

## Self review

Tasks 1-3 cover identity/network/runtime/process and launcher/failure semantics. Task 4 covers governance, review, freeze and grant boundaries. No implementation choice grants target authority.
