# Local offer publication and withdrawal

On macOS 26.5.1 ARM64 with Python 3.11.14, the same owner-authorized maker fixture exercised the production application handlers, offer store and file-backed SQLite close/reopen. Peer enqueues, the shared catalog adapter, signing identity and inventory used fixture implementations.

Run from a BTX checkout with the SwapNet test dependencies installed. Use `12d49e6a57db4233223b1e1587ab4bb709ec5969` for stock, then repeat with the code PR's head. `EVIDENCE` is the path to this directory.

```sh
python3 "$EVIDENCE/check_offer.py" contrib/swapnet
python3 -m pytest -q contrib/swapnet/tests/test_offer_publication_status.py contrib/swapnet/tests/test_public_market.py contrib/swapnet/tests/test_market_application.py
```

The maintained regression is supplied by the code PR. For stock testing copy just that regression onto the stock checkout. The machine-generated offer IDs vary. Compare each returned ID with its own listed ID, inspect the reopened slot counts, the publication status and withdrawal for the same ID.

| Observation | Stock | Candidate |
|---|---|---|
| Catalog throws after commit | Generic error; a repeat without an ID leaves two available slots | Original ID returned; one available slot after reopen |
| No peer queue accepts, catalog declines | Reports advertised | Reports zero queues and catalog refusal |
| Native peer enqueue throws | Generic error despite committed offer or withdrawal | Returns original identity with channel error |
| Healthy | One available slot after reopening; same-ID withdrawal | Same, with one accepted enqueue and catalog recorded |

Only the documented operator retry on an RPC error was performed. A second intentional ID-less submission creates another offer. A lost RPC response remains ambiguous. No live external peers, real shared-catalog disk failure, funded swaps or native daemon were exercised.

[Stock observations](before.jsonl) · [Candidate observations](after.jsonl) · [Maintained stock regressions](stock-tests.log) · [Candidate 31 tests](suites.log) · [Combined compatibility controls](integration.log)

Compatibility used the separately verified local combination of #992 and #1019–#1024 on the same release base. A three-way application merged this change without conflicts. The new regression plus the adjacent discovery-resume and market-readiness modules passed 15 tests. This is a local composition check and does not establish upstream adoption.
