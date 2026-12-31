"""Grant-gated Cloud execution boundary for P309-r2.

This file is deliberately thin: admission stays in p309_driver/p309_guard and the
exactly-once marker/pending sites remain unchanged.  It never manufactures an owner
grant and never retries a failed child.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

FNS = Path(__file__).resolve().parents[1]
REPO = FNS.parents[2]
sys.path.insert(0, str(FNS / "code"))
import p309_cloud as C  # noqa: E402
import p309_host as H  # noqa: E402
try:
    import p309_mac as M  # noqa: E402
except ImportError:
    M = None


DRIVER = FNS / "code" / "p309_driver.py"

def _sha_driver() -> str:
    import hashlib
    return hashlib.sha256(DRIVER.read_bytes()).hexdigest()


def _refusal(exc: BaseException) -> dict:
    return {"pass": False, "refused": type(exc).__name__, "reason": str(exc)[:800],
            "target_evaluations": 0, "marker_armed": False, "pending_written": False}


def preflight_execute(repo: Path, grant: Path | None = None) -> dict:
    """Run the driver's read-only grant validator in a separate process."""
    repo = Path(repo).resolve()
    grant = grant or (repo / "authorization" / "P309_GRANT.json")
    if not grant.exists() or not grant.is_file() or grant.is_symlink():
        return _refusal(RuntimeError("GRANT_MISSING: the owner grant file is absent"))
    env = {"LC_ALL": "C", "PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONNOUSERSITE": "1", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}
    try:
        proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(DRIVER), "preflight-execute"], cwd=str(repo), env=env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return _refusal(exc)
    try:
        rows = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
        detail = rows[-1] if rows else {}
    except (ValueError, IndexError):
        detail = {}
    if proc.returncode != 0 or detail.get("pass") is not True:
        return {"pass": False, "refused": "GRANT_INVALID", "reason": detail or proc.stderr[-800:],
                "target_evaluations": 0, "marker_armed": False, "pending_written": False}
    return {"pass": True, "driver_sha256": _sha_driver(), "preflight": detail,
            "target_evaluations": 0, "marker_armed": False, "pending_written": False}


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def cloud_execute(repo: Path, host_config: Path, target_inputs: Path, scratch: Path) -> int:
    """Run exactly one grant-admitted driver process under the Cloud supervisor."""
    repo, host_config, target_inputs, scratch = map(Path, (repo, host_config, target_inputs, scratch))
    try:
        cfg, _launch = H.load_launch_config(str(host_config), str(repo), True)
        if cfg.get("provider") not in ("openai-hosted", "local-mac"):
            raise H.HostError("execution requires the openai-hosted or local-mac provider")
        if not _inside(target_inputs, repo) and not any(_inside(target_inputs, Path(r)) for r in cfg.get("p309_roots", [])):
            raise H.HostError("target inputs are outside configured Cloud roots")
        launch = os.environ.get("P309_CLOUD_LAUNCH_RECORD")
        if not launch or not Path(launch).is_file():
            raise H.HostError("the Cloud launch record is missing")
        admission = preflight_execute(repo)
        if not admission.get("pass"):
            print(json.dumps(admission, sort_keys=True))
            return 2
        command = [cfg.get("interpreter") or sys.executable, "-I", "-S", "-B",
                   str(DRIVER), "execute"]
        marker_path = os.environ.get("P309_MARKER_PATH")
        env = {"LC_ALL": "C", "PATH": "/usr/bin:/bin", "P309_SCRATCH_ROOT": str(scratch),
               "P309_HOST_CONFIG": str(host_config), "P309_CLOUD_LAUNCH_RECORD": launch,
               "P309_LAUNCH_MODE": "cloud-execute", "P309_TARGET_INPUTS": str(target_inputs)}
        cfg_run = C.CloudRunConfig("local-mac-execute" if cfg.get("provider") == "local-mac" else "cloud-execute", command, str(repo), str(scratch),
                                   str(scratch / "cloud_execute.json"), str(scratch / "cloud_budget.json"),
                                   float(cfg["traffic_sample_s"]), env, int(cfg["traffic_hard_limit_bytes"]),
                                   int(cfg["traffic_stop_threshold_bytes"]), marker_path)
        if cfg.get("provider") == "local-mac":
            cfg_run.continuity_fn = M.continuity
            cfg_run.report_schema = "P309_R2_LOCAL_MAC_RUN/1"
            result = C.run_cloud(cfg_run, None, lambda: M.provenance(cfg), M.read_net_bytes)
        else:
            result = C.run_cloud(cfg_run, None, lambda: C.cloud_provenance(cfg), C.read_net_bytes)
        print(json.dumps({"admission": admission, "run": result}, sort_keys=True, default=str))
        return int(result["rc"])
    except BaseException as exc:
        print(json.dumps(_refusal(exc), sort_keys=True))
        return 2


def main(argv=None) -> int:
    argv = list(argv or sys.argv[1:])
    if len(argv) != 4:
        print("usage: p309_cloud_execute.py REPO HOST_CONFIG TARGET_INPUTS SCRATCH", file=sys.stderr)
        return 2
    return cloud_execute(Path(argv[0]), Path(argv[1]), Path(argv[2]), Path(argv[3]))


if __name__ == "__main__":
    sys.exit(main())
