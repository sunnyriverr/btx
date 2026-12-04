"""Run one case with the verified retained boot inputs and no VM network adapter."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
source = here.parent / 'modelnet-cli-help-operands-20261204'
boot = here.parent / 'modelnet-standalone-quickstart-socket' / 'vm'
mode = sys.argv[1]
assert mode in ('stock', 'fixed')
payload = here / f'native-{mode}'
evidence = payload / 'evidence'
vm = payload / 'vm'
app = payload / 'quickstart'
for folder in (evidence, vm, app):
    folder.mkdir(parents=True, exist_ok=True)
for name in ('linux-cpu.tar.gz', 'python-amd64.tar.gz', 'ubuntu-amd64.tar.gz', 'case-entry.sh'):
    if not (vm / name).exists():
        os.link(source / 'vm' / name, vm / name)
archive = vm / 'linux-cpu.tar.gz'
with archive.open('rb') as stream:
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1048576), b''):
        digest.update(chunk)
assert archive.stat().st_size == 125494841
assert digest.hexdigest() == '2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50'
client = here / f'model-{mode}' / 'contrib/modelnet/btx-model'
(app / 'btx-model').write_bytes(client.read_bytes())
(app / 'case.py').write_bytes((here / 'model-native-case.py').read_bytes())
command = [
    str(boot / 'vfkit'), '--cpus', '2', '--memory', '1536',
    '--bootloader', f'linux,kernel={boot / "debian-linux"},initrd={source / "vm/initrd.gz"},cmdline=console=hvc0 rdinit=/smoke-init loglevel=5',
    '--device', f'virtio-serial,logFilePath={evidence / "guest-serial.log"}',
    '--device', f'virtio-fs,sharedDir={payload},mountTag=payload',
    '--device', f'virtio-fs,sharedDir={evidence},mountTag=evidence',
    '--device', 'rosetta,mountTag=rosetta',
]
with (evidence / 'vfkit.log').open('wb') as log:
    result = subprocess.run(command, stderr=subprocess.STDOUT, stdout=log, timeout=150)
if result.returncode:
    raise SystemExit(f'vfkit returned {result.returncode}; see vfkit.log')
report = json.loads((evidence / 'result.json').read_text())
checks, obs = report['checks'], report['observations']
assert checks.keys() == {'positional_dash', 'out_dash', 'explicit_stdout', 'ordinary_card'}
assert obs['helper_exit'] == 0
assert obs['client_sha256'] == hashlib.sha256(client.read_bytes()).hexdigest()
verdict = int(not all(checks.values()))
assert f'BTX_VM_ENTRY_EXIT={verdict}' in (evidence / 'guest-serial.log').read_text(errors='replace')
for case, ok in checks.items():
    print(f'{case}: {"PASS" if ok else "FAIL"}')
raise SystemExit(verdict)
