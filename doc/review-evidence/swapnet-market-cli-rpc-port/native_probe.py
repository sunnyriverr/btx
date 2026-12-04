from contextlib import ExitStack
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread


class FixtureRPC(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.server.observed.append((self.path, body['method'], body['params']))
        response = json.dumps({'id': body['id'], 'result': {'node': self.server.label}, 'error': None}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(response)))
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, *args):
        pass


def run(argv, stdin=None):
    return subprocess.run(argv, input=stdin, text=True, capture_output=True, timeout=6)


base = Path(__file__).resolve().parent
binary = Path(sys.argv[1]).resolve()
assert sha256(binary.read_bytes()).hexdigest() == '3460b8a1380cf9e6cfedc85ee737f6636140115f64a1f322ee73afb123bc85db'
print(run([str(binary), '--version']).stdout.splitlines()[0], flush=True)
print('Binary SHA-256 3460b8a1380cf9e6cfedc85ee737f6636140115f64a1f322ee73afb123bc85db', flush=True)

with ExitStack() as cleanup:
    scratch = Path(cleanup.enter_context(TemporaryDirectory(prefix='market-port-')))
    for label in ('first', 'second'):
        server = cleanup.enter_context(HTTPServer(('127.0.0.1', 0), FixtureRPC))
        server.label = label
        server.observed = []
        Thread(target=server.serve_forever, daemon=True).start()
        cleanup.callback(server.shutdown)
        datadir = scratch / label
        (datadir / 'regtest').mkdir(parents=True)
        cookie = datadir / 'regtest' / '.cookie'
        cookie.write_text('fixture:dummy-status-password\n')
        cookie.chmod(0o600)

        # This retained client sends the request as a JSON string.
        expected = ('/', 'getswapreadiness', ['{}'])
        direct = run([str(binary), '-regtest=1', f'-datadir={datadir}', f'-rpcport={server.server_port}',
                      '-stdin', 'getswapreadiness'], '{}\n')
        assert direct.returncode == 0, direct.stderr
        assert json.loads(direct.stdout) == {'node': label}
        assert server.observed == [expected], server.observed
        print(f'{label}: direct native CLI reached the scripted status endpoint', flush=True)

        common = ['--cli', str(binary), '--regtest', '--datadir', str(datadir),
                  '--rpcport', str(server.server_port), 'status']
        before = run([sys.executable, str(base/'stock/btx_market.py'), *common])
        assert before.returncode == 2 and 'invalid choice' in before.stderr, before.stderr
        assert server.observed == [expected]
        print(f'{label}: stock wrapper refused the port option and made no request', flush=True)

        after = run([sys.executable, str(base/'source/contrib/swapnet/tools/btx_market.py'), *common])
        assert after.returncode == 0, after.stderr
        assert json.loads(after.stdout) == {'node': label}
        assert server.observed == [expected, expected], server.observed
        print(f'{label}: candidate wrapper returned only the selected status, exactly one request', flush=True)
