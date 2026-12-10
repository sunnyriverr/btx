import json
import os
from pathlib import Path
import subprocess
import sys

root = Path.cwd()
variant = sys.argv[1]
adapter = root / variant / "contrib/modelnet/generate_local.py"
backend = next((root / "llama").rglob("llama-cli"))
checkout = root / "checkout"
for flavor, executable in (("documented-cli", backend), ("explicit-completion", backend.with_name("llama-completion"))):
    env = dict(os.environ, HOME=str(root / "home"), BTX_LLAMA_CLI=str(executable), BTX_LLAMA_NGL="0", BTX_GENERATE_TIMEOUT_S="12")
    result = subprocess.run([sys.executable, str(adapter), "--dir", str(checkout)],
                            env=env, input=json.dumps({"prompt":"Once upon a time","max_new_tokens":8})+"\n",
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=15)
    print(f"{variant} {flavor} exit={result.returncode} json_lines={len(result.stdout.splitlines())}", flush=True)
    payload=json.loads(result.stdout)
    generated=payload.get("text", "")
    check_markers=["Loading model...", "available commands:", "Exiting...", "> Once upon a time", "t/s"]
    present=[m for m in check_markers if m in generated]
    print(f"generated={payload.get('generated')} chars={len(generated)} console_markers={present} stderr_bytes={len(result.stderr)}",
          flush=True)
    print("response="+json.dumps(payload),flush=True)
    assert result.returncode == 0 and len(result.stdout.splitlines()) == 1 and payload["generated"] and generated
    assert bool(present) == (variant == "stock" and flavor == "documented-cli")
