"""Run a local wallet setup check against a disposable, disconnected Bitcoin Core."""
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
parser.add_argument('revision', choices=['stock', 'candidate'])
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
                def warnings():
                    return rpc(host, 'getswapwalletinfo')['result']['startup_errors']
                initial = warnings()
                assert initial == {'bitcoin_auto':'WALLET_SELECTION'}
                bad = rpc(host, 'setupswapbitcoin', policy=dict(policy, wallet='missing'))['error']['code']
                assert bad == 'WALLET_SELECTION' and warnings() == initial
                good = rpc(host, 'setupswapbitcoin', policy=policy)['result']
                assert good['ready'] and good['asset'].startswith('btc:0f9188')
                after = warnings()
                assert after == (initial if args.revision == 'stock' else {})
            finally:
                host.close()
            host = host_instance()
            try:
                reopened = warnings()
                assert reopened == {} and host.drivers[good['asset']].watch.url == url+'/wallet/watch'
                assert host.drivers[good['asset']].wallet.url == url+'/wallet/funding'
            finally:
                host.close()
        assert funding('getbalance') == 0 and watch('getbalance') == 0 and not chain('getrawmempool')
        result=dict(revision=args.revision, bitcoin_core='32.1.0', binary_sha256=expected_hash, chain='regtest',
                    startup_errors=initial, refused_selection=bad, explicit_setup=good, errors_after_setup=after,
                    errors_after_reopen=reopened, both_wallet_balances_zero=True, mempool_empty=True)
        chain('stop')
        assert proc.wait(timeout=15) == 0
        print(json.dumps(result, sort_keys=True))
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=15)
