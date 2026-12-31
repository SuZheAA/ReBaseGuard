# P309-r2 Codex Cloud qualification and execution Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a provider-neutral Codex Cloud runner that can perform the r2 worker drill, official qualification, and grant-gated exactly-once execution while stopping before 190 GB of visible network traffic.

**Architecture:** Keep the existing scientific producer, verifier, guard, grant checks, marker sites, and result schema unchanged. Add a focused Cloud adapter for Linux workspace identity and byte counters, a process-group supervisor that replaces systemd only for Cloud modes, and a thin launcher integration that passes the existing qualification and execution runners through those controls. Record the Cloud environment and budget in launch evidence and require a new governance amendment and delta review before qualification.

**Tech Stack:** Python 3.11 standard library, `/proc` counters, POSIX sessions/process groups, existing P309 JSONL evidence, existing static scanner and checkpoint tool, Codex Cloud restricted-network environment.

**Spec:** `docs/superpowers/specs/2026-10-03-p309-codex-cloud-200gb-design.md`

## Global Constraints

* The visible traffic budget is exactly `200000000000` decimal bytes; the operational stop threshold is `190000000000` bytes.
* Cloud launch modes must never change the scientific producer/verifier, grant schema, production marker names, pending-result name, or result schema.
* A pre-marker failure records zero target evaluations and leaves production refs absent; a post-marker failure is `EXECUTION_INDETERMINATE` and is never retried.
* A valid owner-approved grant at the frozen head is required before `cloud-execute`; the implementation never creates a grant.
* Cloud evidence is labelled separately from AWS/systemd evidence; Codex Cloud containerization is an explicit host amendment.
* Network access is restricted to exact GitHub and Codex control domains; package installation happens only during environment setup.
* The Mac is never used as a repository, target-input, or bulk-evidence relay.
* Every test that invokes a tool writing the P309 ledger must run in an isolated temporary copy and must clean generated evidence before returning.

## File Map

* Create `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_cloud.py`: provider-neutral Cloud identity, `/proc/net/dev` counters, budget monitor, process-group supervisor, and redacted launch records.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_host.py`: accept `provider`, `single_tenant_cloud`, `cloud_environment_id_sha256`, and traffic-budget configuration; route continuity and preflight through provider-neutral Cloud identity when selected.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_launch.py`: add `cloud-drill`, `cloud-official`, `cloud-host-rerun`, and `cloud-execute` modes while preserving existing systemd modes byte-for-byte in their command paths.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_qualify.py`: accept a Cloud launch record and supervisor metadata in Q-HOST preflight; keep the existing monitor and failure classification.
* Create `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_cloud_execute.py`: invoke the existing driver `execute` mode only after the frozen grant preflight, inside the Cloud supervisor and traffic monitor.
* Create `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_cloud.py`: pure tests for identity, counters, budget transitions, supervisor cleanup, redaction, and Cloud launch records.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host.py`: add provider-neutral continuity and single-tenant gate cases.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host_controls.py`: add Cloud launcher refusal and pre/post-marker traffic failure cases in an isolated temporary repository.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/make_freeze_params.py`: bind the Cloud host adapter and traffic budget to the proposal without naming an execution host unless an owner answer file exists.
* Create `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/P309_R2_CLOUD_AMENDMENT.md`: record the 2026-10-03 owner supersession of the prior Cloud-host prohibition, the single-tenant semantics, and the 200 GB budget.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/R2_AWS_SESSION_INSTRUCTIONS.md`: add the provider-neutral Cloud runbook and state that AWS-specific IMDS checks are replaced only in Cloud modes.
* Create `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/R2_CLOUD_RUNBOOK.md`: exact Codex Cloud environment setup, allowlist, one clone, drill, qualification, grant gate, and execution commands.
* Modify `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/REVIEW_R2_DELTA_FOLLOWUP_4.md` only through a new append-only Cloud delta review; do not rewrite the accepted historical review.

### Task 1: Add pure Cloud identity and traffic-budget primitives

**Files:**
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_cloud.py`
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_cloud.py`

**Interfaces:**
- `cloud_provenance(cfg: dict, env: Mapping[str, str] | None = None) -> dict` returns hashed `boot_id`, `machine_id`, hostname, interpreter path/sha256, glibc, environment id sha256, and `provider="openai-hosted"`.
- `cloud_continuity(base: dict, now: dict, cfg: dict) -> dict` returns `{"pass": bool, "checks": dict, "instance_unverified": bool}` and fails on boot, machine, hostname, environment id, interpreter, glibc, or suspend changes.
- `read_net_bytes(proc_net_dev: str = "/proc/net/dev") -> dict[str, int]` returns non-loopback `{interface: rx+tx}` counters and rejects malformed, negative, or decreasing counters.
- `traffic_delta(start: dict[str, int], now: dict[str, int]) -> int` returns the sum of per-interface deltas and rejects counter rollback.
- `budget_state(delta: int, hard_limit: int = 200_000_000_000, stop_threshold: int = 190_000_000_000) -> str` returns `"ok"`, `"stop"`, or `"invalid"`.

- [ ] **Step 1: Write failing tests** for stable identity, boot change, missing environment id, loopback exclusion, counter rollback, threshold at 190 GB, and invalid threshold ordering.
- [ ] **Step 2: Run the focused tests** with `python3.11 tests/test_p309_cloud.py`; verify the new symbols are missing or tests fail.
- [ ] **Step 3: Implement the pure functions** with no subprocess writes, no Git calls, no network requests, and deterministic injected input for tests.
- [ ] **Step 4: Run the focused tests** again and verify all cases pass.
- [ ] **Step 5: Commit** with `git add .../code/p309_cloud.py .../tests/test_p309_cloud.py && git commit -m "feat: add cloud identity and traffic budget primitives"`.

### Task 2: Add the Cloud process-group supervisor

**Files:**
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_cloud.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_cloud.py`

