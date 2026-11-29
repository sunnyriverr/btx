#!/usr/bin/env python3
"""Run the packaged BTX SwapNet export and tagged offline restore in disposable regtest."""
import argparse
import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import pty
import re
import secrets
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import termios
import time

GENESIS = '521ad0951ed299e9c56aeb7db8188972772067560351b8e55adf71dbed532360'
WALLET = 'recovery-drill'


class DrillError(Exception):
    pass


def require(ok, description):
    if not ok:
        raise DrillError(description)


def report(step, **results):
    print(json.dumps({'step': step, **results}, sort_keys=True), flush=True)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


class Node:
    def __init__(self, bindir, root, swapnet, env):
        self.datadir = root
        self.regtest = root / 'regtest'
        self.binary = bindir / 'btxd'
        self.cli = bindir / 'btx-cli'
        self.swapnet = swapnet
        self.env = env
        self.process = None
        root.mkdir(exist_ok=True, mode=0o700)
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0))
            self.port = s.getsockname()[1]
        # The documented frontend takes a datadir and reads its regtest RPC port.
        (root / 'btx.conf').write_text(f'[regtest]\nrpcport={self.port}\n')

    def rpc(self, method, *params, wallet=False):
        auth = base64.b64encode((self.regtest / '.cookie').read_bytes().strip()).decode()
        conn = http.client.HTTPConnection('127.0.0.1', self.port, timeout=25)
        try:
            conn.request('POST', '/wallet/' + WALLET if wallet else '/',
                         body=json.dumps({'jsonrpc': '1.0', 'id': 1, 'method': method, 'params': params}),
                         headers={'Authorization': 'Basic ' + auth, 'Content-Type': 'application/json'})
            response = conn.getresponse()
            raw = response.read()
            if not raw or response.status in (401, 403):
                raise DrillError(f'{method} HTTP {response.status}')
            reply = json.loads(raw)
        finally:
            conn.close()
        if reply.get('error'):
            error = reply['error']
            # Record only stable application error tokens, never request material.
            tokens = re.findall(r'\b[A-Z][A-Z_]{3,40}\b', str(error.get('message', '')))
            raise DrillError(f'{method} RPC {error.get("code")} {",".join(tokens[:4])}')
        return reply['result']

    def __enter__(self):
        flags = ['-regtest', f'-datadir={self.datadir}', f'-rpcport={self.port}',
                 '-rpcbind=127.0.0.1', '-networkactive=0', '-connect=0', '-listen=0',
                 '-dnsseed=0', '-discover=0', '-autoupdate=0', '-par=1', '-dbcache=16',
                 f'-swapnet={int(self.swapnet)}']
        help_result = subprocess.run([self.binary, '-help'], env=self.env, capture_output=True, timeout=20)
        require(help_result.returncode == 0, 'packaged daemon help failed')
        if b'\n  -modelnet' in help_result.stdout:
            flags.extend(['-modelnet=0', '-modelbind=off'])
        if self.swapnet:
            flags.append('-swapnetwallet=' + WALLET)
        launch = self.datadir / 'private-launch.log'
        with launch.open('w') as log:
            self.process = subprocess.Popen([self.binary, *flags], stdout=log, stderr=log, cwd=self.datadir, env=self.env)
        try:
            deadline = time.monotonic() + 75
            while time.monotonic() < deadline:
                if self.process.poll() is not None:
                    lines = launch.read_text(errors='replace').splitlines()
                    clues = [line[:230] for line in lines if 'Error:' in line or 'error while loading' in line]
                    raise DrillError(f'daemon exited {self.process.returncode} on startup: ' +
                                     (clues[-1] if clues else 'no explicit startup error'))
                try:
                    chain = self.rpc('getblockchaininfo')
                except (OSError, DrillError, ValueError, http.client.HTTPException):
                    time.sleep(.3)
                    continue
                require(chain.get('chain') == 'regtest', 'wrong chain')
                require(self.rpc('getnetworkinfo')['networkactive'] is False, 'peer networking active')
                smoke = subprocess.run([self.cli, '-regtest', f'-datadir={self.datadir}', f'-rpcport={self.port}',
                                        'getblockhash', '0'], env=self.env, capture_output=True, timeout=15)
                require(smoke.returncode == 0 and smoke.stdout.decode().strip() == GENESIS,
                        'packaged CLI genesis verification failed')
                return self
            raise DrillError('node RPC startup deadline')
        except BaseException:
            self.force_stop()
            raise

    def force_stop(self):
        if self.process is None or self.process.poll() is not None:
            return
        self.process.terminate()
        try:
            self.process.wait(timeout=12)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)

    def __exit__(self, kind, value, trace):
        try:
            self.rpc('stop')
            require(self.process.wait(timeout=30) == 0, 'unclean node exit')
        finally:
            self.force_stop()


