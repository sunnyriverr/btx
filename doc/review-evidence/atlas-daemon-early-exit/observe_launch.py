"""Compare the startup classification using a hash-verified disposable BTX daemon."""
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time


root = Path(__file__).resolve().parent
variant = sys.argv[1]
compiled = root / f"launch-{variant}"
rustc = Path.home() / Path(".rustup/toolchains/1.95.0-aarch64-apple-darwin/bin/rustc")
argv = [rustc, "-A", "unused_mut", "--edition=2021", root / "observe_launch.rs", "-o", compiled]
if variant == "candidate":
    argv += ["--cfg", "candidate"]
subprocess.run(argv, check=True, timeout=20)
retained = root.parent / "release-follow-through-1206/exact-node-acceptance/verified-input"
stamp = json.loads((retained / "BINARY-INPUTS.json").read_text())
for field, folder in (("binary_sha256", "bin"), ("dependency_sha256", "lib")):
    for name, expected in stamp[field].items():
        with (retained / folder / name).open("rb") as data:
            assert hashlib.file_digest(data, "sha256").hexdigest() == expected
print(f'{variant} with verified daemon {stamp["source"]}', flush=True)
with tempfile.TemporaryDirectory(prefix="launch-regtest-", dir=root) as tmp:
    work = Path(tmp)
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    (work / "btx.conf").write_text(f"""nosettings=1
[regtest]
listen=0
networkactive=0
listenonion=0
discover=0
dnsseed=0
fixedseeds=0
natpmp=0
swapnet=0
autoupdate=0
softwareexpiry=0
rpcport={port}
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
""")
    env = {"HOME": str(work), "PATH": "/usr/bin:/bin", "LC_ALL": "C",
           "DYLD_LIBRARY_PATH": str(retained / "lib")}
    flags = [f"-datadir={work}", "-chain=regtest", "-server=1"]
    daemon = retained / "bin/btxd"

    def launch(binary, options):
        result = subprocess.check_output([compiled, binary, *options], env=env, text=True, timeout=10).strip()
        phase, pid, explanation = result.split(" ", 2)
        return phase, int(pid), explanation

    def rpc(*cmd):
        return subprocess.run([retained / "bin/btx-cli", f"-datadir={work}", "-regtest", f"-rpcport={port}", *cmd],
                              env=env, capture_output=True, text=True, timeout=5)

    def await_exit(pid):
        for _ in range(100):
            if subprocess.run(["/bin/ps", "-p", str(pid), "-o", "pid="], capture_output=True).returncode != 0:
                return
            time.sleep(0.1)
        raise RuntimeError("Owned disposable daemon did not exit")

    healthy, pid, message = launch(daemon, flags)
    try:
        assert healthy == "SUCCEEDED"
        for _ in range(70):
            r = rpc("getblockchaininfo")
            if r.returncode == 0:
                break
            time.sleep(0.1)
        else:
            raise RuntimeError("healthy helper never reached disposable regtest RPC")
        assert json.loads(r.stdout)["chain"] == "regtest"
        assert not json.loads(rpc("getnetworkinfo").stdout)["networkactive"]
        print(f"Healthy: {healthy}; {message}; owned node remains responsive after launcher exit", flush=True)
        failure, other_pid, explanation = launch(daemon, flags)
        await_exit(other_pid)
        # Independently observe the daemon itself for stock, which does not classify its exit.
        check = subprocess.run([daemon, *flags], env=env, capture_output=True, text=True, timeout=10)
        diagnostic = (check.stderr + check.stdout).replace(str(work), "<datadir>").strip()
        assert check.returncode != 0, diagnostic
        assert pid != other_pid
        assert failure == ("FAILED" if variant == "candidate" else "SUCCEEDED")
        assert rpc("getblockcount").returncode == 0
        print(f"Occupied datadir: {failure}; {explanation}; identical direct command exits {check.returncode}", flush=True)
        print("Direct daemon diagnostic: " + diagnostic[:500] if diagnostic else "Daemon sent startup diagnostics to its configured log.", flush=True)
        clean, _, status = launch("/usr/bin/true", [])
        assert clean == "SUCCEEDED"
        print(f"Clean parent exit control: {clean}; {status}", flush=True)
    finally:
        if rpc("stop").returncode != 0:
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        await_exit(pid)
        print("Disposable regtest RPC stopped", flush=True)
