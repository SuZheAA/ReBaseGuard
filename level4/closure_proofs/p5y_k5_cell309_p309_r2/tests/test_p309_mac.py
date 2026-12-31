"""Pure Darwin adapter controls; actual probes run only when explicitly requested."""
from __future__ import annotations

import sys
from pathlib import Path

FNS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FNS / "code"))
import p309_mac as M  # noqa: E402


def check(name, ok):
    if not ok:
        raise AssertionError(name)
    print("[PASS]", name)


def main():
    net = """Name Mtu Network Address Ipkts Ierrs Ibytes Opkts Oerrs Obytes Coll
lo0 16384 <Link#1>  00 1 0 999 1 0 888 0
ap1 1500 <Link#4>  aa 10 0 1000 20 0 2000 0
ap1 1500 192.0.2.1 aa 10 - 1000 20 - 2000 -
en0 1500 <Link#5>  bb 1 0 7 2 0 11 0
"""
    check("net_excludes_loopback_and_duplicate", M.parse_net_bytes(net) == {"ap1": 3000, "en0": 18})
    check("net_delta", M.traffic_delta({"en0": 10}, {"en0": 15, "ap1": 2}) == 7)
    try:
        M.parse_net_bytes("en0 1500 <Link#5> bb 1 0 bad 2 0 11 0")
    except M.MacError:
        pass
    else:
        raise AssertionError("malformed net accepted")
    check("cpu_mm_ss", M.cpu_seconds("03:07") == 187)
    check("cpu_hh_mm_ss", M.cpu_seconds("01:02:03") == 3723)
    try:
        M.cpu_seconds("bad")
    except M.MacError:
        pass
    else:
        raise AssertionError("malformed cpu accepted")
    base = {"provider": "local-mac", "boot_id_sha256": "a", "machine_id_sha256": "b",
            "hostname_sha256": "c", "runtime": {"x": 1}, "os_version": "1", "boot_wall_s": 10}
    check("continuity_pass", M.continuity(base, dict(base), {})["pass"])
    changed = dict(base, machine_id_sha256="other")
    check("continuity_machine_change", not M.continuity(base, changed, {})["pass"])
    check("budget_stop", M.budget_state(190_000_000_000) == "stop")
    check("budget_hard_limit", M.budget_state(200_000_000_000) == "stop")
    check("budget_invalid", M.budget_state(200_000_000_001) == "invalid")
    if sys.platform == "darwin":
        live = M.provenance({})
        check("live_provider", live["provider"] == "local-mac")
        check("live_net", bool(live["traffic"]))
        check("live_snapshot", bool(M.snapshot()))
    print("PASS test_p309_mac")


if __name__ == "__main__":
    main()
