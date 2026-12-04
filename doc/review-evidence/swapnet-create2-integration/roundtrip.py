"""Exercise the real lab producer and schema/verifier handoff with disposable local replies."""
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import importlib.util, json, sys, tempfile
from contextlib import ExitStack
from jsonschema import Draft202012Validator
from swapnet.evm import keccak256
from swapnet.errors import SwapError
root=Path.cwd()
def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
src=root/'contrib/swapnet'
lab=mod('fixture_lab',src/'qualification/lab.py')
v=mod('case',src/'tests/test_deployment_attestation.py')
schema=mod('schema',src/'tests/test_evm_manifest_request_schema.py')
# The same verifier source as the unmodified release; use its package for relative imports.
stock=mod('swapnet.stock_attestation',root.parent/'stock/contrib/swapnet/swapnet/deployment_attestation.py')
class RPC:
 def call(self,method,params=None):
  if method=='eth_chainId':return '0x7a69'
  if method=='eth_accounts':return ['0x'+'20'*20]
  if method=='eth_sendTransaction':
   assert params[0]['data']=='0x'+v.SALT+v.INIT.hex();return v.TXID
  if method=='eth_getTransactionReceipt':return {'status':'0x1','transactionHash':v.TXID}
  if method=='anvil_mine':return True
  if method=='eth_getCode':return '0x'+(v.PROXY_RUNTIME if params[0]==v.PROXY else '6000')
  raise AssertionError(method)
with tempfile.TemporaryDirectory() as tmp, ExitStack() as p:
 d=Path(tmp);init=d/'init.hex';init.write_text(v.INIT.hex())
 for field,value in dict(CONTRACT=v.CONTRACT,SALT=v.SALT,INIT_HASH=keccak256(v.INIT).hex(),RUNTIME_HASH=keccak256(bytes.fromhex('6000')).hex()).items():
  p.enter_context(patch.object(lab,field,value))
 p.enter_context(patch.object(lab.shutil,'which',return_value='/fixture/anvil'))
 p.enter_context(patch.object(lab.subprocess,'Popen',return_value=SimpleNamespace(pid=1234)))
 p.enter_context(patch.object(lab.live_market,'RPC',return_value=RPC()))
 _,manifest=lab.start_evm(SimpleNamespace(foundry=None,init_hex=str(init)),d,{'x_rpc':8545},'eth')
 assert manifest==v.CREATE2
 policy={'asset':'evm:'+'11'*32+':31337:native','rpc_url':'http://127.0.0.1:8545','deployment':manifest,'contract':v.CONTRACT,'runtime_hash':lab.RUNTIME_HASH}
 for form in ('policy','catalog','local','positional','named'):
  new,value=schema.schema_and_value(form,policy)
  assert Draft202012Validator(new).is_valid(value),form
  with patch.object(schema,'DOC',root.parent/'stock/doc/swapnet'):
   old,same=schema.schema_and_value(form,policy)
   assert same==value and not Draft202012Validator(old).is_valid(same),form
  print(form,'stock rejected, #1141 passed, same lab-produced payload')
 chain=v.Chain()
 try:stock.verify_deployment(chain,v.CONTRACT,manifest)
 except SwapError as e:assert e.code=='CHAIN_RPC' and chain.code_reads==[0x10]
 else:raise AssertionError('expected unavailable historical state')
 chain=v.Chain();result=v.verify_deployment(chain,v.CONTRACT,manifest)
 assert result['verified'] and result['transaction_id']==manifest['transaction_id'] and chain.code_reads==[0x80]
 print('Stock verifier requested unavailable state at 0x10; #1067 verified the identical manifest with a single factory-code read at finalized 0x80.')
