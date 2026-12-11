"""Compare the root quickstart with the pinned guide and native receipt."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("readme", type=Path)
    parser.add_argument("operations", type=Path)
    parser.add_argument("native_receipt", type=Path)
    args = parser.parse_args()

    readme = args.readme.read_text()
    section = readme.split("## SwapNet: native peer-to-peer asset exchange", 1)[1]
    section = section.split("<!-- SWAPNET-INTEGRATION-END -->", 1)[0]
    operations = args.operations.read_text().split("## Maker activation and public offers", 1)[1]
    operations = operations.split("\n## ", 1)[0]
    receipt = json.loads(args.native_receipt.read_text())

    assert "owner mandate for the asset the maker pays" in operations
    assert "publish the offer explicitly with `publishswapoffer`" in operations
    assert receipt["status"] == "PASS" and receipt["maker_mode"] == "maker"
    assert receipt["same_market_and_mandate"] is True
    assert receipt["forward_automatically_advertised_at_confirmation"] is False
    assert receipt["eligible_topup"]["confirmations"] == 20
    assert receipt["forward_preview_after_btx_topup"]["requires_confirmation"] is True
    assert receipt["forward_preview_after_btx_topup"]["funds_reserved"] is False
    assert receipt["swap_counts"] == {"buyer-btx": 0, "maker-btx": 0}
    print("PASS control: Operations requires a configured market, outgoing mandate and explicit publish")
    print("PASS retained Linux regtest: eligible top-up alone did not advertise; explicit publish yielded an unconfirmed preview")

    for text in (
        "A new journal participates as a taker",
        "`-swapnet=0`",
        "Spending requires explicit owner-issued budget mandates and exact signed terms",
        "Provider advertisements do not certify reserves",
    ):
        assert text in section, text
    print("PASS controls: default taker, opt-out, budget and reserve guidance preserved")
    if "`-swapnetmode=maker` to publish a market" in section:
        print("FAIL root: selecting maker mode is presented as the publication step")
        return 1
    assert "`-swapnetmode=maker` to serve configured markets" in section
    assert "publish it explicitly with `publishswapoffer`" in section
    assert "(doc/swapnet/OPERATIONS.md#maker-activation-and-public-offers)" in section
    print("PASS root: selecting maker mode and explicitly publishing a public offer are separate steps")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
