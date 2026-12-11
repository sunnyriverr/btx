from pathlib import Path
import sys
variant=sys.argv.pop(1)
root=Path.cwd()
path=root/"candidate/contrib/modelnet/test_generate_safetensors.py"
sys.path.insert(0,str(root/variant/"contrib/modelnet"))
exec(compile(path.read_bytes(),str(path),"exec"))
