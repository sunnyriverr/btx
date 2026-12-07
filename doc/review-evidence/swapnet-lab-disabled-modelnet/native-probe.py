import json
import runpy
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

source, daemon, cli = map(Path, sys.argv[1:])
lab = runpy.run_path(str(source / 'contrib/swapnet/qualification/lab.py'))
print('Harness source:', source.name)
supports = lab.get('supports_modelnet')
options = {'modelnet': supports(daemon)} if supports else {}
ports = []
with socket.socket() as rpc, socket.socket() as p2p, socket.socket() as peer:
    for sock in (rpc, p2p, peer):
        sock.bind(('127.0.0.1', 0))
        ports.append(sock.getsockname()[1])
rpc_port, p2p_port, peer_port = ports

def probe(kind, argv, datadir, scratch):
    assert '-regtest' in argv and '-bind=127.0.0.1' in argv
    assert '-rpcbind=127.0.0.1' in argv and '-daemon' in argv
    output = scratch / f'{kind}.log'
    print(f'{kind}: regtest, no funding; ModelNet option present:', '-modelnet=0' in argv)
    argv = [item for item in argv if item != '-daemon'] + ['-printtoconsole=1']
    cli_args = [str(cli), '-regtest', f'-rpcport={rpc_port}', f'-datadir={datadir}', '-rpcclienttimeout=2']
    with output.open('w') as trace:
        proc = subprocess.Popen(argv, stdout=trace, stderr=subprocess.STDOUT, cwd=scratch)
        try:
            deadline = time.monotonic() + 22
            while proc.poll() is None and time.monotonic() < deadline:
                info = subprocess.run([*cli_args, 'getblockchaininfo'], capture_output=True, text=True, timeout=4)
                if info.returncode == 0:
                    status = json.loads(info.stdout)
                    assert status['chain'] == 'regtest' and status['blocks'] == 0
                    if kind == 'start':
                        subprocess.run([*cli_args, 'createwallet', 'w', 'true', 'true'], check=True,
                                       capture_output=True, text=True, timeout=5)
                    else:
                        wallet = subprocess.run([*cli_args, 'listwallets'], check=True, capture_output=True, text=True, timeout=5)
                        assert json.loads(wallet.stdout) == ['w']
                    subprocess.run([*cli_args, 'stop'], check=True, capture_output=True, text=True, timeout=4)
                    assert proc.wait(timeout=15) == 0
                    print(f'{kind}: regtest RPC ready, height 0, clean shutdown')
                    return True
                time.sleep(0.2)
            lines = output.read_text().splitlines()
            print(f'{kind}: exit={proc.poll()}; {lines[0] if lines else "no daemon diagnostic"}')
            return False
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=5)

with tempfile.TemporaryDirectory(prefix='btx-lab-option-') as temp:
    scratch = Path(temp)
    datadir = scratch / 'a'
    datadir.mkdir()
    p = dict(a_rpc=rpc_port, a_p2p=p2p_port, b_rpc=peer_port, b_p2p=peer_port, x_rpc=peer_port)
    lab['lab_config'].__globals__['ports'] = lambda _: p
    cfg = lab['lab_config']('btc', scratch, daemon, '11'*32, '22'*32,
                            {'btc': {'address':'x', 'wallet':'miner'}, 'btx': {'address':'x', 'wallet':'w'}},
                            {}, 0, **options)
    saved = json.loads(json.dumps(cfg))['restart']['a']
    start = lab['btxd_argv'](daemon, datadir, rpc_port, p2p_port, peer_port, **options)
    outcomes = (probe('start', start, datadir, scratch), probe('restart', saved, datadir, scratch))
    assert all(outcomes), f'Native start and restart outcomes: {outcomes}'
