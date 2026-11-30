# Reading market readiness and public offers through the SDK

On release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, both market reads failed in the Python client before dispatch. With both method names registered, an observer could read the published offer and the readiness count. Existing network status and the refusal of an unrelated node method behaved the same before and after.

From `contrib/swapnet` on the PR head, run the pytest command in the candidate log. For the original comparison, copy only the added regression file onto the base. A separate two-application probe compared the complete signed offer received from the maker with the SDK's filtered read using a non-owner principal. To repeat it from the same directory, set `PYTHONPATH=.:tests` and run the linked Python file. These runs used temporary SQLite databases, Ed25519 test identities, simulated inventory and in-process transport. Native HTTP transport, funded transactions and settlement were outside the check.

[Stock suite](stock.log) · [Candidate suite](candidate.log) · [Stock two-application result](stock-journey.json) · [Candidate two-application result](candidate-journey.json) · [Two-application probe](compare.py)
