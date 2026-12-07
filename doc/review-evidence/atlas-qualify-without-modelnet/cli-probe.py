import json
import os
from pathlib import Path
import subprocess
import sys

args=sys.argv[1:]
method=next((word for word in args if not word.startswith('-')),None)
assert '-chain=regtest' in args, 'fixture requires regtest'
data=Path(next(word.split('=',1)[1] for word in args if word.startswith('-datadir='))).resolve()
assert data.is_relative_to(Path(os.environ['TMPDIR']).resolve()),'fixture requires its disposable datadir'
if method=='getnewaddress':
    print('Intentional fixture stop before address creation, mining or spending',file=sys.stderr)
    raise SystemExit(79)
if method not in {'getblockchaininfo','createwallet','getwalletinfo','stop'}:
    raise SystemExit('Unexpected RPC in startup-only fixture')
res=subprocess.run([os.environ['ATLAS_FIXTURE_REAL_CLI'], *args],capture_output=True,text=True,timeout=5)
if res.returncode==0:
    row={'method':method,'success':True}
    if method=='getblockchaininfo':
        data=json.loads(res.stdout)
        row.update(chain=data['chain'],height=data['blocks'])
    if method=='getwalletinfo':
        data=json.loads(res.stdout)
        row['wallet_is_disposable']=data['walletname'].startswith('atlas-qualification-')
    with open(os.environ['ATLAS_FIXTURE_TRACE'],'a') as f:
        f.write(json.dumps(row)+'\n')
sys.stdout.write(res.stdout)
sys.stderr.write(res.stderr)
raise SystemExit(res.returncode)
