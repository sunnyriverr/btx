import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
from node_fixture import Node, WALLET

def standard(path):
    return subprocess.check_output(['sha256sum', str(path)], text=True).split()[0]

with tempfile.TemporaryDirectory() as scratch:
    root = Path(scratch)
    with Node(Path(os.environ['GITHUB_WORKSPACE'])/'gui-pilot-runtime/qtbuild/bin', root/'data', False, os.environ.copy()) as node:
        wp = secrets.token_hex(24)
        ap = secrets.token_hex(24)
        node.rpc('createwallet', WALLET, False, False, wp)
        src = root/'original.btx'
        result = node.rpc('backupwalletbundlearchive', str(src), ap, wp, False, wallet=True)
        copy = root/'copy.btx'
        shutil.copyfile(src, copy)
        damaged = root/'changed.btx'
        shutil.copyfile(copy, damaged)
        with damaged.open('r+b') as f:
            f.seek(-1, 2)
            x = f.read(1)[0]
            f.seek(-1, 2)
            f.write(bytes([x ^ 1]))
        orig_hash = standard(src)
        copied_hash = standard(copy)
        changed_hash = standard(damaged)
        legacy = hashlib.sha256(bytes.fromhex(orig_hash)).digest()[::-1].hex()
        assert orig_hash == copied_hash and changed_hash != orig_hash
        # Use the unchanged independent copy for a normal restore.
        node.rpc('unloadwallet', WALLET)
        restored = node.rpc('restorewalletbundlearchive', 'restored', str(copy), ap)
        assert 'restored' in node.rpc('listwallets')
        assert result['archive_sha256'] == orig_hash != legacy
        assert result['wallet_encrypted'] is True
        print(json.dumps({'rpc':result['archive_sha256'],'sha256sum':orig_hash,'copy':copied_hash,'one_byte_changed':changed_hash,'legacy_display':legacy,'encrypted':result['wallet_encrypted'],'restored_untouched_copy':True,'size':src.stat().st_size,'version':node.rpc('getnetworkinfo')['subversion']}),flush=True)
