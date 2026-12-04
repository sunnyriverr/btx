"""Exercise the release generator and manifest with a disposable walletless node."""
from pathlib import Path
import hashlib
import argparse
import re
import collect_release_assets as collector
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
generator = root/profile/'generate.py'
with tempfile.TemporaryDirectory(prefix='btx-snapshot-') as tmp:
    scratch = Path(tmp).resolve()
    data = scratch/'node'
    data.mkdir()
    env = {**os.environ, 'HOME':str(scratch),'DYLD_FRAMEWORK_PATH':str(retained/'Frameworks')}
    opts = ['-regtest',f'-datadir={data}','-rpcport=54374']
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
        original_tip = rpc('getbestblockhash').stdout.strip()
        parent_hash = json.loads(rpc('getblockheader', original_tip).stdout)['previousblockhash']
        result = {'profile':profile,'rpc_binary_source':expect['source'],'binaries':expect['binary_sha256'],
                  'generator_sha256':digest(generator),'applier_sha256':digest(root/profile/'apply.py'),
                  'bundler_sha256':digest(root/'collect_release_assets.py'),'cases':{}}
        original = (root/'chainparams.release.cpp').read_text()
        def run_tool(cmd, cwd):
            p = subprocess.run(cmd,cwd=cwd,env=env,text=True,capture_output=True,timeout=25)
            assert p.returncode==0,(p.stdout+p.stderr).replace(str(scratch),'<temporary>')
            return p.stdout
        names = ['plain'] if profile=='stock' else ['plain','chain=regtest']
        for case in names:
            staging = scratch/case
            staging.mkdir()
            snap = staging/'snapshot.dat'
            target = snap.name if case=='chain=regtest' else str(snap)
            common = [sys.executable,str(generator),'--btx-cli',str(cli),'--chain','regtest',
                      *['--rpc-arg='+o for o in opts]]
            run_tool([*common,'--snapshot',target,'--snapshot-type','rollback','--rollback','1',
                      '--manifest-out','manifest.json','--json-out','report.json'],staging)
            report = json.loads((staging/'report.json').read_text())
            manifest_path = staging/'manifest.json'
            manifest = json.loads(manifest_path.read_text())
            snapshot = report['snapshot']
            assert report['chain']=='regtest' and snapshot['height']==1 and snapshot['blockhash']==parent_hash
            assert manifest['sha256']==snapshot['sha256']==digest(snap)
            assert manifest['snapshot_size_bytes']==snap.stat().st_size
            assert manifest==report['release_asset_manifest']
            chainparams = staging/'chainparams.cpp'
            chainparams.write_text(original)
            apply = [sys.executable,str(root/profile/'apply.py'),'--report','report.json',
                     '--chainparams','chainparams.cpp']
            applied = subprocess.run(apply,cwd=staging,env=env,text=True,capture_output=True,timeout=20)
            changed = chainparams.read_text()
            apply_result = dict(exit=applied.returncode)
            if profile!='candidate':
                assert applied.returncode!=0 and 'unable to locate class block for CRegTestParams' in applied.stderr
                assert changed==original
                apply_result.update(diagnostic=applied.stderr.strip(),source_unchanged=True)
            else:
                assert applied.returncode==0,applied.stderr
                run_tool([*apply,'--check'],staging)
            if profile=='candidate':
                header = changed.split('class CRegTestParams',1)[1].split('m_assumeutxo_data = {',1)[1].split('};',1)[0]
                heights = [int(h.replace("'",'')) for h in re.findall(r"\.height = ([0-9']+),",header)]
                assert heights==[1,110,299,61010]
                for field in ('blockhash','txoutset_hash'):
                    assert snapshot[field] in header
                strip_entry = re.sub(r"(?ms)^ {16}\{\n {20}// regtest assumeutxo snapshot at height 1 \(snapshot v9\)\n.*?^ {16}\},\n","",changed,count=1)
                preserved = strip_entry==original
                assert preserved==(profile=='candidate')
                apply_result.update(existing_heights=heights[1:],existing_source_preserved_exactly=preserved,repeat_check=True)
            bundle = staging/'bundle'
            bundle.mkdir()
            options = collector.parse_args(['--output-dir',str(bundle),'--snapshot',str(snap),'--snapshot-manifest',str(manifest_path)])
            entries = collector.stage_snapshot_artifacts(options,bundle)
            release = collector.build_manifest(options,entries,bundle/'btx-release-manifest.json','SHA256SUMS')
            (bundle/'btx-release-manifest.json').write_text(json.dumps(release))
            collector.write_checksum_file(bundle,'SHA256SUMS')
            assets = {x['name']:x for x in release['assets']}
            sha = digest(snap)
            assert release['snapshot_asset']=='snapshot.dat' and release['snapshot_manifest']=='snapshot.manifest.json'
            assert assets['snapshot.dat']['sha256']==sha and assets['snapshot.manifest.json']['sha256']==digest(manifest_path)
            assert (bundle/'snapshot.dat').read_bytes()==snap.read_bytes()
            assert (bundle/'snapshot.manifest.json').read_bytes()==manifest_path.read_bytes()
            assert sha+'  snapshot.dat' in (bundle/'SHA256SUMS').read_text()
            latest = staging/'latest.dat'
            run_tool([*common,'--snapshot',str(latest),'--snapshot-type','latest'],staging)
            options.snapshot = str(latest)
            rejected = staging/'rejected'
            rejected.mkdir()
            try:
                collector.stage_snapshot_artifacts(options,rejected)
            except ValueError as error:
                assert 'Snapshot manifest SHA256 mismatch' in str(error)
            else:
                raise AssertionError('Collector accepted a different native snapshot against the rollback manifest')
            assert not list(rejected.iterdir())
            result['cases'][case]=dict(base_height=snapshot['height'],base_hash=snapshot['blockhash'],sha256=sha,
                                       size=snap.stat().st_size,apply=apply_result,
                                       bundle_bytes_and_hashes_match=True,mismatched_native_pair_rejected=True)
        assert rpc('getbestblockhash').stdout.strip()==original_tip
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
