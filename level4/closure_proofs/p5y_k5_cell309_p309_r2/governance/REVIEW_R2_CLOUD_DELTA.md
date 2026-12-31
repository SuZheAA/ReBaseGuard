# Independent r2 Cloud delta review

**Review status:** CONDITIONAL / `READY_FOR_OWNER_GRANT_DECISION` package preparation only.

## Scope

This review compares the Codex Cloud adapter and process-group supervisor with
`docs/superpowers/specs/2026-10-03-p309-codex-cloud-200gb-design.md`. It covers the
provider-neutral host path, 200 GB traffic budget, Cloud launcher/Q-HOST records,
grant-gated execution wrapper, and unchanged P309 scientific/exactly-once pins.

## Findings

* `p309_cloud.py` records hashed Cloud identity, excludes loopback traffic, rejects
  counter rollback, and returns `stop` at 190,000,000,000 bytes with a hard limit
  of 200,000,000,000 bytes.
* Cloud modes use a POSIX process group and do not call `systemd-run` or AWS IMDS.
  Launch records use schema `P309_R2_CLOUD_LAUNCH/1` and redact external paths.
* Cloud Q-HOST accepts only Cloud records with `supervisor_kind=cloud-process-group`
  and checks Cloud identity continuity through the same adapter.
* `p309_cloud_execute.py` invokes the driver's read-only `preflight-execute` mode before starting a child. That mode checks the committed grant, bindings, governance state, and pre-marker admission without writing the exposure ledger. It creates no grant, marker, pending ref, or result on refusal. The existing `_arm_marker`, `_persist_pending`, and `run_execute` code is unchanged.
* The 200 GB budget and 190 GB operational stop are bound into freeze parameters and
  the append-only Cloud amendment. The amendment explicitly preserves the prior
  Cloud prohibition as historical evidence and records the later owner supersession.
* Local pure Cloud tests and the existing host decision suite pass. The existing
  exactly-once suite cannot run in this pre-freeze checkout because the committed
  freeze manifest is absent; this is a package prerequisite, not a Cloud adapter
  failure.

## Conditions before official qualification

1. Run in a fresh Codex Cloud Linux workspace with Python 3.11.15, at least four
   CPUs, 8 GB available RAM, and 40 GB free disk. The current Mac is deliberately
   rejected by the Cloud durability preflight.
2. Record the environment identity and template hashes, perform one `cloud-drill`,
   and complete the pre-freeze review before `cloud-official`.
3. Generate and commit the normal P309 freeze manifest/record on that workspace;
   the current branch has no freeze directory yet.
4. Complete official qualification once and stop at
   `READY_FOR_OWNER_GRANT_DECISION`. A separate owner grant commit remains required
   before `cloud-execute`.

No target input was read and no target evaluation was performed by this review.
