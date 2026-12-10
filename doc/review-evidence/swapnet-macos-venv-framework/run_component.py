import importlib.util
import json
from pathlib import Path
import subprocess
import sys

workspace = Path.cwd()
variant = sys.argv[1]
source = workspace / variant
root = workspace / f"final-stage-{variant}"
mode = sys.argv[2] if len(sys.argv) > 2 else "venv"
if mode == "venv":
    python = workspace / "runtime/bin/python"
else:
    python = Path("/opt/homebrew/bin/python3.15")
root.mkdir()
binary = root / "libexec/btxd.real"
binary.parent.mkdir()
version, base = subprocess.check_output([python, "-I", "-c",
    "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}'); print(sys.base_prefix)"],
    text=True).splitlines()
framework = Path(base) / "Python"
print(f"layout={mode}, CPython={version}, framework_file={framework.is_file()}", flush=True)
subprocess.run(["clang", "-Wl,-headerpad_max_install_names", "wrapper-probe.c", str(framework),
                "-o", str(binary)], check=True)
print(subprocess.check_output(["otool", "-L", binary], text=True), end="", flush=True)
spec = importlib.util.spec_from_file_location("mac_runtime", source / "scripts/release/bundle_macos_python_runtime.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
try:
    included = module.bundle_macos_python(root, source_root=source, python=str(python), architecture="arm64")
except Exception as exc:
    print(f"FAIL: {type(exc).__name__}: {exc}", flush=True)
    raise SystemExit(1)
print(f"PASS staged built-in import, closure and architecture check; {len(included)} files", flush=True)
relocated = root.with_name(root.name + "-relocated")
root.rename(relocated)
framework_home = relocated / f"lib/Python.framework/Versions/{version}"
module_env = {"PATH": "/usr/bin:/bin"}
print(subprocess.check_output(["otool", "-L", relocated / "libexec/btxd.real"],
                              text=True).strip(), flush=True)
print(subprocess.check_output([relocated / "libexec/btxd.real"], env=module_env,
                              text=True).strip(), flush=True)
result = subprocess.check_output([framework_home / f"bin/python{version}", "-I", "-B", "-c",
    "import cryptography,_cffi_backend,sqlite3,sys; from cryptography.hazmat.primitives.ciphers.aead import AESGCM; "
    "import json; print(json.dumps([sys.prefix,cryptography.__file__,_cffi_backend.__file__,sqlite3.__file__]))"],
    text=True,env=module_env)
reported = [Path(x).resolve() for x in json.loads(result)]
assert all(p.is_relative_to(relocated.resolve()) for p in reported)
print("PASS after relocating entire stage: linked executable starts and Python and dependency "
      "locations resolve within relocated output.", flush=True)