**Interfaces:**
- `CloudRunConfig` is a dataclass with `mode: str`, `command: list[str]`, `cwd: str`, `scratch_root: str`, `record_path: str`, `budget_path: str`, `sample_s: float`, and `env: dict[str, str]`.
- `run_cloud(config: CloudRunConfig, run_fn: Callable[[str], int], identity_fn: Callable[[], dict], counter_fn: Callable[[], dict[str, int]]) -> dict` starts the child in a new session, monitors identity and traffic, kills the process group on failure, and returns a JSON-serializable report with `rc`, `reason`, `traffic`, `identity`, `record_sha256`, and `pre_marker`.
- `kill_process_group(pgid: int, grace_s: float = 5.0) -> list[int]` only signals the group created by this supervisor and returns killed PIDs.

- [ ] **Step 1: Add failing tests** for process-group creation, graceful-then-forced stop, budget threshold termination, monitor-read failure, and redacted launch record fields.
- [ ] **Step 2: Run the tests** and verify failure before implementation.
- [ ] **Step 3: Implement the supervisor** using `os.setsid`, `os.killpg`, `subprocess.Popen`, monotonic timestamps, and atomic exclusive record creation. The monitor must write a start row, sample rows, and a stop row before returning.
- [ ] **Step 4: Implement post-marker classification** so the report distinguishes `PRE_MARKER_TRAFFIC_BUDGET_FAIL` from `EXECUTION_INDETERMINATE` without touching production refs.
- [ ] **Step 5: Run the focused tests** and verify process trees are gone and reports are deterministic.
- [ ] **Step 6: Commit** with `git add .../code/p309_cloud.py .../tests/test_p309_cloud.py && git commit -m "feat: supervise cloud process groups"`.

### Task 3: Extend host configuration and continuity for Cloud

