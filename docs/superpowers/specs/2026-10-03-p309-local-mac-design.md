# P309-r2 official local Mac design

Owner approval: 2026-10-03 (Asia/Tokyo). The owner selected B, making Mac the formal execution host, then approved the design. AWS and Vultr are excluded from all further operations. Implementation is inline in this chat.

## Contract

Add provider `local-mac`, explicitly distinct from `aws` and `openai-hosted`. Use CPython 3.11.15 on Darwin; bind architecture, macOS version, kernel, interpreter binary and machine UUID hash. Do not claim a glibc runtime on Darwin. Existing Linux runtime fields remain compatible.

Launch records use `P309_R2_LOCAL_MAC_LAUNCH/1`. A separate POSIX session/process group owns the run. A run-specific `caffeinate -i` child prevents idle sleep without changing system power settings; closing the lid, suspend, reboot or identity changes are terminal. The monitor compares boot identity and the wall-clock/monotonic elapsed difference and fails closed if it cannot read required observations.

The machine is shared with desktop applications. No single-tenant claim is allowed. Read the process table without command argument disclosure, classify configured foreign work and other ReBaseGuard work, and refuse conflicting compute. Darwin process observations and child CPU times replace `/proc`; completed CPU accounting and RLIMIT_CPU remain based on resource/wait4.

Read `netstat -ibn` link rows only, exclude loopback, reject missing/malformed/negative/duplicate/rolled-back counters. Count all other machine traffic conservatively, including unrelated apps. Stop at 190000000000 bytes; 200000000000 bytes is the accepted visible limit. Polling is sampled accounting, not a provider quota or packet-level hard cap. No downloads of dependencies or bulk data are required.

## Data flow

Read-only host audit and development controls precede freeze. Preserve runtime/host binding in freeze parameters and manifest on this Mac. Existing topology drill is post-freeze, so perform freeze, local-mac-drill, then local-mac-official exactly once. Qualification and independent review precede READY_FOR_OWNER_GRANT_DECISION. A separate owner decision supplies a committed grant; approval of this host design is not a target grant. local-mac-execute invokes the existing driver once, after read-only committed-grant admission. Target data remains in configured local roots.

## Fault semantics

Pre-marker refusal records zero target evaluations and no marker/pending/result. After a marker, supervisor, network or continuity failure is EXECUTION_INDETERMINATE, preserved without retry. Never modify the ratified _arm_marker or _persist_pending ASTs. Host-git, frozen HEAD, qualification, owner authority and grant expiry gates remain mandatory. Local/Cloud/systemd records cannot cross-admit.

## Implementation boundaries

A focused p309_mac module owns fixed read-only Darwin command invocations, parsers, provenance, continuity, resource/process observations and runtime binding. Existing host, launcher, qualification, guard, manifest and driver dispatch explicitly to this adapter only on Darwin/local-mac. Reuse POSIX supervision with injected continuity rather than label Mac as Cloud. Add tests for counter duplication, missing identity, process ownership, child CPU, lifecycle, admission separation and refusal without grants.

## Validation and governance

Append an owner-authorized Mac infrastructure amendment and runbook. Preserve all historic Cloud/AWS reviews. Scanner allowances list only reviewed fixed command boundaries; refresh pins except ratified sites. Run pure host and Mac tests, scanner, static controls and isolated numerical/exactly-once controls. Freeze only after outstanding review conditions are met; a conditional implementation review is not independent approval. Preserve actual failures and do not claim READY_FOR_OWNER_GRANT_DECISION until official qualification and review pass.

## Self review

All provider paths are explicit; runtime equivalence does not imply host equivalence. The freeze-before-drill ordering follows the existing post-freeze drill contract. No grant, scientific rule, target proxy or retry is introduced. Scope is one host-portability amendment.
