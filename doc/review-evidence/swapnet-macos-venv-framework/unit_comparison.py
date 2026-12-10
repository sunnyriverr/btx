from pathlib import Path
import sys

root = Path.cwd()
variant = root / sys.argv.pop(1)
filename = Path("test/util/bundle_macos_python_runtime_test.py")
source = root / "candidate" / filename
__file__ = str(variant / filename)
exec(compile(source.read_bytes(), str(source), "exec"))
