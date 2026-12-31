"""Strict Darwin observations for the formal P309 local-Mac host path.

All command invocations are fixed, read-only probes.  Values that identify the
machine are hashed before they leave this module; process command lines are
hashed by the caller and never returned as evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import time
from pathlib import Path

PROVIDER = "local-mac"
TRAFFIC_HARD_LIMIT_BYTES = 200_000_000_000
TRAFFIC_STOP_THRESHOLD_BYTES = 190_000_000_000


class MacError(RuntimeError):
    pass


def sha(value: str | bytes) -> str:
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def _run(argv: list[str], timeout: float = 5.0) -> str:
    """Run one literal read-only system probe with no shell and bounded output."""
    try:
        p = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, text=True, timeout=timeout, check=True)
    except (OSError, subprocess.SubprocessError) as exc:
        raise MacError("Darwin probe failed: %s" % type(exc).__name__) from exc
    return p.stdout


def _sysctl(name: str) -> str:
    if name not in {"kern.boottime", "kern.osproductversion", "kern.osrelease", "hw.ncpu", "hw.memsize"}:
        raise MacError("unapproved sysctl name")
    return _run(["/usr/sbin/sysctl", "-n", name]).strip()


def parse_net_bytes(text: str) -> dict[str, int]:
    """Parse one Darwin `netstat -ibn` snapshot, counting each Link row once."""
    out: dict[str, int] = {}
    seen: set[str] = set()
    for line in text.splitlines():
        fields = line.split()
        if len(fields) < 10 or fields[0].startswith("Name") or "<Link#" not in line:
            continue
        iface = fields[0]
        if iface.startswith("lo") or iface in seen:
            continue
        seen.add(iface)
        try:
            # Name Mtu Network Address Ipkts Ierrs Ibytes Opkts Oerrs Obytes
            ibytes, obytes = int(fields[6]), int(fields[9])
        except (IndexError, ValueError) as exc:
            raise MacError("malformed Darwin network counter") from exc
        if ibytes < 0 or obytes < 0:
            raise MacError("negative Darwin network counter")
        out[iface] = ibytes + obytes
    if not out:
        raise MacError("no non-loopback Darwin network counters")
    return out


def read_net_bytes() -> dict[str, int]:
    return parse_net_bytes(_run(["/usr/sbin/netstat", "-ibn"]))


def traffic_delta(start: dict[str, int], now: dict[str, int]) -> int:
    total = 0
    for iface in set(start) | set(now):
        old, new = int(start.get(iface, 0)), int(now.get(iface, 0))
        if old < 0 or new < old:
            raise MacError("Darwin network counter rollback on %s" % iface)
        total += new - old
    return total


def cpu_seconds(text: str) -> float:
    """Parse `ps -o time=` output (MM:SS or HH:MM:SS)."""
    value = text.strip()
    parts = value.split(":")
    if len(parts) not in (2, 3) or not all(p.isdigit() or (i == len(parts) - 1 and p.count(".") == 1 and p.replace(".", "").isdigit())
                                      for i, p in enumerate(parts)):
        raise MacError("malformed Darwin CPU time")
    nums = [float(p) if i == len(parts) - 1 else int(p) for i, p in enumerate(parts)]
    if len(nums) == 2:
        minutes, seconds = nums
        if seconds >= 60:
            raise MacError("invalid Darwin CPU seconds")
        return float(minutes * 60 + seconds)
    hours, minutes, seconds = nums
    if minutes >= 60 or seconds >= 60:
        raise MacError("invalid Darwin CPU time")
    return float(hours * 3600 + minutes * 60 + seconds)


def runtime_identity() -> dict:
    interpreter = os.path.realpath(sys.executable)
    try:
        digest = hashlib.sha256(Path(interpreter).read_bytes()).hexdigest()
    except OSError:
        digest = None
    return {"python": platform.python_version(), "implementation": platform.python_implementation(),
            "interpreter_sha256": digest, "platform": sys.platform, "arch": platform.machine(),
            "libc": platform.libc_ver()[0] or None, "libc_version": platform.libc_ver()[1] or None,
            "kernel": platform.release(), "os_version": _sysctl("kern.osproductversion")}


def _machine_uuid() -> str:
    value = _run(["/usr/sbin/ioreg", "-rd1", "-c", "IOPlatformExpertDevice"])
    for line in value.splitlines():
        if "IOPlatformUUID" in line and "=" in line:
            return line.split("=", 1)[1].strip().strip('"')
    raise MacError("Darwin machine UUID unavailable")


def _boot_seconds() -> float:
    raw = _sysctl("kern.boottime")
    # { sec = 1790694015, usec = 414642 } ...
    import re
    m = re.search(r"sec\s*=\s*(\d+).*usec\s*=\s*(\d+)", raw)
    if not m:
        raise MacError("Darwin boot time unavailable")
    return float(m.group(1)) + float(m.group(2)) / 1e6


def provenance(cfg: dict) -> dict:
    now = time.time()
    boot = _boot_seconds()
    machine = _machine_uuid()
    rt = runtime_identity()
    return {"provider": PROVIDER, "boot_id_sha256": sha(str(boot)),
            "machine_id_sha256": sha(machine), "hostname_sha256": sha(socket.gethostname()),
            "kernel": rt["kernel"], "os_version": rt["os_version"], "arch": rt["arch"],
            "python": {"version": rt["python"], "implementation": rt["implementation"]},
            "runtime": rt, "boot_wall_s": now - boot, "monotonic_s": time.monotonic(),
            "traffic": read_net_bytes(), "single_tenant_cloud": False}


def continuity(base: dict, now: dict, cfg: dict) -> dict:
    checks = {
        "provider": base.get("provider") == now.get("provider") == PROVIDER,
        "same_boot": base.get("boot_id_sha256") == now.get("boot_id_sha256") and bool(base.get("boot_id_sha256")),
        "same_machine": base.get("machine_id_sha256") == now.get("machine_id_sha256") and bool(base.get("machine_id_sha256")),
        "same_hostname": base.get("hostname_sha256") == now.get("hostname_sha256"),
        "same_runtime": base.get("runtime") == now.get("runtime"),
        "same_os": base.get("os_version") == now.get("os_version"),
        "no_suspend": abs(float(now.get("boot_wall_s", 0.0)) - float(base.get("boot_wall_s", 0.0)))
        <= float(cfg.get("suspend_tolerance_s", 5.0)),
    }
    return {"pass": all(checks.values()), "checks": checks, "instance_unverified": False, "provider": PROVIDER}


def available_memory_gb() -> float:
    # vm_stat reports pages; page size is fixed by sysctl on supported macOS.
    page = int(_run(["/usr/sbin/sysctl", "-n", "vm.pagesize"]).strip())
    stats = _run(["/usr/bin/vm_stat"])
    import re
    free = 0
    for key in ("Pages free", "Pages inactive", "Pages purgeable"):
        m = re.search(r"^%s:\s+(\d+)" % re.escape(key), stats, re.M)
        if m:
            free += int(m.group(1))
    return free * page / 1e9


def snapshot() -> dict[int, dict]:
    """Read Darwin process rows through fixed `ps` columns; command text is retained only transiently."""
    raw = _run(["/bin/ps", "-axo", "pid=,ppid=,uid=,time=,command="])
    out: dict[int, dict] = {}
    for line in raw.splitlines():
        fields = line.strip().split(None, 4)
        if len(fields) < 5:
            continue
        try:
            pid, ppid, uid = int(fields[0]), int(fields[1]), int(fields[2])
            cpu = cpu_seconds(fields[3])
        except (ValueError, MacError):
            continue
        out[pid] = {"pid": pid, "ppid": ppid, "uid": uid, "cpu_s": cpu, "cmd": fields[4]}
    return out


def host_id() -> str:
    return sha("local-mac:" + _machine_uuid() + "\nhostname:" + socket.gethostname())


def budget_state(delta: int, hard_limit: int = TRAFFIC_HARD_LIMIT_BYTES,
                 stop_threshold: int = TRAFFIC_STOP_THRESHOLD_BYTES) -> str:
    if hard_limit <= 0 or stop_threshold <= 0 or stop_threshold >= hard_limit or delta < 0 or delta > hard_limit:
        return "invalid"
    return "stop" if delta >= stop_threshold else "ok"
