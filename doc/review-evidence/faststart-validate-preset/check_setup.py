"""Run both FastStart versions with local snapshot assets and a harmless CLI stand-in."""
import hashlib
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def run_case(script, root):
    root.mkdir()
    cli = root/'btx-cli'
    cli.write_text("#!" + sys.executable + """
import json, sys
from pathlib import Path
p=Path(__file__).parent/'calls'
args=[a for a in sys.argv[1:] if not a.startswith('-')]
with p.open('a') as f: print(args[0], file=f)
print(json.dumps({'getblockcount':0,'loadtxoutset':{},'getchainstates':{'chainstates':[{'blocks':1,'validated':True}]}}[args[0]]))
""")
    cli.chmod(0o700)
    snap=root/'source.dat'
    snap.write_bytes(b'disposable fixture snapshot')
    manifest=root/'manifest.json'
    manifest.write_text(json.dumps({'chain':'regtest','url':snap.as_uri(),'snapshot_sha256':hashlib.sha256(snap.read_bytes()).hexdigest()}))
    conf=root/'node/faststart/faststart.conf'
    results=[]
    for case,preset,source in [('service','service',['--snapshot-manifest',str(manifest)]),('missing','miner',['--snapshot-manifest',str(root/'missing')]),('missing-checksum','miner',['--snapshot-url',snap.as_uri()]),('valid','miner',['--snapshot-manifest',str(manifest)])]:
        (root/'calls').write_text('')
        if case in ('missing','missing-checksum'):
            conf.write_bytes(service)
        r=subprocess.run([sys.executable,str(script),preset,'--datadir',str(root/'node'),'--chain','regtest','--no-start-daemon','--btx-cli',str(cli),*source],text=True,capture_output=True,timeout=10,env={k:v for k,v in os.environ.items() if k in {'PATH','HOME','TMPDIR','LANG'}})
        if case=='service':
            assert r.returncode==0,r.stderr
            service=conf.read_bytes()
        results.append(dict(case=case,exit=r.returncode,unchanged=conf.read_bytes()==service,rpcs=(root/'calls').read_text().splitlines(),settings=[s for s in conf.read_text().splitlines() if s.startswith(('prune=','txindex='))]))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True, type=Path, help='Released btx-faststart.py')
    parser.add_argument('--candidate', required=True, type=Path, help='Patched btx-faststart.py')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        before = run_case(args.stock.resolve(strict=True), scratch / 'before')
        after = run_case(args.candidate.resolve(strict=True), scratch / 'after')
    assert [r['exit'] for r in before]==[0,1,1,0]==[r['exit'] for r in after]
    assert [r['unchanged'] for r in before]==[True,False,False,False]
    assert [r['unchanged'] for r in after]==[True,True,True,False]
    print(json.dumps({'before':before,'after':after},indent=2))


if __name__ == '__main__':
    main()
