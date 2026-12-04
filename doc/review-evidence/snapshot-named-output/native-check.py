"""Exercise the release generator and manifest with a disposable walletless node."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parent
retained = root.parent / 'mempool-datacarrier-restart-policy'
fixture = root.parents[1] / 'session-1/daily-value-1201/joint/input.dat'
expect = json.loads((retained/'BINARY-INPUTS.json').read_text())
profile = sys.argv[1]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

for bin_name, checksum in expect['binary_sha256'].items():
    assert digest(retained/'bin'/bin_name) == checksum
assert digest(fixture) == 'a81f9d9026f6656831367b3c85c1742fee1e4c4ce3b87157e428b4841f09f437'
cli = retained/'bin/btx-cli'
daemon = retained/'bin/btxd'
generator = root/profile/'contrib/devtools/generate_assumeutxo.py'
with tempfile.TemporaryDirectory(prefix='btx-snapshot-') as tmp:
    scratch = Path(tmp).resolve()
    data = scratch/'node'
    data.mkdir()
    env = {**os.environ, 'HOME':str(scratch),'DYLD_FRAMEWORK_PATH':str(retained/'Frameworks')}
    opts = ['-regtest',f'-datadir={data}','-rpcport=54373']
    args = ['-listen=0','-networkactive=0','-dnsseed=0','-fixedseeds=0','-listenonion=0','-discover=0',
            '-natpmp=0','-swapnet=0','-modelnet=0','-autoupdate=0','-softwareexpiry=0','-disablewallet=1',
            f'-loadblock={fixture}','-regtestmatmulrequireproductpayload=0','-regtestmatmulbindingheight=2147483647',
            '-regtestmatmulproductdigestheight=2147483647','-regtestmatmulv4height=2147483647','-rpcbind=127.0.0.1']
    with (scratch/'startup.log').open('w') as log:
        node = subprocess.Popen([daemon,*opts,*args],stdout=log,stderr=log,env=env)
    def rpc(*argv):
        return subprocess.run([cli,*opts,*argv],capture_output=True,text=True,timeout=5,env=env)
    try:
        for _ in range(140):
            if node.poll() is not None:
                raise RuntimeError((scratch/'startup.log').read_text()[-2600:].replace(str(scratch),'<temporary>'))
            if rpc('getblockcount').stdout.strip() == '2':
                break
            time.sleep(.2)
        else:
            raise RuntimeError('Did not reach height two: '+(scratch/'startup.log').read_text()[-1800:].replace(str(scratch),'<temporary>'))
        assert json.loads(rpc('getnetworkinfo').stdout)['networkactive'] is False
        result = {'rpc_binary_source':expect['source'],'binaries':expect['binary_sha256'],
                  'source_sha256':digest(generator),'tip':rpc('getbestblockhash').stdout.strip(),'cases':{}}
        original_tip = result['tip']
        parent_hash = json.loads(rpc('getblockheader', original_tip).stdout)['previousblockhash']
        for case in ('plain-latest', 'chain=regtest', 'plain-rollback'):
            staging = scratch/case
            staging.mkdir()
            path = staging/'snapshot.dat'
            rollback = case == 'plain-rollback'
            mode = ['--snapshot-type', 'rollback', '--rollback', '1'] if rollback else ['--snapshot-type', 'latest']
            p = subprocess.run([sys.executable,str(generator),'--btx-cli',str(cli),'--chain','regtest',
                                '--snapshot',path.name,*mode,
                                '--manifest-out','manifest.json','--json-out','report.json',
                                *['--rpc-arg='+o for o in opts]],cwd=staging,env=env,text=True,
                               capture_output=True,timeout=25)
            record = {'exit':p.returncode, 'snapshot':path.is_file()}
            if case=='chain=regtest' and profile=='stock':
                assert p.returncode!=0 and 'Unknown named parameter' in p.stderr, p.stderr.replace(str(scratch),'<temporary>')
                assert not path.exists() and not (staging/'report.json').exists()
                record['diagnostic']='Unknown named parameter from btx-cli'
            else:
                assert p.returncode==0,p.stderr.replace(str(scratch),'<temporary>')
                report = json.loads((staging/'report.json').read_text())
                manifest = json.loads((staging/'manifest.json').read_text())
                assert report==json.loads(p.stdout) and manifest==report['release_asset_manifest']
                assert report['snapshot']['path']==str(path) and report['snapshot']['sha256']==manifest['sha256']==digest(path)
                assert manifest['snapshot_size_bytes']==path.stat().st_size
                assert manifest['height']==(1 if rollback else 2)
                assert manifest['blockhash']==(parent_hash if rollback else original_tip)
                record.update(sha256=digest(path),size=path.stat().st_size,height=manifest['height'],manifest_match=True)
            result['cases'][case]=record
        if profile=='candidate':
            assert result['cases']['plain-latest']['sha256']==result['cases']['chain=regtest']['sha256']
        for _ in range(40):
            if rpc('getbestblockhash').stdout.strip()==original_tip:
                break
            time.sleep(.1)
        else:
            raise AssertionError('Rollback control did not restore the original tip')
        result['tip_restored']=True
    finally:
        if node.poll() is None:
            try:
                rpc('stop')
                node.wait(timeout=12)
            except (OSError, subprocess.TimeoutExpired):
                node.terminate()
                node.wait(timeout=5)
print(json.dumps(result,indent=2))
(root/(profile+'-native.json')).write_text(json.dumps(result,indent=2)+'\n')
