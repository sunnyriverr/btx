# Public offer discovery after an operator resumes

On stock, both orders of resuming an existing connection left the taker catalog empty after a full refresh period. The same regression returned the exact signed catalog offer in either order on the candidate. A second cycle on the already-negotiated connection sent one capability announcement per peer and then quiesced. Forced recovery stayed locked and queued zero messages. No trade was requested, no reservation was created and neither application recorded a financial operation.

The two production market applications and SQLite stores ran on macOS ARM64, Python 3.11.14. The fixture supplies Ed25519 signing identities, deterministic chain inventory, time and an in-memory message transport. The ordinary application handlers exchange real serialized discovery records. This covers the market application and its public RPC methods, not the native peer layer or a funded settlement. [Case counts and outcomes](results.json)

In a clean candidate checkout at `1679d5853caf1b296f576c9d3a282b221d019091` with the documented SwapNet test dependencies installed, run from the checkout root:

```sh
cd contrib/swapnet
PYTHONPATH=.:tests python3 -B -m unittest test_daily_discovery_resume -v
PYTHONPATH=.:tests python3 -B -m unittest test_market_application test_public_market -v
```

To exercise stock, use a separate checkout at `12d49e6a57db4233223b1e1587ab4bb709ec5969` and copy only `contrib/swapnet/tests/test_daily_discovery_resume.py` from the candidate to that checkout. Run the first command there. Both resume orderings should fail at the actual empty offer list and the startup-forced recovery case should pass. All three pass on the candidate, alongside 22 existing application and public market cases.
