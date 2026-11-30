"""Record the actual RPC results during each passing pytest case."""
import json
from pathlib import Path
import os

import pytest
from swapnet.canonical import loads
from swapnet.market_application import Application
from swapnet.quote import Quote


@pytest.fixture(autouse=True)
def observe_repricing(request, monkeypatch):
    evidence = {}
    original = Application.rpc

    def rpc(app, principal, method, *args, **kwargs):
        value = original(app, principal, method, *args, **kwargs)
        if method == 'listswappublicoffers':
            body = value['offers'][0]['body']
            evidence.update(kind=body['kind'], listed_second_tier=body['tiers'][1])
        if method == 'getswapquotes':
            quote = value['quotes'][0]
            stored = app.store.db.execute('SELECT body FROM quotes WHERE id=?', (quote['id'],)).fetchone()
            envelope = loads(stored[0])
            signed = Quote.parse(envelope['quote'])
            evidence.update(quoted_sell=quote['sell_atoms'], quoted_gross=quote['buy_atoms'],
                            quoted_net=quote['minimum_receive_atoms'],
                            signature_verified=app.identity.verify(signed.provider, envelope['signature'], signed.signing_message))
            assert evidence['signature_verified']
        if method == 'previewswap':
            evidence.update(preview_sell=value['sell_atoms'], preview_net=value['net_receive_floor_atoms'],
                            funds_reserved=value['funds_reserved'],
                            taker_mandates=app.store.db.execute('SELECT count(*) FROM mandates').fetchone()[0],
                            taker_reservations=app.store.db.execute('SELECT count(*) FROM reservations').fetchone()[0])
        return value

    monkeypatch.setattr(Application, 'rpc', rpc)
    yield
    with Path(os.environ['REPRICE_OBSERVATIONS']).open('a') as output:
        print(json.dumps(evidence,sort_keys=True),file=output)
