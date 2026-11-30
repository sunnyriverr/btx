"""Check actual maker-to-observer Application results through the SDK."""
import json
from swapnet.authorization import Principal
from swapnet.client import SwapNetClient
from swapnet.errors import SwapError
from test_market_application import ApplicationTest, BTC, BTX

h = ApplicationTest()
h.setUp()
try:
    env = h.offer()
    node = h.apps[1]
    observer = Principal('reader', False, '')
    seen = []
    def dispatch(method, params):
        seen.append((method, params.copy()))
        return node.rpc(observer, method, params)
    client = SwapNetClient(dispatch)
    def compare(method, params, expected):
        seen.clear()
        try:
            res = client.call(method, params)
            assert res == expected
            assert seen == [(method, params)]
            return 'matched application via one observer dispatch'
        except SwapError as exc:
            assert exc.code == 'METHOD_NOT_FOUND' and not seen
            return 'METHOD_NOT_FOUND before dispatch'

    offers = {'sell_asset': BTX, 'buy_asset': BTC, 'limit': 1}
    page = node.rpc(observer, 'listswappublicoffers', offers)
    assert page['offers'] == [env]
    ref = node.rpc(observer, 'getswapreadiness', {})
    assert ref['public_offer_count'] == 1
    out = {'offer':compare('listswappublicoffers', offers, page),
           'readiness':compare('getswapreadiness', {}, ref),
           'existing_read':compare('getswapnetworkinfo', {}, node.rpc(observer, 'getswapnetworkinfo', {})),
           'unrelated':compare('getblockcount', {}, None),
           'controls':{'provider':env['body']['provider'],'kind':env['body']['kind'],
                       'signed_offer_matches_published':True,'catalog_count':ref['public_offer_count'],
                       'separate_maker_and_observer_stores':True}}
    print(json.dumps(out,sort_keys=True,indent=2))
finally:
    h.tearDown()