def signed_identity(node):
    invite = node.rpc('createswapinvite', {'endpoints': ['drill.example:29447'], 'ttl': 600})
    require(invite['connection_started'] is False and invite['spending_authority'] is False,
            'unexpected invitation authority')
    inspected = node.rpc('inspectswapinvite', {'uri': invite['uri']})
    require(inspected['signature_verified'] is True and inspected['connection_started'] is False,
            'invite verification failed')
    info = node.rpc('getswapwalletinfo')
    provider = invite['envelope']['body']['provider']
    require(info['wallet_loaded'] is True and info['native_wallet'] == WALLET
            and provider and info['identity'] == provider, 'native wallet or identity mismatch')
    return provider


def interactive_export(node, tool, python, passphrase):
    # getpass takes two hidden terminal inputs; the stock frontend passes the
    # request to the packaged CLI over stdin. Keep terminal output private.
    master, slave = pty.openpty()
    child = None
    try:
        child = subprocess.Popen([python, str(tool), 'recovery-export', '--cli', str(node.cli),
                                  '--datadir', str(node.datadir), '--regtest'],
                                 stdin=slave, stderr=slave, stdout=subprocess.PIPE,
                                 start_new_session=True, env=node.env)
        for prompt in (b'Independent recovery passphrase: ', b'Confirm passphrase: '):
            deadline = time.monotonic() + 12
            received = b''
            while prompt not in received:
                require(child.poll() is None, 'documented export exited before prompting')
                remaining = deadline - time.monotonic()
                require(remaining > 0, 'documented export prompt deadline')
                if select.select([master], [], [], min(.5, remaining))[0]:
                    received += os.read(master, 2048)
                    require(len(received) <= 8192, 'unexpected export terminal output')
            require(not termios.tcgetattr(slave)[3] & termios.ECHO, 'export terminal echo was enabled')
            os.write(master, passphrase.encode() + b'\n')
        output, _ = child.communicate(timeout=65)
        if child.returncode:
            diagnostics = b''
            while len(diagnostics) < 8192 and select.select([master], [], [], 0)[0]:
                diagnostics += os.read(master, 2048)
            tokens = re.findall(rb'\b[A-Z][A-Z_]{3,40}\b', diagnostics)
            raise DrillError(f'documented export failed {child.returncode}: ' +
                             ','.join(t.decode() for t in tokens[:4]))
        return json.loads(output)
    finally:
        if child is not None and child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        os.close(slave)
        os.close(master)