**Files:**
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_host.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host_controls.py`

**Interfaces:**
- Add `provider="aws"` to existing configurations; accepted Cloud values are `"openai-hosted"` only.
- Add `single_tenant_cloud: bool`, `cloud_environment_id_sha256: str | None`, `traffic_hard_limit_bytes: int`, `traffic_stop_threshold_bytes: int`, and `traffic_sample_s: float` to the config schema.
- `load_config` rejects Cloud configs missing `single_tenant_cloud=true`, a 64-hex environment id hash, the exact byte limits, or a non-empty Cloud `p309_roots`.
- `durability_preflight` uses Cloud identity checks and requires Linux, x86_64, CPython 3.11.15, glibc, four CPUs, 8 GB available RAM, 40 GB free disk, stable clock, and no unknown traffic counters.
- `exclusion_gate` returns a single-tenant pass with no foreign roots or foreign UIDs only when the Cloud flag is true; it still refuses any other ReBaseGuard process outside the current process group.

- [ ] **Step 1: Add failing configuration tests** for unknown provider, missing environment hash, missing single-tenant flag, wrong byte limits, and Cloud continuity changes.
- [ ] **Step 2: Run the host test files** and verify the new cases fail.
- [ ] **Step 3: Implement the schema and route** only Cloud configs through `p309_cloud.cloud_provenance` and `cloud_continuity`; preserve all AWS behavior and existing key redaction.
- [ ] **Step 4: Add tests** that AWS configs remain unchanged and Cloud configs never read AWS IMDS.
- [ ] **Step 5: Run `python3.11 tests/test_p309_host.py` and `python3.11 tests/test_p309_host_controls.py`** in isolated scratch roots; verify PASS and clean generated evidence.
- [ ] **Step 6: Commit** with `git add .../code/p309_host.py .../tests/test_p309_host.py .../tests/test_p309_host_controls.py && git commit -m "feat: add provider-neutral cloud host checks"`.

### Task 4: Add Cloud launcher modes

**Files:**
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_launch.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host_controls.py`

**Interfaces:**
- Add `cloud-drill`, `cloud-official`, `cloud-host-rerun`, and `cloud-execute` to the mode table. Existing `drill`, `official`, and `host-rerun` remain systemd-only and keep their current argv and checks.
- `cloud_unit_argv(mode: str, cfg: dict, scratch: str, record: str) -> list[str]` returns the child command without `systemd-run`, with `P309_CLOUD_LAUNCH_RECORD`, `P309_TRAFFIC_BUDGET`, `P309_SCRATCH_ROOT`, `P309_HOST_CONFIG`, and `P309_LAUNCH_MODE` in a hermetic environment.
- `cloud_launch_record(mode, cfg, command, record_path) -> dict` returns schema `P309_R2_CLOUD_LAUNCH/1` with hashes only for secrets and external paths.

- [ ] **Step 1: Add failing launcher tests** for mode separation, Cloud `--print-only`, missing traffic budget, missing Cloud identity, and rejection of systemd-only flags.
- [ ] **Step 2: Run the focused tests** and verify failure.
- [ ] **Step 3: Implement Cloud mode dispatch** through `p309_cloud.run_cloud`; do not call `systemd-run` in Cloud modes.
- [ ] **Step 4: Ensure the record is written before the child starts** and includes the Cloud identity, budget, command hash, mode, and config hash.
- [ ] **Step 5: Run launcher tests** and verify existing systemd-mode tests remain unchanged.
- [ ] **Step 6: Commit** with `git add .../code/p309_launch.py .../tests/test_p309_host_controls.py && git commit -m "feat: add cloud launcher modes"`.

### Task 5: Integrate Cloud Q-HOST and qualification runner

