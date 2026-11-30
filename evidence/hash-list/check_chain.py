"""Exercise the two actual scripts in sequence on synthetic block records and loopback RPC."""
import contextlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

source = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location('records', source / 'test_linearize_data.py')
records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(records)
hashes, blocks = zip(*(records.record(i) for i in (1, 2)))
data = b''.join(blocks)

class RPC(BaseHTTPRequestHandler):
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        assert [(r['method'], r['params']) for r in req] == [('getblockhash',[0]),('getblockhash',[1])]
        resp = [{'id':r['id'], 'error':None, 'result':hashes[r['params'][0]]} for r in req]
        if self.server.mode == 'short':
            resp.pop()
        if self.server.mode == 'reverse':
            resp.reverse()
        if self.server.mode == 'duplicate':
            resp[1]['id'] = 0
        if self.server.mode == 'error':
            resp[1]['error'] = {'code':-8, 'message':'Height unavailable'}
        body = json.dumps(resp).encode()
        self.send_response(200)
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

with tempfile.TemporaryDirectory() as td, HTTPServer(('127.0.0.1',0), RPC) as server:
    root = Path(td)
    (root/'blk00000.dat').write_bytes(data)
    (root/'export.cfg').write_text(
        f'host=127.0.0.1\nport={server.server_port}\nrpcuser=dummy\nrpcpassword=dummy\nmin_height=0\nmax_height=1\n'
        f'genesis={hashes[0]}\nnetmagic=fabfb5da\nblock_header_sz=80\ninput={root}\nhashlist=hashes\noutput_file=bootstrap.dat\n')
    thread = threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    for mode in ['short','healthy','reverse','duplicate','error','refused']:
        if mode == 'refused':
            server.shutdown()
            thread.join()
            server.server_close()
        server.mode = mode
        with contextlib.suppress(FileNotFoundError):
            (root/'bootstrap.dat').unlink()
        with (root/'hashes').open('w') as output:
            run = subprocess.run([sys.executable,source/'linearize-hashes.py','export.cfg'],cwd=root,stdout=output,stderr=subprocess.PIPE,text=True,timeout=5)
        consume = None
        if run.returncode == 0:
            consume = subprocess.run([sys.executable,source/'linearize-data.py','export.cfg'],cwd=root,capture_output=True,text=True,timeout=5)
        result = root/'bootstrap.dat'
        print(json.dumps(dict(mode=mode,producer=run.returncode,stderr=run.stderr,hashes=(root/'hashes').read_text().splitlines(),consumer=None if consume is None else consume.returncode,bytes=result.stat().st_size if result.exists() else None,correct=result.exists() and result.read_bytes()==data)))
