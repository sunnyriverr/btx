# swapnet: validate the signed receipt object accepted by the verifier

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `f372bc2f90cfbe1baa197a57d5db217cd7170b43`.

macOS ARM, Python 3.11.14. The same fixture completed a simulated swap and exported a signed receipt on both trees. Stock failed at schema validation. The candidate accepted the object, rejected a stringified copy, and passed signature, bilateral terms and offline/restored chain-observation checks. All 24 tests in the three related modules passed.

From contrib/swapnet with test extras installed, run `python -m pytest -q tests/test_market_receipt_reobservation.py tests/test_market_application.py tests/test_public_market.py`.

Used deterministic chain drivers and SQLite. No native daemon, packaged client, funded chain, wallet delivery, Linux or Windows verification.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [adjacent.log](adjacent.log)
- [independent.log](independent.log)