**Files:**
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_qualify.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host_controls.py`

**Interfaces:**
- `qhost_preflight(modes: tuple[str, ...])` accepts `cloud-drill`, `cloud-official`, and `cloud-host-rerun` records with `supervisor_kind="cloud-process-group"` and rejects systemd-only records in those modes.
- `start_qhost_monitor` passes Cloud identity and traffic configuration on standard input to the existing monitor; it never puts secrets, full roots, or patterns on the command line.
- `stop_qhost_monitor` merges Cloud traffic outcome into the existing Q-HOST result without changing the existing continuity or monitor-gap semantics.

- [ ] **Step 1: Add failing Q-HOST tests** for Cloud record admission, missing supervisor metadata, traffic monitor death, and pre/post-marker classification.
- [ ] **Step 2: Run the focused tests** and verify failure.
- [ ] **Step 3: Implement Cloud record validation** and traffic result merging.
- [ ] **Step 4: Run the host-control suite** and verify the existing AWS/systemd paths retain their prior verdicts.
- [ ] **Step 5: Commit** with `git add .../code/p309_qualify.py .../tests/test_p309_host_controls.py && git commit -m "feat: bind qualification Q-HOST to cloud launches"`.

### Task 6: Add grant-gated Cloud execution wrapper

**Files:**
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/p309_cloud_execute.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_host_controls.py`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/tests/test_p309_exactly_once.py`

**Interfaces:**
- `preflight_execute(repo: Path, grant: Path) -> dict` calls the existing driver binding and grant checks without arming a marker and returns a refusal-shaped report on failure.
- `cloud_execute(repo: Path, host_config: Path, target_inputs: Path, scratch: Path) -> int` starts exactly one Cloud supervisor, invokes `p309_driver.py execute` with the target inputs already inside the Cloud workspace, and returns the driver exit code without retry.
- The wrapper must refuse if `P309_GRANT.json` is absent, HEAD differs from the grant commit, the marker namespace is non-empty, target inputs are outside the configured roots, or the Cloud launch record is missing.

- [ ] **Step 1: Add failing tests** for missing grant, wrong HEAD, existing marker, target input outside roots, traffic failure before marker, and `EXECUTION_INDETERMINATE` after marker.
- [ ] **Step 2: Run the exactly-once tests** and verify failure.
- [ ] **Step 3: Implement the wrapper** as a thin process boundary; keep `_arm_marker`, `_persist_pending`, and `run_execute` untouched.
- [ ] **Step 4: Verify no target evaluation occurs in refusal cases** by checking the isolated ledger and refs.
- [ ] **Step 5: Run the focused tests** and verify one successful sandbox execution still uses the existing driver path.
- [ ] **Step 6: Commit** with `git add .../code/p309_cloud_execute.py .../tests/test_p309_host_controls.py .../tests/test_p309_exactly_once.py && git commit -m "feat: gate cloud execution through the existing grant path"`.

### Task 7: Bind Cloud host and budget into freeze parameters

**Files:**
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/make_freeze_params.py`
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/P309_R2_CLOUD_AMENDMENT.md`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/R2_AWS_SESSION_INSTRUCTIONS.md`
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/R2_CLOUD_RUNBOOK.md`

**Interfaces:**
- `make_freeze_params.py` adds a deterministic `qualification_host` object with provider, adapter hash, environment template hash, and traffic budget; it continues to emit no target execution host unless `OWNER_OD_R2_6_ANSWER.json` exists.
- The Cloud amendment records the 2026-10-03 owner instruction, supersedes the earlier Cloud-host prohibition, accepts the containerized provider, and retains grant/marker/no-retry boundaries.
- The runbook contains exact setup commands, restricted domains, one-clone rule, audit, drill, qualification, grant-gated execution, checkpoint, and cleanup steps.

- [ ] **Step 1: Write governance tests/checks** that the amendment is append-only, the old verbatim message remains byte-identical, the Cloud budget is 200 GB/190 GB, and the runbook never authorizes a grant by itself.
- [ ] **Step 2: Run the checks** and verify they fail before the new files exist.
- [ ] **Step 3: Implement the freeze parameter fields and write the amendment/runbook** with exact current branch and mode names.
- [ ] **Step 4: Run `python3.11 code/make_freeze_params.py --check`** and verify deterministic output with no execution host unless the owner answer file exists.
- [ ] **Step 5: Commit** with `git add .../code/make_freeze_params.py .../governance/P309_R2_CLOUD_AMENDMENT.md .../governance/R2_AWS_SESSION_INSTRUCTIONS.md .../governance/R2_CLOUD_RUNBOOK.md && git commit -m "docs: amend r2 for Codex Cloud qualification and execution"`.

### Task 8: Add the Cloud delta review and full validation gate

**Files:**
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/governance/REVIEW_R2_CLOUD_DELTA.md`
- Create: `level4/closure_proofs/p5y_k5_cell309_p309_r2/evidence/reviews/REVIEW_R2_CLOUD_DELTA_EXEC_LEDGER.jsonl`
- Modify: `level4/closure_proofs/p5y_k5_cell309_p309_r2/code/checkpoint_push_p309.py` only if the new governance paths need allowlisting.

