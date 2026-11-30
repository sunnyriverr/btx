"""Run with the path to contrib/swapnet in a supported source checkout."""
from pathlib import Path
import json, sys
module = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(module),str(module/'tests')]
import test_market_application as fixture
from swapnet.errors import SwapError

def observe(mode):
    case = fixture.ApplicationTest()
    case.setUp()
    maker=case.apps[0]
    request=dict(sell_asset=fixture.BTX,buy_asset=fixture.BTC,sizes=['100'],kind='firm',slots=1,ttl=120)
    original=maker.send
    def send(peer, cmd, value):
        if mode=='peer_error': raise RuntimeError('Transport rejected')
        return original(peer,cmd,value) if mode=='healthy' else False
    def record(op, body):
        if mode=='error':raise SwapError('NATIVE_RPC','Fixture catalog write failed')
        return {'recorded':mode=='healthy'}
    maker.send=send;maker.shared_core=record
    def rpc(method,params):
        try:
            result=maker.rpc(case.owner,method,params)
            env=result.get('offer', result.get('withdrawal'))
            if env:
                return {'offer_id':env['body']['offer_id'],'status':{k:v for k,v in result.items() if k not in ('offer','withdrawal')}}
            return result
        except (SwapError,RuntimeError) as e:return {'error':getattr(e,'code',type(e).__name__)}
    try:
        published=rpc('publishswapoffer',request)
        offers=maker.rpc(case.owner,'listswappublicoffers',{})['offers']
        oid=offers[0]['body']['offer_id']
        maker.close()
        store=fixture.Store(Path(case.tmp.name)/'0'/'state.sqlite')
        maker=fixture.Application(store,fixture.NETWORK,fixture.Identity('node0'),None,
            {fixture.BTX:fixture.Driver('btx'),fixture.BTC:fixture.Driver('btc')},send,clock=lambda:case.now,shared_core=record)
        case.apps[0]=maker;maker.market_peers.add(1)
        state=lambda: [list(x) for x in maker.store.db.execute('SELECT state,count(*) FROM sn_public_slots GROUP BY state ORDER BY state')]
        before=state(); retry=None
        if 'error' in published:
            retry=rpc('publishswapoffer',request)
        after=state()
        withdrawn=rpc('withdrawswapoffer',{'offer_id':oid})
        print(json.dumps(dict(mode=mode,publication=published,listed_id=oid,reopened_slots=before,operator_retry=retry,
                              slots_after_retry=after,withdrawal=withdrawn,final_slots=state())))
    finally:case.tearDown()
for mode in ('error','refused','peer_error','healthy'):observe(mode)
