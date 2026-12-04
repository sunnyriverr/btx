"""Host one disposable local model and exercise the documented share-card pipe."""
import hashlib
import json
from pathlib import Path
import platform
import struct
import subprocess
import sys
import time

root = Path('/tmp/modelnet-link-pipe')
root.mkdir()
model = root / 'model'
model.mkdir()
(model / 'model.safetensors').write_bytes(struct.pack('<Q', 2) + b'{}')
results = Path('/results')
client = Path('/quickstart/btx-model')
helper = Path('/artifacts/btx-0.34.18/bin/btx-modeld')
helper_real = Path('/artifacts/btx-0.34.18/libexec/btx-modeld.real')
sock = root / 'store' / 'modeld.sock'
observations = {
    'machine': platform.machine(),
    'client_sha256': hashlib.sha256(client.read_bytes()).hexdigest(),
    'helper_sha256': hashlib.sha256(helper_real.read_bytes()).hexdigest(),
    'launcher_sha256': hashlib.sha256(helper.read_bytes()).hexdigest(),
}
checks = {}


def run(*args, input_text=None):
    result = subprocess.run(
        [sys.executable, str(client), '--json', '--socket', str(sock), *args],
        cwd=root, input=input_text, capture_output=True, text=True, timeout=8,
    )
    try:
        content = json.loads(result.stdout)
    except ValueError:
        content = {}
    return result, content


def uri_of(item):
    return item.get('uri') or item.get('copy_text') or item.get('share_card', {}).get('uri')


def observe(name, delimiter, expected):
    link, card = run('link', observations['model_id'], *delimiter)
    opened, preview = run('open', '-', input_text=link.stdout)
    uri = uri_of(card)
    found = uri_of(preview)
    dash_file = (root / '-').exists()
    observations[name] = dict(
        export_code=link.returncode, preview_code=opened.returncode,
        export_uri_matches=uri == expected, preview_uri_matches=found == expected or preview.get('model_id') == observations['model_id'],
        preview_only=preview.get('preview_only') is True, dash_file_created=dash_file,
        export_error=link.stderr.strip(), preview_error=opened.stderr.strip(),
    )
    row = observations[name]
    checks[name] = (not link.returncode and not opened.returncode and row['export_uri_matches']
                    and row['preview_uri_matches'] and row['preview_only'] and not dash_file)
    if dash_file:
        (root / '-').unlink()


with (results / 'helper.log').open('wb') as log:
    daemon = subprocess.Popen(
        [str(helper), f'-modeldir={sock.parent}', '-modelstorage=auto', '-modelbind=127.0.0.1:29447', '-modelhost'],
        cwd=root, stdout=log, stderr=subprocess.STDOUT,
    )
    try:
        ready = time.monotonic() + 15
        while not sock.is_socket():
            if time.monotonic() >= ready or daemon.poll() is not None:
                raise RuntimeError('standalone helper did not start')
            time.sleep(0.1)
        hosted, record = run('host', str(model), '{"pin":false}')
        model_id = record.get('model_id')
        if hosted.returncode or not model_id:
            raise RuntimeError(f'local model did not host: {hosted.stderr}')
        observations['model_id'] = model_id
        share, card = run('link', model_id, '--stdout')
        expected = uri_of(card)
        if share.returncode or not isinstance(expected, str) or not expected.startswith('btx://'):
            raise RuntimeError('ordinary stdout did not provide a share URI')
        observations['share_uri_sha256'] = hashlib.sha256(expected.encode()).hexdigest()
        observe('positional_dash', ('-',), expected)
        observe('out_dash', ('--out', '-'), expected)
        observe('explicit_stdout', ('--stdout',), expected)
        card_path = root / 'ordinary.btx'
        file_export, _ = run('link', model_id, str(card_path))
        file_preview, info = run('open', str(card_path))
        uri_matches = card_path.is_file() and uri_of(json.loads(card_path.read_text())) == expected
        checks['ordinary_card'] = (not file_export.returncode and uri_matches and not file_preview.returncode
                                   and info.get('preview_only') is True)
        observations['ordinary_card'] = dict(export_code=file_export.returncode, exact_share_uri=uri_matches,
                                             preview_code=file_preview.returncode, file_created=card_path.is_file())
    finally:
        daemon.terminate()
        observations['helper_exit'] = daemon.wait(timeout=5)
        (results / 'result.json').write_text(json.dumps({'checks': checks, 'observations': observations}, indent=2) + '\n')

for name, ok in checks.items():
    print(f'{name}: {"PASS" if ok else "FAIL"}', flush=True)
raise SystemExit(0 if len(checks) == 4 and all(checks.values()) else 1)
