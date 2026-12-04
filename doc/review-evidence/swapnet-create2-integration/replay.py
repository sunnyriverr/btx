"""Run from a Python environment with the SwapNet test extras installed."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
stock, attestation, schemas = map(lambda p: Path(p).resolve(), sys.argv[1:])
here = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    for name in ('contrib/swapnet', 'doc/swapnet'):
        shutil.copytree(stock/name, root/'stock'/name, ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','.venv'))
    combined = root/'candidate'
    shutil.copytree(root/'stock', combined)
    for source, paths in (
        (attestation, ('contrib/swapnet/swapnet/deployment_attestation.py',
                       'contrib/swapnet/tests/test_deployment_attestation.py')),
        (schemas, ('doc/swapnet/rpc-catalog.json', 'doc/swapnet/schemas/asset_policy.schema.json',
                   'doc/swapnet/schemas/local_request.schema.json', 'doc/swapnet/schemas/jsonrpc_request.schema.json',
                   'contrib/swapnet/tests/test_evm_manifest_request_schema.py'))):
        for path in paths:
            shutil.copyfile(source/path, combined/path)
    env = dict(os.environ, PYTHONPATH=str(combined/'contrib/swapnet'))
    subprocess.run([sys.executable, here/'roundtrip.py'], cwd=combined, env=env, check=True)
    subprocess.run([sys.executable, '-m', 'pytest', '-q', 'tests/test_deployment_attestation.py',
                    'tests/test_evm_manifest_request_schema.py'], cwd=combined/'contrib/swapnet', env=env, check=True)
