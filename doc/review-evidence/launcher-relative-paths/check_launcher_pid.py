"""Start checkout's detached launcher and supervisor with its bounded fake mining RPC."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import time

def main():
    scripts = Path(sys.argv[1]).resolve()
    fixture = (scripts / "test-live-mining-loop-health.sh").read_text()
    rpc = fixture.split('cat > "${TMPDIR}/fake-cli-launch-cwd" <<\'EOF\'\n', 1)[1].split('\nEOF', 1)[0]
    results = []
    for label in ("absolute", "relative", "default_results_from_relative_datadir"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            state = root / "state"
            state.mkdir()
            caller = root / "operator directory"
            caller.mkdir()
            (caller / "data").mkdir()
            cli = caller / "fake cli"
            cli.write_text(rpc + "\n")
            cli.chmod(0o755)
            trace = state / "cwd.txt"
            relative = label != "absolute"
            results_dir = caller / "results" if label != "default_results_from_relative_datadir" else caller / "data/mining-ops"
            address = caller / "address.txt"
            address.write_text("fixture-address\n")
            args = ["bash", str(scripts / "start-live-mining.sh"), "--sleep=1", "--daemon=/usr/bin/false", "--no-default-bootstrap-peers",
                    '--should-mine-command=test "$(cat "$EXPECTED_PIDFILE")" = "$$" && kill -0 "$$" && echo "$$" > "$STATE_DIR/observed-pid"',
                    "--address-file=" + (address.name if relative else str(address)),
                    "--cli=" + ("./fake cli" if relative else str(cli)),
                    "--datadir=" + ("data" if relative else str(caller / "data"))]
            if label != "default_results_from_relative_datadir":
                args.append("--results-dir=" + ("results" if relative else str(results_dir)))
            env = {k: v for k, v in os.environ.items() if not k.startswith("BTX_")}
            pidfile = results_dir / "live-mining-loop.pid"
            env.update(BTX_MINING_MAX_LOOPS="2", STATE_DIR=str(state), EXPECTED_PIDFILE=str(pidfile),
                       BTX_MINING_HOST_OS_FOR_TEST="Linux", BTX_MINING_HOST_ARCH_FOR_TEST="x86_64")
            proc = subprocess.run(args, cwd=caller, env=env, timeout=12, capture_output=True, text=True)
            log = results_dir / "live-mining-loop.log"
            for _ in range(60):
                if log.exists() and "deadbeef" in log.read_text():
                    break
                if "No such file" in proc.stderr:
                    break
                time.sleep(.05)
            for _ in range(100):
                if not (results_dir / "live-mining-loop.pid").exists():
                    break
                time.sleep(.05)
            results.append(dict(case=label, launcher_status=proc.returncode,
                                observed_live_supervisor_pid=int((state / "observed-pid").read_text()) if (state / "observed-pid").exists() else None,
                                removed_on_exit=not pidfile.exists(),
                                reported_expected_pid_path=f"pid file: {pidfile} launch_cwd:" in proc.stdout,
                                invoked_from_expected_dir=trace.exists() and Path(trace.read_text().strip()) == results_dir,
                                simulated_mining_reply_recorded=log.exists() and "deadbeef" in log.read_text(),
                                wrote_expected_supervisor_log=(results_dir / "live-mining-agent.out").exists(),
                                launcher_stderr=proc.stderr.strip().replace(str(scripts), "<source>/contrib/mining").replace(tmp,"<fixture>")))
    print(json.dumps(results,indent=2))
    return all(r["launcher_status"] == 0 and r["invoked_from_expected_dir"] and r["simulated_mining_reply_recorded"]
               and r["wrote_expected_supervisor_log"] and r["observed_live_supervisor_pid"]
               and r["removed_on_exit"] and r["reported_expected_pid_path"] for r in results)

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
