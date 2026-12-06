# swapnet: document directory RPC request schemas

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `64b6f03d9722d0ab56a7dc1bd68b1ab8eef00dd4`.

macOS ARM64, Python 3.11.14. All four schema tests failed on stock because the files were absent. The candidate passed all four and 47 adjacent market and RPC catalog cases. The tests check empty requests, independent filters, positive decimal strings, and unexpected fields.

From contrib/swapnet with the existing Python test dependencies, run `python -B -m pytest -q -p no:cacheprovider tests/test_rpc_directory_schemas.py` on the base with the regression applied. On the candidate also include `test_public_market.py`, `test_market_application.py` and `test_rpc_catalog_litecoin.py` from the same tests directory.

Native RPC execution, SDK regeneration and full suite.

- [before.log](before.log)
- [after.log](after.log)
