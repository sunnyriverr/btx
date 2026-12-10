"""Run the CMake generator command under the two Python text profiles."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
output_dir = root / "generated"
output_dir.mkdir(exist_ok=True)
headers = {}
for variant, utf8 in (("stock", "0"), ("stock", "1"), ("candidate", "0"), ("candidate", "1")):
    source = root / variant / "contrib/swapnet"
    output = output_dir / f"{variant}-utf8-{utf8}.h"
    output.unlink(missing_ok=True)
    env = dict(os.environ, LC_ALL="C", PYTHONCOERCECLOCALE="0", PYTHONUTF8=utf8)
    profile = subprocess.check_output(
        [sys.executable, "-c", "import os; print(open(os.devnull).encoding)"],
        env=env, text=True, timeout=10,
    ).strip()
    run = subprocess.run(
        [sys.executable, str(source / "generate_embedded.py"), str(source / "swapnet"), str(output)],
        capture_output=True, text=True, env=env, timeout=15,
    )
    print(f"{variant}, {profile}: exit {run.returncode}; header present={output.exists()}")
    if variant == "stock" and utf8 == "0":
        assert run.returncode == 1 and "UnicodeDecodeError" in run.stderr and not output.exists()
        print(run.stderr.splitlines()[-1])
        continue
    assert run.returncode == 0, run.stderr
    headers[(variant, utf8)] = output.read_bytes()

data = headers[("candidate", "0")]
assert all(header == data for header in headers.values())
print(f"PASS three headers byte-identical: {len(data)} bytes, SHA-256 {hashlib.sha256(data).hexdigest()}")
locales = subprocess.check_output(["locale", "-a"], text=True).splitlines()
if "en_US.ISO8859-1" in locales:
    env = dict(os.environ, LC_ALL="en_US.ISO8859-1", PYTHONCOERCECLOCALE="0", PYTHONUTF8="0")
    for variant in ("stock", "candidate"):
        source = root / variant / "contrib/swapnet"
        output = output_dir / f"{variant}-latin1.h"
        subprocess.run([sys.executable, str(source / "generate_embedded.py"), str(source / "swapnet"), str(output)],
                       env=env, check=True, timeout=15)
        identical = output.read_bytes() == data
        print(f"{variant}, Latin-1: header matches the UTF-8 baseline={identical}")
        assert identical == (variant == "candidate")
compiler = shutil.which("clang++")
assert compiler, "clang++ not found"
subprocess.run([compiler, "-std=c++20", "-fsyntax-only", "-I", str(output_dir), "-x", "c++", "-"],
               input='#include "candidate-utf8-0.h"\nstatic_assert(swapnet::FROZEN_BOOTSTRAP[0] == \'i\');\n',
               text=True, check=True, timeout=30)
print("PASS standalone C++20 compilation of generated header")
