from __future__ import annotations
import os, sys, tempfile, time
from pathlib import Path

FNS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FNS / "code"))
import p309_cloud as C


def check(name, value):
    if not value:
        raise AssertionError(name)


def main():
    env = {"P309_CLOUD_ENVIRONMENT_ID": "env-1"}
    p = C.cloud_provenance({"cloud_environment_id": "env-1", "provider": "openai-hosted"}, env)
    check("provider", p["provider"] == "openai-hosted")
    check("environment hash", p["cloud_environment_id_sha256"] == C.sha256_text("env-1"))
    check("stable identity", C.cloud_continuity(p, dict(p), {})["pass"])
    changed = dict(p, boot_id_sha256="x" * 64)
    check("boot change", not C.cloud_continuity(p, changed, {})["pass"])
    missing = dict(p); missing["cloud_environment_id_sha256"] = None
    check("missing env", not C.cloud_continuity(p, missing, {})["pass"])
    net = """Inter-| Receive | Transmit\n face |bytes packets errs drop fifo frame compressed multicast|bytes packets errs drop fifo colls carrier compressed\n eth0: 10 0 0 0 0 0 0 0 20 0 0 0 0 0 0 0\n lo: 99 0 0 0 0 0 0 0 99 0 0 0 0 0 0 0\n"""
    counters = C.read_net_bytes(net)
    check("loopback", counters == {"eth0": 30})
    check("delta", C.traffic_delta({"eth0": 30}, {"eth0": 50}) == 20)
    try:
        C.traffic_delta({"eth0": 50}, {"eth0": 40})
    except C.CloudError:
        pass
    else:
        raise AssertionError("rollback")
    check("threshold", C.budget_state(190_000_000_000) == "stop")
    check("invalid ordering", C.budget_state(0, 10, 10) == "invalid")
    with tempfile.TemporaryDirectory() as td:
        rec = Path(td) / "record.jsonl"
        budget = Path(td) / "budget.json"
        cfg = C.CloudRunConfig("test", [sys.executable, "-c", "import time; time.sleep(.02)"], td, td,
                               str(rec), str(budget), .005, dict(os.environ))
        out = C.run_cloud(cfg, None, lambda: dict(p), lambda: {"eth0": 0})
        check("supervisor rc", out["rc"] == 0)
        check("record", rec.exists() and out["record_sha256"])
        rec2, budget2 = Path(td) / "record2.jsonl", Path(td) / "budget2.json"
        ticks = iter(({"eth0": 0}, {"eth0": 190_000_000_000}))
        cfg2 = C.CloudRunConfig("budget", [], td, td, str(rec2), str(budget2), .001, {},
                                marker_path=None)
        out2 = C.run_cloud(cfg2, lambda _record: 0, lambda: dict(p), lambda: next(ticks))
        check("pre marker budget", out2["reason"] == "PRE_MARKER_TRAFFIC_BUDGET_FAIL" and out2["rc"] != 0)
        rec3, budget3, marker = Path(td) / "record3.jsonl", Path(td) / "budget3.json", Path(td) / "marker"
        ticks3 = iter(({"eth0": 0}, {"eth0": 190_000_000_000}))
        cfg3 = C.CloudRunConfig("budget", [], td, td, str(rec3), str(budget3), .001, {}, marker_path=str(marker))
        def mark(_record):
            marker.write_text("armed")
            return 0
        out3 = C.run_cloud(cfg3, mark, lambda: dict(p), lambda: next(ticks3))
        check("post marker budget", out3["reason"] == "EXECUTION_INDETERMINATE")
    print("PASS test_p309_cloud")


if __name__ == "__main__":
    main()
