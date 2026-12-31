"""Provider-neutral controls for the P309-r2 Codex Cloud execution path.

The module has no AWS dependency.  Identity is descriptive and redacted, traffic is
measured from the local Linux counters, and a child is supervised in its own POSIX
process group.  Callers still own the grant/marker policy.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import signal
import socket
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Mapping

PROVIDER = "openai-hosted"
TRAFFIC_HARD_LIMIT_BYTES = 200_000_000_000
TRAFFIC_STOP_THRESHOLD_BYTES = 190_000_000_000


class CloudError(RuntimeError):
    pass


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def _read_text(path: str, default: str = "") -> str:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return default


def _file_sha(path: str) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for block in iter(lambda: fh.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()
    except OSError:
        return None


def cloud_provenance(cfg: dict, env: Mapping[str, str] | None = None) -> dict:
    env = os.environ if env is None else env
    provider = cfg.get("provider", PROVIDER)
    if provider != PROVIDER:
        raise CloudError("Cloud provider must be openai-hosted")
    environment_id = (env.get("P309_CLOUD_ENVIRONMENT_ID") or env.get("CODEX_CLOUD_ENVIRONMENT_ID")
                      or cfg.get("cloud_environment_id") or "")
    if not environment_id:
        raise CloudError("Cloud environment id is required")
    boot = _read_text("/proc/sys/kernel/random/boot_id")
    machine = _read_text("/etc/machine-id")
    hostname = socket.gethostname()
    interpreter = os.path.realpath(os.sys.executable)
    libc_name, libc_version = platform.libc_ver()
    glibc = "%s %s" % (libc_name, libc_version) if libc_name else platform.platform()
    return {
        "provider": PROVIDER,
        "boot_id_sha256": sha256_text(boot) if boot else None,
        "machine_id_sha256": sha256_text(machine) if machine else None,
        "hostname_sha256": sha256_text(hostname),
        "interpreter": {"path_sha256": sha256_text(interpreter), "sha256": _file_sha(interpreter)},
        "python": {"version": platform.python_version(), "implementation": platform.python_implementation()},
        "glibc": glibc,
        "cloud_environment_id_sha256": sha256_text(environment_id),
        "single_tenant_cloud": bool(cfg.get("single_tenant_cloud", True)),
    }


def _same(base: dict, now: dict, key: str) -> bool:
    # Boot/machine identifiers can be unavailable on a developer Mac; equal absence
    # is stable for pure audit purposes, while environment identity is checked below.
    return base.get(key) == now.get(key) and (base.get(key) is not None or key in ("boot_id_sha256", "machine_id_sha256"))


def cloud_continuity(base: dict, now: dict, cfg: dict) -> dict:
    keys = ("boot_id_sha256", "machine_id_sha256", "hostname_sha256", "cloud_environment_id_sha256")
    checks = {key: _same(base, now, key) for key in keys}
    checks["provider"] = base.get("provider") == now.get("provider") == PROVIDER
    checks["interpreter"] = base.get("interpreter") == now.get("interpreter")
    checks["python"] = base.get("python") == now.get("python")
    checks["glibc"] = base.get("glibc") == now.get("glibc")
    checks["single_tenant_cloud"] = bool(now.get("single_tenant_cloud", cfg.get("single_tenant_cloud", False)))
    suspended = float(now.get("suspended_s", 0.0) or 0.0)
    tolerance = float(cfg.get("suspend_tolerance_s", 5.0))
    checks["suspend"] = suspended <= tolerance
    return {"pass": all(checks.values()), "checks": checks,
            "instance_unverified": False, "provider": PROVIDER}


def read_net_bytes(proc_net_dev: str = "/proc/net/dev") -> dict[str, int]:
    try:
        raw = proc_net_dev if "\n" in proc_net_dev else Path(proc_net_dev).read_text(encoding="utf-8")
    except OSError as exc:
        raise CloudError("cannot read network counters: %s" % exc) from exc
    out: dict[str, int] = {}
    for line in raw.splitlines():
        if ":" not in line:
            continue
        iface, values = line.split(":", 1)
        iface = iface.strip()
        if not iface or iface == "lo":
            continue
        fields = values.split()
        if len(fields) < 9:
            raise CloudError("malformed network counter for %s" % iface)
        try:
            rx, tx = int(fields[0]), int(fields[8])
        except ValueError as exc:
            raise CloudError("non-integer network counter for %s" % iface) from exc
        if rx < 0 or tx < 0:
            raise CloudError("negative network counter for %s" % iface)
        out[iface] = rx + tx
    if not out:
        raise CloudError("no non-loopback network counters")
    return out


def traffic_delta(start: dict[str, int], now: dict[str, int]) -> int:
    total = 0
    for iface in set(start) | set(now):
        old, new = int(start.get(iface, 0)), int(now.get(iface, 0))
        if old < 0 or new < old:
            raise CloudError("network counter rollback on %s" % iface)
        total += new - old
    return total


def budget_state(delta: int, hard_limit: int = TRAFFIC_HARD_LIMIT_BYTES,
                 stop_threshold: int = TRAFFIC_STOP_THRESHOLD_BYTES) -> str:
    if hard_limit <= 0 or stop_threshold <= 0 or stop_threshold >= hard_limit or delta < 0 or delta > hard_limit:
        return "invalid"
    return "stop" if delta >= stop_threshold else "ok"


@dataclass
class CloudRunConfig:
    mode: str
    command: list[str]
    cwd: str
    scratch_root: str
    record_path: str
    budget_path: str
    sample_s: float = 1.0
    env: dict[str, str] = field(default_factory=dict)
    hard_limit_bytes: int = TRAFFIC_HARD_LIMIT_BYTES
    stop_threshold_bytes: int = TRAFFIC_STOP_THRESHOLD_BYTES
    marker_path: str | None = None
    continuity_fn: Callable[[dict, dict, dict], dict] | None = None
    report_schema: str = "P309_R2_CLOUD_RUN/1"


def _atomic_json(path: str, value: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(path + ".tmp-%d" % os.getpid())
    with tmp.open("x", encoding="utf-8") as fh:
        json.dump(value, fh, sort_keys=True, separators=(",", ":"))
        fh.write("\n")
    os.replace(str(tmp), path)


def kill_process_group(pgid: int, grace_s: float = 5.0) -> list[int]:
    if pgid <= 0 or pgid == os.getpgrp():
        raise CloudError("refusing to signal the supervisor's own process group")
    killed: list[int] = []
    try:
        os.killpg(pgid, signal.SIGTERM)
        killed.append(pgid)
    except ProcessLookupError:
        return killed
    deadline = time.monotonic() + max(0.0, grace_s)
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return killed
        time.sleep(0.02)
    try:
        os.killpg(pgid, signal.SIGKILL)
        killed.append(pgid)
    except ProcessLookupError:
        pass
    return killed


def _marker_seen(config: CloudRunConfig) -> bool:
    return bool(config.marker_path and os.path.exists(config.marker_path))


_SUPERVISOR_CONFIG: CloudRunConfig | None = None


def _spawn_cloud():
    config = _SUPERVISOR_CONFIG
    if config is None or not config.command:
        raise CloudError("cloud command is empty")
    env = dict(config.env)
    env.setdefault("P309_CLOUD_MODE", config.mode)
    return subprocess.Popen(config.command, cwd=config.cwd, env=env, start_new_session=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def run_cloud(config: CloudRunConfig, run_fn: Callable[[str], int] | None,
              identity_fn: Callable[[], dict], counter_fn: Callable[[], dict[str, int]]) -> dict:
    """Run one child, sampling identity and traffic until it exits or a budget fails.

    `run_fn` is used by deterministic unit tests and wrappers that own process creation;
    a non-empty command is otherwise started in a new session/process group.
    """
    if budget_state(0, config.hard_limit_bytes, config.stop_threshold_bytes) == "invalid":
        raise CloudError("invalid traffic budget")
    Path(config.scratch_root).mkdir(parents=True, exist_ok=True)
    start_identity = identity_fn()
    start_counter = counter_fn()
    started = time.time()
    rows = [{"event": "start", "utc": started, "identity": start_identity, "traffic": start_counter}]
    process = None
    rc = None
    reason = "completed"
    before_marker = True
    delta = 0
    try:
        if run_fn is not None:
            rc = int(run_fn(config.record_path))
            now_counter = counter_fn()
            now_identity = identity_fn()
            delta = traffic_delta(start_counter, now_counter)
            state = budget_state(delta, config.hard_limit_bytes, config.stop_threshold_bytes)
            if state in ("stop", "invalid"):
                before_marker = not _marker_seen(config)
                reason = "PRE_MARKER_TRAFFIC_BUDGET_FAIL" if before_marker else "EXECUTION_INDETERMINATE"
                rc = 2
            rows.append({"event": "stop", "utc": time.time(), "identity": now_identity, "traffic": now_counter,
                         "delta": delta, "budget": state})
        else:
            global _SUPERVISOR_CONFIG
            _SUPERVISOR_CONFIG = config
            process = _spawn_cloud()
            while process.poll() is None:
                time.sleep(max(0.001, config.sample_s))
                now_identity, now_counter = identity_fn(), counter_fn()
                try:
                    delta = traffic_delta(start_counter, now_counter)
                    state = budget_state(delta, config.hard_limit_bytes, config.stop_threshold_bytes)
                except CloudError as exc:
                    state, reason = "invalid", "TRAFFIC_MONITOR_FAIL:%s" % exc
                rows.append({"event": "sample", "utc": time.time(), "identity": now_identity,
                             "traffic": now_counter, "delta": delta, "budget": state})
                continuity = (config.continuity_fn or cloud_continuity)(start_identity, now_identity, {})
                if not continuity["pass"]:
                    reason = "CLOUD_CONTINUITY_FAIL"
                if state in ("stop", "invalid") or reason != "completed":
                    before_marker = not _marker_seen(config)
                    kill_process_group(os.getpgid(process.pid))
                    if before_marker:
                        reason = "PRE_MARKER_TRAFFIC_BUDGET_FAIL" if state in ("stop", "invalid") else "PRE_MARKER_CLOUD_CONTINUITY_FAIL"
                    else:
                        reason = "EXECUTION_INDETERMINATE"
                    break
            rc = process.wait(timeout=10)
            if reason != "completed" and rc == 0:
                rc = 2
            now_counter, now_identity = counter_fn(), identity_fn()
            delta = traffic_delta(start_counter, now_counter)
            rows.append({"event": "stop", "utc": time.time(), "identity": now_identity, "traffic": now_counter,
                         "delta": delta, "budget": budget_state(delta, config.hard_limit_bytes, config.stop_threshold_bytes)})
    except Exception as exc:
        if process is not None and process.poll() is None:
            try:
                kill_process_group(os.getpgid(process.pid))
            except (CloudError, OSError):
                pass
        if rc is None:
            rc = 2
        reason = "CLOUD_SUPERVISOR_FAIL:%s" % type(exc).__name__
        rows.append({"event": "stop", "utc": time.time(), "error": str(exc)})
    _SUPERVISOR_CONFIG = None
    report = {"schema": config.report_schema, "mode": config.mode, "rc": rc, "reason": reason,
              "traffic": {"delta": rows[-1].get("delta", 0), "hard_limit_bytes": config.hard_limit_bytes,
                           "stop_threshold_bytes": config.stop_threshold_bytes},
              "identity": start_identity, "pre_marker": before_marker, "rows": rows}
    payload = json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n"
    Path(config.record_path).parent.mkdir(parents=True, exist_ok=True)
    with open(config.record_path, "x", encoding="utf-8") as fh:
        fh.write(payload)
    report["record_sha256"] = sha256_text(payload)
    _atomic_json(config.budget_path, report["traffic"])
    return report
