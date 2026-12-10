import hashlib
from pathlib import Path
import subprocess
import sys
import tarfile

assets=[
    ("llama.tar.gz","https://github.com/ggml-org/llama.cpp/releases/download/b13132/llama-b13132-bin-macos-arm64.tar.gz","32af61fb235f2cced4a291977c425926884e6f2dc59bdd72017fa8285cabe7db",24_000_000),
    ("checkout/stories260K.gguf","https://huggingface.co/ggml-org/tiny-llamas/resolve/def3e2dd70df35ecbf6403ea347de4c5977220c1/stories260K.gguf","047bf46455a544931cff6fef14d7910154c56afbc23ab1c5e56a72e69912c04b",2_000_000),
]
for name,url,expected,limit in assets:
    path=Path(name)
    path.parent.mkdir(exist_ok=True,parents=True)
    if not path.exists():
        subprocess.run(["curl","--proto","=https","-fsSL","--retry","1","--max-time","60","--max-filesize",str(limit),"-o",str(path),url],check=True)
    observed=hashlib.sha256(path.read_bytes()).hexdigest()
    assert observed==expected,(path,observed,expected)
    print(f"{name} {path.stat().st_size} bytes sha256 {observed}",flush=True)
target=Path("llama")
target.mkdir(exist_ok=True)
with tarfile.open("llama.tar.gz") as tf:
    assert sum(m.size for m in tf.getmembers()) <= 180_000_000
    tf.extractall(target,filter="data")
cli=next(target.rglob("llama-cli")).resolve()
print("Verified executable:",cli.name,flush=True)
print(subprocess.run([cli,"--version"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,check=True,timeout=10).stdout.strip(),flush=True)
