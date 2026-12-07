from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile

root=Path(__file__).resolve().parent
label=sys.argv[1]
assert label in {'stock','candidate'}
default_binaries=root.parent/'release-follow-through-1206/exact-node-acceptance/verified-input'
saved=Path(os.environ.get('ATLAS_FIXTURE_NATIVE_INPUT',default_binaries)).resolve()
identity=json.loads((saved/'BINARY-INPUTS.json').read_text())
assert identity['source']=='6cec29758fc9388515a1fa90d6c9cd4992d5aae9'
for folder, hashes in [('bin',identity['binary_sha256']),('lib',identity['dependency_sha256'])]:
    for name, expected in hashes.items():
        assert hashlib.sha256((saved/folder/name).read_bytes()).hexdigest()==expected,name
with tempfile.TemporaryDirectory(prefix=f'fixture-{label}-',dir=root) as temp:
    tmp=Path(temp)
    cli=tmp/'fixture-cli'
    cli.write_text(f'#!{sys.executable}\n'+(root/'cli-probe.py').read_text())
    cli.chmod(0o700)
    daemon=tmp/'fixture-daemon'
    daemon.write_text(f'#!{sys.executable}\n'
        'import os, sys\n'
        'real = os.environ["ATLAS_FIXTURE_REAL_DAEMON"]\n'
        'args = sys.argv[1:]\n'
        'assert "-chain=regtest" in args\n'
        'if "-help" not in args: args.append("-swapnet=0")\n'
        'os.execv(real, [real, *args])\n')
    daemon.chmod(0o700)
    trace=tmp/'trace'
    output=tmp/'report.json'
    env=dict(os.environ,TMPDIR=str(tmp),DYLD_LIBRARY_PATH=str(saved/'lib'),
             ATLAS_FIXTURE_REAL_CLI=str(saved/'bin/btx-cli'),ATLAS_FIXTURE_REAL_DAEMON=str(saved/'bin/btxd'),
             ATLAS_FIXTURE_TRACE=str(trace))
    cmd=[sys.executable,str(root/label/'qualify_regtest.py'),
         '--btxd',str(daemon),'--cli',str(cli),'--repo',str(root/'repo'),
         '--out',str(output),'--accept-disposable-regtest']
    process=subprocess.run(cmd,env=env,cwd=tmp,capture_output=True,text=True,timeout=40)
    report=json.loads(output.read_text())
    events=[json.loads(line) for line in trace.read_text().splitlines()] if trace.exists() else []
    print('Harness:', label)
    print('Producer source:', identity['source'])
    print('Both native fixture legs disable SwapNet and intentionally stop before mining.')
    print('Launcher code:', process.returncode)
    print('Qualification status:', report['status'])
    print('Checks:', report['checks'])
    error_text = str(report.get('error',''))
    if "exit status 79" in error_text:
        print('First failure: Intentional fixture stop at getnewaddress (exit 79).')
    else:
        print('First failure:', error_text.splitlines()[0])
    print('Successful native reads / clean stop:', json.dumps(events, indent=2))
    assert process.returncode!=0 and report['status']=='FAIL'
    if label=='stock':
        assert 'Invalid parameter -modelnet=0' in report['error']
        assert events==[]
    else:
        assert report['checks']==['chain is regtest','getwalletinfo returns an object']
        assert any(e['method']=='getblockchaininfo' and e['chain']=='regtest' and e['height']==0 for e in events)
        assert any(e['method']=='getwalletinfo' and e['wallet_is_disposable'] for e in events)
        assert events[-1]=={'method':'stop','success':True}
        assert 'exit status 79' in report['error']
    assert not list(tmp.glob('atlas-regtest-*')), 'qualification did not remove its temporary datadir'
print('Owned scratch directory removed.')
