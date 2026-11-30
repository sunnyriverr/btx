"""Execute only the launch-directory case from the maintained shell suite."""
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(sys.argv[1]).resolve()
suite = Path(sys.argv[2]).read_text()
start = suite.index('STATE_DIR="${TMPDIR}/state-launch-cwd"')
end = suite.index('STATE_DIR="${TMPDIR}/state-backend-requirement"', start)
with tempfile.TemporaryDirectory() as directory:
    (Path(directory) / 'address.txt').write_text('fixture-address\n')
    context = """set -euo pipefail
SCRIPT_DIR="$1"
TMPDIR="$2"
export BTX_MINING_HOST_OS_FOR_TEST=Linux
export BTX_MINING_HOST_ARCH_FOR_TEST=x86_64
export BTX_MINING_USE_DEFAULT_BOOTSTRAP_PEERS=0
export BTX_MINING_DAEMON=/usr/bin/false
"""
    run = subprocess.run(["bash", "-c", context + suite[start:end], "_", str(script), directory], timeout=12)
    sys.exit(run.returncode)
