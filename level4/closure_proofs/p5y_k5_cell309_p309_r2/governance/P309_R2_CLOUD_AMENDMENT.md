# P309-r2 Cloud host amendment (2026-10-03)

This is an append-only amendment to the r2 governance record. The prior
`OWNER_INSTRUCTIONS_R2_MSG4_VERBATIM.md` remains byte-identical and remains the
historical instruction for the earlier Cloud session.

## Owner supersession

The owner subsequently instructed: “改成本地运行吧那就，或者改成cloud运行，但是限制流量200G” and then confirmed: “可以，要把包括execution做完”. This amendment supersedes the earlier prohibition on using that Cloud session as an official host, for a new Codex Cloud environment only. It does not retroactively bless the earlier session or any evidence produced there.

## Host and budget

The qualification host is provider-neutral `openai-hosted` Codex Cloud, one Linux
workspace with `single_tenant_cloud=true`. The adapter records hashed boot,
machine, hostname, interpreter and environment identity. Cloud qualification and
execution use a process-group supervisor in place of systemd. Network access is
restricted to the repository source and Codex control domains; no bulk data is
relayed through the Mac.

The visible ingress plus egress budget is exactly **200,000,000,000 decimal bytes**.
The supervisor stops operational work at **190,000,000,000 bytes**. Counter
rollback, identity change, or monitor failure is fail-closed. A pre-marker budget
failure records zero target evaluations. A post-marker failure is
`EXECUTION_INDETERMINATE` and is never retried.

## Authority boundaries

This amendment authorizes qualification preparation and execution design only. It
creates no grant and does not authorize a target evaluation by itself. A separate
owner-approved `P309_GRANT.json` commit at the frozen head is still required;
the existing driver grant checks, production marker, pending-result ref, result
schema, and no-retry rules remain authoritative and unchanged.

The qualification package stops at `READY_FOR_OWNER_GRANT_DECISION`. Execution is
performed once, only after that decision, and the Cloud launch record, traffic
record, marker, pending evidence, result, and post-execution verification are
preserved in the P309 namespace.
