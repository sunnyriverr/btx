# SwapNet maker activation and public offer evidence

The guide correction separates enabling maker mode, configuring a market and mandate, and explicitly publishing a public offer. The documentation check flags three misleading statements in unchanged `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` and passes against the proposed guides. It also verifies the 20-confirmation BTX default in the same checkout.

From the evidence directory, run `python3 check_guide.py PATH_TO_BTX_CHECKOUT regtest-receipt.json`. The identical command ran against the original and revised text. [Guide checker](check_guide.py) · [Original guide result](stock.log) · [Revised guide result](candidate.log)

The [retained native receipt](regtest-receipt.json) came from the unchanged v0.34.18 Linux CPU prerelease at `12d49e6a57db4233223b1e1587ab4bb709ec5969` and Bitcoin Core 30.4 in an offline Ubuntu 24.04.5 x86-64 guest under Rosetta. At zero BTX, the maker's firm offer paying BTX refused while the reverse route produced a valid buyer preview. A 1 BTX payment was visible at six confirmations and still refused. At 20 confirmations the same output was eligible. No public forward offer appeared before explicit publication under the existing policy and mandate. The subsequent buyer preview remained unconfirmed. Neither preview funded a swap and all four nodes shut down.

The test credited the maker with a regular regtest payment. It did not exercise reverse settlement, exhausted mandates or exhausted offer slots. This is a documentation patch for the current release source. No new binary, GUI or production run was performed.
