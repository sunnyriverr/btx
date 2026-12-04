"""Exercise the mining backup caller and restore its disposable backup."""
from pathlib import Path
import hashlib
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time

root = Path(__file__).resolve().parent
retained = root.parent/'mempool-datacarrier-restart-policy'
receipt = json.loads((retained/'BINARY-INPUTS.json').read_text())
profile = sys.argv[1]
backup = root/profile/'contrib/mining/backup-wallet.sh'
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for binary, expected in receipt['binary_sha256'].items():
    assert digest(retained/'bin'/binary)==expected

with tempfile.TemporaryDirectory(prefix='btx-backup-daily-') as td:
    temp = Path(td).resolve()
    data = temp/'node-data'
    node_cwd = temp/'daemon-working'
    data.mkdir()
    node_cwd.mkdir()
    env = {'HOME':str(temp),'PATH':'/usr/bin:/bin','LC_ALL':'C',
           'DYLD_FRAMEWORK_PATH':str(retained/'Frameworks')}
    cli = retained/'bin/btx-cli'
    opts = ['-regtest',f'-datadir={data}','-rpcport=54375']
    flags = ['-listen=0','-networkactive=0','-dnsseed=0','-fixedseeds=0','-listenonion=0',
             '-discover=0','-natpmp=0','-rpcbind=127.0.0.1','-rpcallowip=127.0.0.1',
             '-swapnet=0','-modelnet=0','-autoupdate=0','-softwareexpiry=0','-keypool=3']
    with (temp/'startup.log').open('w') as log:
        daemon = subprocess.Popen([retained/'bin/btxd',*opts,*flags],cwd=node_cwd,env=env,stdout=log,stderr=log)
    def call(*args,wallet=None,check=True):
        prefix = [f'-rpcwallet={wallet}'] if wallet else []
        return subprocess.run([cli,*opts,*prefix,*args],env=env,text=True,capture_output=True,timeout=15,check=check)
    def rpc(*args,wallet=None):
        return json.loads(call(*args,wallet=wallet).stdout)
    def sanitize(stderr):
        return [(line.replace(str(temp),'<temporary>')) for line in stderr.splitlines()][-3:]
    driver = temp/'isolated-btx-cli'
    # The wrapper supplies its own wallet argument. Force the network, port and datadir here.
    driver.write_text('#!/bin/sh\nexec '+shlex.join([str(cli),*opts])+' "$@"\n')
    driver.chmod(0o700)
    try:
        for _ in range(100):
            if daemon.poll() is not None:
                raise RuntimeError(sanitize((temp/'startup.log').read_text()))
            if call('getblockcount',check=False).returncode==0:
                break
            time.sleep(.2)
        else:
            raise RuntimeError('Disposable RPC did not start')
        assert not rpc('getnetworkinfo')['networkactive']
        assert rpc('getblockchaininfo')['blocks']==0
        rpc('createwallet','miner')
        original = rpc('listdescriptors','false',wallet='miner')['descriptors']
        assert original
        records = {}
        for variant in ('relative','absolute'):
            for fmt in ('bundle','legacy'):
                label = f'{variant}-{fmt}'
                caller = temp/label
                caller.mkdir()
                out = caller/'save here'
                destination = out.name if variant=='relative' else str(out)
                proc = subprocess.run(['/bin/bash',str(backup),'--wallet=miner',f'--cli={driver}',
                                       f'--backup-dir={destination}',f'--format={fmt}'],cwd=caller,env=env,
                                      text=True,capture_output=True,timeout=25)
                record = dict(exit=proc.returncode,error=sanitize(proc.stderr))
                if proc.returncode:
                    assert profile=='stock' and variant=='relative'
                    assert not list(out.glob('*.sqlite.bak')) and not list(out.glob('*.bundle'))
                    record['recoverable_artifact_at_destination']=False
                    pattern = '*.bundle' if fmt=='bundle' else '*.sqlite.bak'
                    locations = [path.parent.parent.name for path in temp.rglob(pattern)
                                 if out not in path.parents]
                    assert locations == ['daemon-working'], locations
                    record['artifact_written_under_daemon_directory']=True
                else:
                    emitted = dict(line.split('=',1) for line in proc.stdout.splitlines() if '=' in line)
                    if fmt=='bundle':
                        index = Path(emitted['bundle_result'])
                        result = json.loads(index.read_text())
                        path = Path(result['backup_file'])
                        assert Path(result['bundle_dir']).parent==out
                        assert index.parent==out
                    else:
                        path = Path(emitted['wallet_backup'])
                        assert Path(emitted['checksum']).read_text().split()[0]==digest(path)
                    assert path.is_file() and out in path.parents
                    call('restorewallet',f'restored-{label}',str(path))
                    copied = rpc('listdescriptors','false',wallet=f'restored-{label}')['descriptors']
                    assert copied==original
                    call('unloadwallet',f'restored-{label}')
                    record.update(recoverable_artifact_at_destination=True,restored_descriptor_sets_match=True,bytes=path.stat().st_size)
                records[label]=record
        assert 'miner' in rpc('listwallets')
    finally:
        if daemon.poll() is None:
            call('stop',check=False)
            try:
                daemon.wait(timeout=12)
            except subprocess.TimeoutExpired:
                daemon.terminate()
                daemon.wait(timeout=5)
    assert daemon.returncode==0
outcome = {'profile':profile,'source':receipt['source'],'binary_sha256':receipt['binary_sha256'],
           'wrapper_sha256':digest(backup),'disposable_wallet':True,'cases':records,'clean_shutdown':True}
(root/(profile+'-native.json')).write_text(json.dumps(outcome,indent=2)+'\n')
print(json.dumps(outcome,indent=2))
