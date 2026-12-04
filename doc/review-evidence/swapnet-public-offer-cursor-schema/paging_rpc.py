from dataclasses import asdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from jsonschema import Draft202012Validator
from swapnet.authorization import Principal
from swapnet.client import SwapNetClient
from swapnet.market_application import Application
from swapnet.marketmaker import Market
from swapnet.store import Store
from test_public_market import BTX, BTC, Identity, NETWORK, NOW

schema = json.loads(Path('schemas/rpc-listswappublicoffers.schema.json').read_text())
validator = Draft202012Validator(schema)
reader = Principal('observer', False, '')
with TemporaryDirectory() as scratch:
    app = Application(Store(Path(scratch) / 'state.sqlite'), NETWORK, Identity('maker'), None,
                      {}, lambda *args: True, clock=lambda: NOW)
    try:
        spec = Market(BTX, BTC, '2', '1', '1', '2', '1000', NOW + 3600)
        for _ in range(40):
            app.public.publish({'market': asdict(spec)}, ['100'], 'indicative', 1, 120, '1000', NOW)

        def request(method, params):
            validator.validate(params)
            return app.rpc(reader, method, params)

        client = SwapNetClient(request)
        first = client.call('listswappublicoffers', {})
        assert len(first['offers']) == 32
        print('page 1 returned 32 offers with a string cursor:', isinstance(first['next_cursor'], str), flush=True)
        second = client.call('listswappublicoffers', {'after': first['next_cursor']})
        assert len(second['offers']) == 8 and second['next_cursor'] is None
        ids = {o['body']['offer_id'] for o in first['offers'] + second['offers']}
        assert len(ids) == 40
        print('page 2 returned 8 offers, null terminal cursor, 40 distinct IDs')
        assert client.call('listswappublicoffers', {'after': schema['properties']['after']['default']}) == first
        assert not validator.is_valid({'after': 0})
        print('declared default matches omitted cursor; numeric cursor rejected by schema')
    finally:
        app.close()
