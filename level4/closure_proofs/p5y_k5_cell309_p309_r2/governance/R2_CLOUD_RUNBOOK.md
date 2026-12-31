# P309-r2 Codex Cloud runbook

Use one Codex Cloud `large` Linux environment, one clone, and restricted network
access. Keep the repository and all evidence in that environment; the Mac is only
an interactive control surface.

1. Provision the environment with Python 3.11.15, Git, at least 40 GB free disk,
   and the exact allowlist required to clone and read the repository. Record the
   environment template and identity hashes. Do not install packages during a run.
2. Clone branch `claude/p5y-k5-cell309-p309-r2` once. Create a fresh empty
   `P309_SCRATCH_ROOT` inside the clone's permitted roots and a Cloud host config
   with provider `openai-hosted`, `single_tenant_cloud=true`, the environment hash,
   and traffic limits 200000000000 / 190000000000.
3. Run the read-only audit and preserve its JSON. Run one `cloud-drill`; a Cloud
   identity, Q-HOST, supervisor, or traffic failure ends the attempt.
4. Complete the Cloud delta review, static checks, pin checks, and pre-freeze
   review. Generate freeze parameters on the same environment and run
   `cloud-official` exactly once. Preserve a failed attempt; never retry it.
5. Run the independent qualification review. If every gate passes, prepare the
   package and stop at `READY_FOR_OWNER_GRANT_DECISION`.
6. Only an owner may decide the grant. The owner creates and commits the valid
   `authorization/P309_GRANT.json` at the frozen head. This runbook never creates
   or edits that file.
7. After the grant commit, run `cloud-execute` once with target inputs already
   inside the Cloud workspace. The supervisor records traffic continuously. A
   pre-marker failure leaves production refs absent; a post-marker failure is
   `EXECUTION_INDETERMINATE` and must not be retried.
8. Run post-execution verification and one checkpoint push. Preserve the Cloud
   launch, supervisor, budget, marker, pending, result, and review evidence.

All commands are run from the r2 namespace directory. The launcher is the only
entry point for Cloud modes:

```text
P309_SCRATCH_ROOT=<fresh> python3.11 -B code/p309_launch.py --mode cloud-drill --host-config <config>
P309_SCRATCH_ROOT=<fresh> python3.11 -B code/p309_launch.py --mode cloud-official --host-config <config>
P309_SCRATCH_ROOT=<fresh> python3.11 -B code/p309_launch.py --mode cloud-host-rerun --host-config <config>
P309_SCRATCH_ROOT=<fresh> python3.11 -B code/p309_launch.py --mode cloud-execute --host-config <config>
```

The last command is unavailable until the owner grant is valid and the target
inputs are inside the configured Cloud roots.

## Cloud host-config minimum

The launcher accepts the existing six launch settings plus the following Cloud
fields. Replace the placeholders inside the workspace; do not commit a live
configuration containing environment identifiers or target paths.

```json
{
  "provider": "openai-hosted",
  "single_tenant_cloud": true,
  "cloud_environment_id_sha256": "<64 lowercase hex characters>",
  "p309_roots": ["<absolute clone or workspace root>"],
  "target_inputs": "<absolute target-input path inside one configured root>",
  "traffic_hard_limit_bytes": 200000000000,
  "traffic_stop_threshold_bytes": 190000000000,
  "traffic_sample_s": 1.0,
  "python_version": "3.11.15",
  "interpreter": "<absolute CPython 3.11.15 path>",
  "glibc": "<recorded glibc>",
  "branch": "refs/heads/claude/p5y-k5-cell309-p309-r2"
}
```

`target_inputs` is stored in launch evidence only as a hash. The wrapper checks
that the live path is within `p309_roots` before it starts the driver.
