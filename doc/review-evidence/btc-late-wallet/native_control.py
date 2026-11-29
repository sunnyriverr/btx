"""Native Bitcoin wallet + current production coordinator; BTX counterleg simulated."""
import os,sys,json,time,base64,hashlib,subprocess,shutil
from pathlib import Path
from decimal import Decimal
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from dataclasses import asdict
import test_execution_v2 as fixture
from swapnet.drivers import UTXODriver
from swapnet.store import Store
from swapnet.journal import Journal
from swapnet.authorization import Authority
from swapnet.coordinator import Coordinator
from swapnet.policy import SafetyPolicy
from swapnet.vault import ForeignKeyVault,atomic_private_write
from swapnet.recovery import export_bundle,restore_bundle
from swapnet.errors import SwapError

import tempfile,socket
D=Path(__file__).resolve().parent
scratch=tempfile.TemporaryDirectory(prefix='btc-control-',dir=D)
R=Path(scratch.name)
with socket.socket() as probe:
 probe.bind(('127.0.0.1',0));port=probe.getsockname()[1]
url=f'http://127.0.0.1:{port}'
BINARY=Path(os.environ.get('CORE_BINARY',str(D/'bin/bitcoind')))
assert shutil.disk_usage(D).free>450*1024**2  # scratch-only 110-block regtest
calls=[];nodes=[];proc=None
result={'status':'INCOMPLETE','target':'d442b6829da24f51bc3f58d360f3447abacbee94','scope':'Current production Python coordinator/driver and real Bitcoin Core32.1 wallet/chain; simulated BTX counterleg, no embedded native BTX runtime','binary_sha256':hashlib.sha256(BINARY.read_bytes()).hexdigest(),'cases':[]}
def rpc(method,*args,wallet=None):
 cookie=(R/'regtest/.cookie').read_bytes().strip()
 req=Request(url+('/wallet/'+wallet if wallet else ''),json.dumps({'id':1,'method':method,'params':args},default=str).encode(),{'Authorization':'Basic '+base64.b64encode(cookie).decode(),'Content-Type':'application/json'})
 try:response=urlopen(req,timeout=20)
 except HTTPError as e:response=e
 with response:x=json.load(response,parse_float=Decimal)
 if x.get('error'):raise SwapError(str(x['error']['code']),x['error']['message'])
 return x['result']
def wr(name):
 def f(method,*args):
  out=rpc(method,*args,wallet=name)
  if method=='walletcreatefundedpsbt':calls.append({'wallet':name,'method':method,'decoded':rpc('decodepsbt',out['psbt'])['tx']})
  return out
 return f
class NativePair(fixture.Pair):
 def open(self,n):
  folder=self.path/n;folder.mkdir(mode=0o700,exist_ok=True,parents=True);key=b'0123456789abcdef0123456789abcdef'
  if not (folder/'vault.key').exists():atomic_private_write(folder/'vault.key',key)
  st=Store(folder/'state.sqlite');j=Journal(st);a=Authority(st,j,self.time);v=ForeignKeyVault(folder/'foreign-vault.json',key);v.save()
  driver=UTXODriver(fixture.A,rpc,wr(n),wr('watch-'+n),j,v,network=fixture.NETWORK,hrp='bcrt',confirmations=2,clock=self.time)
  c=Coordinator(j,a,{fixture.A:driver,fixture.B:fixture.Driver(self.b,n)},self.identities[n],v,lambda peer,kind,sid,body:self.queue.append((n,peer,kind,sid,body)),clock=self.time,policy=SafetyPolicy(btx_confirmations=2,btc_confirmations=2,settlement_margin_seconds=10,reveal_margin_seconds=10))
  self.nodes[n]=(st,j,a,c)
def tick(p,pred):
 for _ in range(6):
  p.nodes['alice'][3].tick()
  if pred():return
 raise AssertionError({k:p.state('alice').get(k) for k in ['stage','last_error','last_action']})
def exported(p):return export_bundle(p.nodes['alice'][1],p.path/'alice','long independent disposable backup password',fixture.NETWORK)['path']
def transaction(txid):
 w=wr('alice')('gettransaction',txid,True);return {**rpc('decoderawtransaction',w['hex']),'confirmations':w.get('confirmations',0),'wallet_fee':w.get('fee')}

from swapnet.embedded import Host
from swapnet.rpcclient import LocalRPC
class SelectedPair(NativePair):
 def open(self,n):
  super().open(n);st,j,auth,c=self.nodes[n]
  host=Host.__new__(Host);host.config={'chain':'regtest'};host.network=fixture.NETWORK;host.journal=j;host.vault=c.vault
  chain=LocalRPC(url,cookie_path=R/'regtest/.cookie')
  policy={'asset':fixture.A,'wallet':n,'watch_wallet':'watch-'+n,'confirmations':2,'fee_rate':2}
  driver=host._bitcoin(chain,policy);realwallet=driver.wallet
  def measured(method,*args):
   if method=='walletcreatefundedpsbt':
    row={'wallet':n,'options':args[3],'positional_psbt_version':args[6] if len(args)>6 else None};calls.append(row)
    try:out=realwallet(method,*args)
    except SwapError as e:row['error']={'code':e.code,'message':e.message};raise
    decoded=rpc('decodepsbt',out['psbt']);row['has_tx']=isinstance(decoded.get('tx'),dict);row['fee']=out['fee'];return out
   return realwallet(method,*args)
  driver.wallet=measured;driver.now=self.time;c.drivers[fixture.A]=driver
  c.test_host=host;c.test_chain=chain;c.test_policy=policy


