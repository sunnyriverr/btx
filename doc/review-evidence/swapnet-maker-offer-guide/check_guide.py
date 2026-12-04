"""Check the guide's claims against the pinned implementation and saved regtest result."""
import argparse
import json
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("regtest_receipt", type=Path)
    args = parser.parse_args()
    runtime = args.checkout / "contrib/swapnet/swapnet"
    docs = args.checkout / "doc/swapnet"
    embedded = (runtime / "embedded.py").read_text()
    drivers = (runtime / "drivers.py").read_text()
    market = (runtime / "market_application.py").read_text()
    receipt = json.loads(args.regtest_receipt.read_text())

    assert "confirmations=self.config.get('btx_confirmations',20)" in embedded
    assert "coins=self.wallet('listunspent',self.confirmations,9999999)" in drivers
    assert re.search(r"^    def rpc_publishswapoffer\(", market, re.M)
    assert receipt["status"] == "PASS" and receipt["same_market_and_mandate"]
    assert receipt["depleted_offer"]["spendable_btx_atoms"] == 0
    assert "INSUFFICIENT_LIQUIDITY" in receipt["depleted_offer"]["refusal"]
    assert receipt["under_confirmed_offer"]["confirmations"] == 6
    assert "INSUFFICIENT_LIQUIDITY" in receipt["under_confirmed_offer"]["refusal"]
    assert receipt["eligible_topup"]["confirmations"] == 20
    assert receipt["eligible_topup"]["txid"] == receipt["topup"]["txid"]
    assert receipt["forward_automatically_advertised_at_confirmation"] is False
    for label in ("reverse_preview_with_zero_btx", "forward_preview_after_btx_topup"):
        assert receipt[label]["requires_confirmation"] and not receipt[label]["funds_reserved"]
    assert set(receipt["swap_counts"].values()) == {0}
    assert len(receipt["process_exit_codes"]) == 4
    assert set(receipt["process_exit_codes"].values()) == {0}

    operations = (docs / "OPERATIONS.md").read_text()
    atlas = (docs / "ATLAS_USER_GUIDE.md").read_text()
    false_activations = re.findall(
        r'`-swapnetmode=maker` publishes a market|Publishing a market is `-swapnetmode=maker`|`maker` publishes markets',
        operations + "\n" + atlas,
    )
    if false_activations:
        for phrase in false_activations:
            print(f"FAIL: guide promises publication at mode switch: {phrase}")
        return 1
    assert re.search(r"publishswapoffer.+", operations)
    assert "20 confirmations by default" in operations
    assert "remaining mandate" in operations
    assert "(OPERATIONS.md#maker-activation-and-public-offers)" in atlas
    print("PASS: both guides distinguish maker mode, eligible inventory and explicit publication.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
