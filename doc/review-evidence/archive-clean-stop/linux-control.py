"""Run the exact revised gate payload against the cached Linux archive in the offline guest."""
import importlib.util
from pathlib import Path
import subprocess
import sys

file = "/payload/source/scripts/release/verify_archive_clean_start.py"
spec = importlib.util.spec_from_file_location("clean_start_gate", file)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
root = Path(sys.argv[1])
env = {
    "PATH": "/usr/bin:/bin",
    "HOME": str(root / "home"),
    "BTX_GATE_ARCHIVE": "/payload/vm/linux-cpu.tar.gz",
    "BTX_GATE_PREFIX": str(root / "prefix"),
    "BTX_GATE_DATADIR": str(root / "data"),
    "BTX_GATE_RPCPORT": "18943",
    "BTX_GATE_WAIT": "90",
    "BTX_GATE_STOP_WAIT": "45",
    "BTX_GATE_ARGS": "-swapnet=1 -modelnet=0 -connect=0",
}
cmd = ["/bin/sh", "-c", module.START_SCRIPT]
result = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=300, check=False)
print(result.stdout, end="")
print(result.stderr, end="", file=sys.stderr)
assert result.returncode == 0
assert result.stdout.splitlines()[-1] == "gate-ok"
assert not (root / "data/regtest/btxd.pid").exists()
log = (root / "data/regtest/debug.log").read_text()
assert "Shutdown: done" in log
print("native archive: SwapNet-enabled regtest startup and completed shutdown passed")
