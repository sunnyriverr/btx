"""Generate ordinary indicative pages against the release's SQLite catalog."""
import hashlib
import hmac
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from swapnet.journal import Journal
from swapnet.public_market import PublicMarket
from swapnet.store import Store

NOW = 2_000_000_000
CHAIN = "1" * 64
POLICY = {"market": {
    "sell_asset": f"btx:{CHAIN}:0:native",
    "buy_asset": "btc:" + "2" * 64 + ":0:native",
    "numerator": "2", "denominator": "1",
    "maker_fee_atoms": "1", "max_receive_network_fee_atoms": "2",
    "max_input_atoms": "1000", "expires_at": NOW + 3600,
}}


class FixtureIdentity:
    """Deterministic test signer. Native P2MR is outside this exercise."""
    def __init__(self, address):
        self.provider = address

    def address(self):
        return self.provider

    def sign(self, line):
        return hmac.new(self.provider.encode(), line.encode(), hashlib.sha256).hexdigest()

    def verify(self, provider, signature, line):
        return hmac.compare_digest(FixtureIdentity(provider).sign(line), signature)


with TemporaryDirectory() as directory:
    store = Store(Path(directory) / "catalog.sqlite")
    try:
        journal = Journal(store)
        first = PublicMarket(store, journal, CHAIN, FixtureIdentity("maker-a"))
        second = PublicMarket(store, journal, CHAIN, FixtureIdentity("maker-b"))
        for number in range(1, 65):
            first.publish(POLICY, ["100"], "indicative", 1, 120, "1000", NOW,
                          offer_id=f"{number:064x}")
        second.publish(POLICY, ["200"], "indicative", 1, 120, "1000", NOW,
                       offer_id=f"{65:064x}")
        page1 = first.page(NOW, limit=64)
        page2 = first.page(NOW, after=page1["next_cursor"], limit=64)
        assert len(page1["offers"]) == 64 and len(page2["offers"]) == 1
        assert page2["next_cursor"] is None and not page1["liquidity_guaranteed"]
        assert store.db.execute("SELECT COUNT(*) FROM reservations").fetchone()[0] == 0
        Path(sys.argv[1]).write_text(json.dumps({"now": NOW, "first": page1, "second": page2}) + "\n")
        print("Real release catalog: 64 first-page offers, one second-page offer, zero reservations.")
    finally:
        store.close()