**Interfaces:**
- The review must independently compare the Cloud adapter and supervisor against the design, check unchanged scientific/exactly-once pins, inspect the budget tests, and state whether the Cloud environment is suitable.
- The review ledger records zero target evaluations for all pre-grant validation.

- [ ] **Step 1: Run the complete local development suite** in isolated scratch roots: static check, scanner, pin list, host tests, exact-once tests, verifier tests, and U2 controls.
- [ ] **Step 2: Run Cloud-specific unit and integration tests** with synthetic budget trips and supervisor failures; verify no production refs or grant are created.
- [ ] **Step 3: Write the independent Cloud delta review** with conditions and the execution ledger.
- [ ] **Step 4: Run the checkpoint dry-run** in a clean clone to avoid unrelated local refs; verify it rejects any target/grant artifacts before the pre-freeze stage.
- [ ] **Step 5: Commit** with `git add .../governance/REVIEW_R2_CLOUD_DELTA.md .../evidence/reviews/REVIEW_R2_CLOUD_DELTA_EXEC_LEDGER.jsonl` and commit the accepted review only after all conditions pass.

### Task 9: Execute the Cloud runbook and preserve the grant boundary

**Files:**
- Operate on: Codex Cloud workspace created from `R2_CLOUD_RUNBOOK.md`
- Evidence: `level4/closure_proofs/p5y_k5_cell309_p309_r2/evidence/host/`, `evidence/drill/`, `qualification/`, `reviews/`, `handoff/`, and later `evidence/execution/`

- [ ] **Step 1:** Create one `large` Cloud environment with restricted network and the exact allowlist; record the environment template and identity hashes.
- [ ] **Step 2:** Clone the r2 branch directly in Cloud, run the read-only host audit, and preserve the audit JSON without routing bulk data through the Mac.
- [ ] **Step 3:** Run `cloud-drill` once; stop on any Cloud identity, supervisor, Q-HOST, or traffic failure.
- [ ] **Step 4:** Complete the Cloud delta review and pre-freeze review; do not freeze while any condition remains.
- [ ] **Step 5:** Generate the freeze on the same Cloud environment, then run `cloud-official` exactly once.
- [ ] **Step 6:** Run the independent qualification review and prepare the grant package; stop at `READY_FOR_OWNER_GRANT_DECISION`.
- [ ] **Step 7:** Only after a separate owner grant decision, commit the valid grant at the frozen head and run `cloud_execute` once. Preserve marker, pending, result, traffic, and supervisor evidence.
- [ ] **Step 8:** Run post-execution verification and one checkpoint push. If the result is indeterminate, preserve it and do not retry.

## Plan Self-Review

* **Spec coverage:** host model is Task 3; launch/supervisor is Tasks 1–5; traffic budget is Tasks 1–2 and 8–9; grant-gated execution is Task 6 and 9; governance amendment is Task 7; independent review is Task 8.
* **Placeholder scan:** no TODO, TBD, FIXME, or unspecified implementation step appears in this plan.
* **Type consistency:** `CloudRunConfig`, `cloud_provenance`, `cloud_continuity`, `read_net_bytes`, `traffic_delta`, `budget_state`, `run_cloud`, `kill_process_group`, `cloud_unit_argv`, `cloud_launch_record`, `preflight_execute`, and `cloud_execute` are defined before use.
* **Scope:** the plan is one provider-adapter project; it deliberately leaves the scientific and exactly-once implementation in place and isolates new behavior in Cloud modules and launch integration.