def run(args, root):
    bindir = args.archive_root.resolve() / 'bin'
    tool = args.source_root.resolve() / 'contrib/swapnet/tools/restore_recovery.py'
    require(tool.is_file() and all((bindir / name).is_file() for name in ('btxd', 'btx-cli')), 'fixture input absent')
    home = root / 'home'
    home.mkdir(mode=0o700)
    env = dict(os.environ, HOME=str(home), PYTHONDONTWRITEBYTECODE='1')
    for name in ('PYTHONPATH', 'PYTHONHOME', 'LD_PRELOAD'):
        env.pop(name, None)
    deps = subprocess.run([args.host_tool_python, '-c', 'import cryptography'], env=env, capture_output=True, timeout=10)
    require(deps.returncode == 0, 'offline tool interpreter has no cryptography')
    report('prerequisites', daemon_sha256=digest(bindir / 'btxd'), cli_sha256=digest(bindir / 'btx-cli'),
           restore_tool_sha256=digest(tool))
    old, new = root / 'old', root / 'new'
    old_swap, new_swap = (path / 'regtest/swapnet' for path in (old, new))
    backups = root / 'backups'
    backups.mkdir(mode=0o700)
    wallet_backup, snr = backups / 'native.dat', backups / 'swapnet.snr'
    passphrase = secrets.token_urlsafe(40)
    with Node(bindir, old, True, env) as node:
        node.rpc('createwallet', WALLET)
        require(node.rpc('getswapmode')['mode'] == 'taker', 'unexpected initial participation mode')
        provider = signed_identity(node)
        node.rpc('setswapmode', {'mode': 'observe'})
        require(node.rpc('getswapmode')['mode'] == 'observe', 'initial mode was not saved')
        require(node.rpc('getswaphealth')['database_schema'] == 3, 'unexpected state schema')
        node.rpc('backupwallet', str(wallet_backup), wallet=True)
        require(wallet_backup.is_file() and wallet_backup.stat().st_size > 0, 'native wallet backup absent')
        exported = interactive_export(node, tool.with_name('btx_market.py'), args.host_tool_python, passphrase)
        require(exported.get('encrypted') is True and exported.get('native_wallet_backup_also_required') is True
                and exported.get('secrets_in_rpc_result') is False, 'unexpected export contract')
        path = Path(exported['path'])
        require(path.parent.resolve() == old_swap / 'backups' and path.is_file() and not path.is_symlink(),
                'unexpected exported bundle path')
        shutil.copyfile(path, snr)
        require(digest(snr) == exported['sha256'], 'bundle digest mismatch')
        envelope = json.loads(snr.read_bytes())
        require(set(envelope) == {'version','salt','nonce','ciphertext'} and envelope['version'] == 2
                and len(base64.b64decode(envelope['ciphertext'], validate=True)) > 16, 'invalid encrypted envelope')
    old_files = {name: digest(old_swap / name) for name in ('state.sqlite', 'foreign-vault.json', 'vault.key')}
    saved_wallet = digest(wallet_backup)
    report('export', documented_cli_export=True, two_hidden_prompts=True, encrypted_v2=True,
           bundle_digest_verified=True, node_stopped_cleanly=True,
           independent_wallet_backup=True, original_signed_invite_verified=True)
    with Node(bindir, new, False, env) as node:
        require(node.rpc('listwallets') == [], 'destination already has a wallet')
        require(node.rpc('restorewallet', WALLET, str(wallet_backup), True)['name'] == WALLET,
                'independent native wallet restore failed')
    require(not new_swap.exists() or (new_swap.is_dir() and not any(new_swap.iterdir())), 'destination not empty')
    cmd = [args.host_tool_python, str(tool), '--bundle', str(snr), '--destination', str(new_swap),
           '--genesis', GENESIS, '--confirm-node-stopped']
    refused = subprocess.run(cmd, input=secrets.token_urlsafe(40)+'\n', env=env, capture_output=True, text=True, timeout=60)
    require(refused.returncode != 0 and 'BACKUP_AUTHENTICATION' in refused.stderr
            and (not new_swap.exists() or not any(new_swap.iterdir())), 'wrong passphrase control failed')
    restored = subprocess.run(cmd, input=passphrase+'\n', env=env, capture_output=True, text=True, timeout=60)
    if restored.returncode != 0:
        codes = re.findall(r'"code"\s*:\s*"([A-Z_]+)"', restored.stderr)
        missing = re.findall(r"No module named '([A-Za-z0-9_.]+)'", restored.stderr)
        raise DrillError('stock offline restore failed (' + ','.join(codes + missing) + ')')
    info = json.loads(restored.stdout)
    require(info['restored'] is True and info['network'] == GENESIS and info['native_wallet_backup_also_required'] is True,
            'restore result mismatch')
    require(all(digest(new_swap/name) == old_files[name] for name in ('foreign-vault.json', 'vault.key')),
            'restored vault or wrapping key differs')
    report('offline_restore', wrong_passphrase_refused_before_write=True, stock_tool_succeeded=True,
           vault_and_wrapping_key_preserved=True, native_wallet_restored_separately=True)
    with Node(bindir, new, True, env) as node:
        require(node.rpc('getswapmode')['mode'] == 'observe', 'reopened journal mode differs')
        require(node.rpc('getswapwalletinfo')['identity'] == provider, 'stored identity differs before signing')
        require(signed_identity(node) == provider, 'restored identity failed signature control')
        require(node.rpc('getpeerinfo') == [] and node.rpc('getblockcount') == 0, 'chain isolation changed')
        require(node.rpc('listswaps')['swaps'] == [], 'unexpected funded activity')
    require(all(digest(old_swap/name) == value for name,value in old_files.items())
            and digest(snr) == digest(path) == exported['sha256'] and digest(wallet_backup) == saved_wallet,
            'source data or backup changed')
    report('complete', result='pass', mode_restored='observe', same_identity_signed_and_verified=True,
           source_and_backups_unchanged=True, block_height=0, swaps=0, peers=0, clean_shutdown=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive-root', required=True, type=Path)
    parser.add_argument('--source-root', required=True, type=Path)
    parser.add_argument('--host-tool-python', default=sys.executable)
    parser.add_argument('--scratch-root', type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        with tempfile.TemporaryDirectory(prefix='btx-drill-', dir=args.scratch_root) as temp:
            run(args, Path(temp).resolve())
    except Exception as exc:
        detail = str(exc) if isinstance(exc, DrillError) else type(exc).__name__
        report('failure', result='fail', reason=detail)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
