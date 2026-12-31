# P309-r2 local Mac runbook

Use one Mac, one clone, and no concurrent cell-308 or P309 heavy process. Keep
the repository, target inputs and evidence local. Do not contact AWS or Vultr.

1. Install/use the pinned CPython 3.11.15 already present on the Mac. Do not
   install packages during the run. Record the interpreter and machine UUID hash
   in a local host config; never commit the live config.
2. Stop or wait for concurrent cell-308 work. The gate must observe at least the
   configured foreign patterns and sufficient available memory. Do not bypass a
   gate by lowering thresholds during an attempt.
3. Create a fresh resolved scratch directory outside the clone. Run the read-only
   audit and preserve its JSON in the local scratch root.
4. Run exactly one `local-mac-drill`, generate the freeze params and manifest on
   the same clean clone, then run exactly one `local-mac-official`.
5. Complete the independent review. If all gates pass, stop at
   `READY_FOR_OWNER_GRANT_DECISION`.
6. Only the owner creates and commits `authorization/P309_GRANT.json` at the
   frozen HEAD. This runbook and its code never create it.
7. After the grant commit, put target inputs below a configured `p309_roots`
   path and run `local-mac-execute` once. The supervisor counts all non-loopback
   Mac link traffic and preserves its budget record.
8. Run post-execution verification and one checkpoint push. A post-marker
   failure is terminal and must not be retried.

The launcher entry points are:

```text
P309_SCRATCH_ROOT=<fresh-resolved-dir> python3.11 -B code/p309_launch.py --mode local-mac-drill --host-config <config>
P309_SCRATCH_ROOT=<fresh-resolved-dir> python3.11 -B code/p309_launch.py --mode local-mac-official --host-config <config>
P309_SCRATCH_ROOT=<fresh-resolved-dir> python3.11 -B code/p309_launch.py --mode local-mac-host-rerun --host-config <config>
P309_SCRATCH_ROOT=<fresh-resolved-dir> python3.11 -B code/p309_launch.py --mode local-mac-execute --host-config <config>
```

The final command is unavailable until the freeze, qualification review, owner
grant, frozen HEAD and target-input root checks all pass.