def start():
 global proc
 with (D/'node-local.log').open('ab') as log:
  proc=subprocess.Popen([str(BINARY),'-regtest=1','-datadir='+str(R),f'-rpcport={port}','-listen=0','-connect=0','-dnsseed=0','-discover=0','-dbcache=16','-par=1','-server=1','-fastprune=1','-debuglogfile=0'],stdout=log,stderr=log)
 for _ in range(60):
  try:
   if rpc('getblockchaininfo')['chain']=='regtest':return
  except Exception:time.sleep(.2)
 raise RuntimeError('regtest startup failed')
def stop():
 if proc and proc.poll() is None:
  try:rpc('stop');proc.wait(timeout=20)
  except Exception:proc.terminate();proc.wait(timeout=10)
def check():
 global p,h
 start()
 genesis=rpc('getblockhash',0)
 fixture.NETWORK='521ad0951ed299e9c56aeb7db8188972772067560351b8e55adf71dbed532360'
 fixture.A='btc:'+genesis+':0:native';fixture.B='btx:'+fixture.NETWORK+':0:native'
 for n in ('alice','bob'):
  rpc('createwallet',n);rpc('createwallet','watch-'+n,True,True)
 address=wr('alice')('getnewaddress')
 rpc('generatetoaddress',110,address)
 p=SelectedPair(R/'pair');p.time.n=int(time.time())
 p.start();p.deliver();tick(p,lambda:p.state('alice')['funding_broadcast'])
 state=p.state('alice');ref=state['refs']['a']
 refund=next(o for o in p.nodes['alice'][1].operations(p.sid,private=True) if o['kind']=='refund')
 result.update(original_funding=ref['txid'],original_vout=ref['vout'],original_refund=refund['txid'])
 height=state['agreement']['long_leg']['lock_value']
 rpc('generatetoaddress',height-rpc('getblockcount')+1,address)
 policy={'asset':fixture.A,'wallet':'alice','watch_wallet':'watch-alice','confirmations':2,'fee_rate':2,'rpc_url':url,'cookie_path':str(R/'regtest/.cookie')}
 p.nodes['alice'][1].set_setting('asset_policies',{fixture.A:policy})
 p.close('alice');p.nodes.pop('alice')
 (R/'application').mkdir()
 (p.path/'alice').rename(R/'application/swapnet')
 stop()
 def open_host():
  host=Host(json.dumps({'datadir':str(R/'application'),'chain':'regtest','network':fixture.NETWORK}),lambda *_:'[]',lambda *_:None)
  # Replace only the BTX counterleg and fixture identity/clock of the reopened host.
  c=host.app.coordinator;c.drivers[fixture.B]=fixture.Driver(p.b,'alice');c.identity=p.identities['alice'];c.now=p.time;c.policy=p.nodes['bob'][3].policy
  c.drivers[fixture.B].relock=lambda:None
  return host
 h=open_host();assert fixture.A not in h.drivers;result['offline_fault']=h.startup_errors[fixture.A]
 start()
 for name in ('alice','bob','watch-alice'):
  if name not in rpc('listwallets'):rpc('loadwallet',name)
 def resume():
  return json.loads(h.rpc('alice',True,'','resumeswap',json.dumps({'swap_id':p.sid})))
 h.tick();first=resume()
 assert first['error']['code']=='ASSET_UNAVAILABLE',first
 assert fixture.A not in h.drivers and rpc('gettxout',ref['txid'],ref['vout']) is not None
 result['same_host_resume']=first['error']['code']
 policy_reply=json.loads(h.rpc('alice',True,'','setswapassetpolicy',json.dumps({'policy':policy})))
 assert policy_reply['error']['code']=='ASSET_BUSY',policy_reply
 result['reapply_binding']=policy_reply['error']['code']
 rpc('unloadwallet','alice')
 h.close();h=open_host()
 assert fixture.A not in h.drivers and h.startup_errors[fixture.A]=='WALLET_UNLOADED'
 result['wrong_wallet_refused']=True
 rpc('loadwallet','alice')
 h.close();h=open_host();assert fixture.A in h.drivers
 h.drivers[fixture.A].now=p.time
 answer=resume()
 assert 'result' in answer,answer
 assert refund['txid'] in rpc('getrawmempool')
 decoded=rpc('decoderawtransaction',refund['raw']);assert [(i['txid'],i['vout']) for i in decoded['vin']]==[(ref['txid'],ref['vout'])]
 resume()  # observe the known refund in the mempool
 rpc('generatetoaddress',6,address)
 for _ in range(12):
  reply=resume()
  state=h.journal.load(p.sid)[1]
  if state['stage']=='refunded':break
 result['final_readback']={k:state.get(k) for k in ('stage','last_error','last_action','observations')}
 result['resume_error']=reply.get('error')
 result['original_refund_confirmations']=wr('alice')('gettransaction',refund['txid'])['confirmations']
 stage=h.journal.load(p.sid)[1]['stage'];assert stage=='refunded',stage
 ops=h.journal.operations(p.sid,private=True)
 assert [(o['kind'],o['txid']) for o in ops if o['kind']=='fund']==[('fund',ref['txid'])]
 assert [(o['kind'],o['txid']) for o in ops if o['kind']=='refund']==[('refund',refund['txid'])]
 assert wr('alice')('gettransaction',refund['txid'])['confirmations']>=3
 result.update(restarted_host_stage=stage,original_refund_confirmations=wr('alice')('gettransaction',refund['txid'])['confirmations'],funding_ops=1,refund_ops=1,status='PASS_WITH_EXPLICIT_HOST_RESTART')
h=p=None
try:check()
finally:
 if h:h.close()
 if p:
  for n in p.nodes:p.close(n)
 stop()
 (D/'native-result.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
 scratch.cleanup()
