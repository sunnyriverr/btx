"""Check live watch-wallet readiness against a disposable, disconnected Bitcoin Core."""
import argparse
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

parser = argparse.ArgumentParser()
parser.add_argument('swapnet_dir', type=Path)
parser.add_argument('bitcoind', type=Path)
args = parser.parse_args()
sys.path.insert(0, str(args.swapnet_dir.resolve()))
from swapnet import embedded
from swapnet.errors import SwapError
from swapnet.rpcclient import LocalRPC

expected_hash = '58f9e3b5b8cf0cecd268cc6bf02993f3244e1a93fe8d67949ced6b52c2fdd9fb'
binary = args.bitcoind.resolve()
assert hashlib.sha256(binary.read_bytes()).hexdigest() == expected_hash


def btx_callback(wallet, method, params):
    assert (wallet, method, json.loads(params)) == ('', 'listwallets', [])
    return '[]'

def rpc(host, method, **params):
    return json.loads(host.rpc('owner:cookie', True, '', method, json.dumps(params)))

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    data = base / 'bitcoin'
    data.mkdir(mode=0o700)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    url = f'http://127.0.0.1:{port}'
    cookie = data / 'regtest' / '.cookie'
    chain = LocalRPC(url, cookie_path=cookie, timeout=3)
    command = [str(binary), '-regtest', '-datadir='+str(data), '-rpcport='+str(port), '-server=1',
               '-listen=0', '-networkactive=0', '-dnsseed=0', '-fixedseeds=0', '-listenonion=0',
               '-discover=0', '-natpmp=0', '-printtoconsole=0']
    proc = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 25
        while time.monotonic() < deadline:
            try:
                assert chain('getblockchaininfo')['chain'] == 'regtest'
                break
            except SwapError:
                if proc.poll() is not None:
                    raise RuntimeError('Disposable Core exited before readiness')
                time.sleep(.1)
        else:
            raise TimeoutError('Core startup')
        assert chain('getnetworkinfo')['version'] == 320100
        chain('createwallet', 'funding')
        chain('createwallet', 'watch', True, True)
        chain('generatetodescriptor', 1, 'raw(51)')
        assert chain('getblockchaininfo')['initialblockdownload'] is False
        funding = LocalRPC(url+'/wallet/funding', cookie_path=cookie)
        watch = LocalRPC(url+'/wallet/watch', cookie_path=cookie)
        assert funding('getwalletinfo')['private_keys_enabled'] and not watch('getwalletinfo')['private_keys_enabled']
        assert funding('getbalance') == 0 and watch('getbalance') == 0
        cfg = json.dumps({'network':'11'*32, 'datadir':str(base/'btx'), 'chain':'regtest'})
        policy = dict(wallet='funding', watch_wallet='watch', rpc_url=url, cookie_path=str(cookie))
        def host_instance():
            return embedded.Host(cfg, btx_callback, lambda *args: (_ for _ in ()).throw(AssertionError('Unexpected send')))
        with patch.object(embedded, 'discover_bitcoin', return_value=chain):
            host = host_instance()
            try:
                good = rpc(host, 'setupswapbitcoin', policy=policy)['result']
                def read():
                    views = {}
                    for method in ('listswapassets', 'getswapreadiness'):
                        row, = [r for r in rpc(host, method)['result']['assets'] if r['asset'] == good['asset']]
                        views[method] = [row['ready'], row['reason']]
                    return views
                phases = {'loaded': read()}
                chain('unloadwallet', 'watch')
                assert chain('listwallets') == ['funding']
                phases['unloaded'] = read()
                assert chain('listwallets') == ['funding'] and funding('getwalletinfo')['walletname'] == 'funding'
                chain('loadwallet', 'watch')
                phases['reloaded'] = read()
            finally:
                host.close()
        assert funding('getbalance') == 0 and watch('getbalance') == 0 and not chain('getrawmempool')
        result = dict(core='32.1', binary_sha256=expected_hash, phases=phases,
                      funding_wallet_remained_loaded=True, status_did_not_load_wallet=True,
                      zero_balances=True, empty_mempool=True)
        chain('stop')
        assert proc.wait(timeout=15) == 0
        print(json.dumps(result, sort_keys=True), flush=True)
        for name, views in phases.items():
            for ready, reason in views.values():
                assert ready is (name != 'unloaded'), (name, views)
                assert reason == ('WATCH_WALLET' if name == 'unloaded' else None)
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=15)
