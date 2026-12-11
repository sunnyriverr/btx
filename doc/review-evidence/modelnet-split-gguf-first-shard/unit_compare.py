from pathlib import Path
import sys
from types import ModuleType

root = Path.cwd()
path = root / sys.argv.pop(1) / "contrib/modelnet"
source = root / "candidate/contrib/modelnet/test_generate_local.py"
sys.path.insert(0, str(path))
exec(compile(source.read_bytes(), str(source), "exec"))
