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


