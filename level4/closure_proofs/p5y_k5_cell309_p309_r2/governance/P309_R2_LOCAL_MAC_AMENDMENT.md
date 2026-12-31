# P309-r2 local Mac host amendment

Owner-approved 2026-10-03 after AWS and Vultr became unavailable. This amendment
adds `local-mac` as a formal execution provider. It does not alter the scientific
producer, verifier, grant schema, marker names, pending ref, result schema, or the
no-retry rule. AWS and `openai-hosted` Cloud paths remain separate providers.

The Mac adapter binds the Darwin kernel and OS version, architecture, CPython
binary, machine UUID hash, and boot identity. It uses fixed read-only `sysctl`,
`ioreg`, `netstat`, `vm_stat`, and `ps` probes. It does not claim glibc or
single-tenant isolation. A shared-host exclusion gate is mandatory before every
heavy run; any active cell-308 work, stale P309 work, insufficient memory, or
unreadable observation refuses the run.

The supervisor uses one POSIX process group and samples non-loopback Darwin link
counters. The operational stop is exactly 190000000000 bytes and the accepted
hard limit is exactly 200000000000 bytes. These are conservative visible traffic
limits, including unrelated Mac traffic; they are enforced by the supervisor and
are not a provider quota.

The formal sequence is local-mac drill, freeze, local-mac official qualification,
independent review, `READY_FOR_OWNER_GRANT_DECISION`, owner grant at the frozen
HEAD, and one local-mac execution. The implementation never creates or edits the
grant. Pre-marker failures leave target evaluations and production refs absent;
post-marker failures are `EXECUTION_INDETERMINATE` and are never retried.

This amendment authorizes infrastructure portability only. It does not itself
approve a target evaluation or an owner grant.
