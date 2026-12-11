import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile

archives=Path(sys.argv[1])
paths=(
    (archives/"llama.tar.gz","32af61fb235f2cced4a291977c425926884e6f2dc59bdd72017fa8285cabe7db"),
    (archives/"checkout/stories260K.gguf","047bf46455a544931cff6fef14d7910154c56afbc23ab1c5e56a72e69912c04b"))
for file,wanted in paths:
    actual=hashlib.sha256(file.read_bytes()).hexdigest()
    assert actual==wanted
    print(f"{file.name} sha256={actual}")
root=Path.cwd()
with tarfile.open(paths[0][0]) as tar:
    assert sum(m.size for m in tar.getmembers()) < 180_000_000
    tar.extractall(root/"backend",filter="data")
base=next((root/"backend").rglob("llama-gguf-split")).parent
out=root/"cases/split"
out.mkdir(parents=True,exist_ok=True)
subprocess.run([base/"llama-gguf-split","--split-max-tensors","16",paths[1][0],out/"stories260K"],check=True,timeout=15)
assert len(list(out.glob("*.gguf"))) >= 2
for part in sorted(out.glob("*.gguf")):
    print(f"{part.name} sha256={hashlib.sha256(part.read_bytes()).hexdigest()}")
