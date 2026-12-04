# swapnet: accept prefixed EVM deployment transaction IDs in request schemas

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `ffe3ec13b0306510cbfaea8fb21ed77fa6a07499`.

macOS ARM, Python 3.11.14. The same five cases went from 0/5 to 5/5. Each calls the production direct-deployment verifier against local fixture replies. Bare and prefixed lowercase IDs resolve identically, while invalid IDs are rejected. All 20 related cases passed, and all 44 passed with the adjacent Litecoin catalog PR #1134 applied.

From `contrib/swapnet` run `python -m pytest -q tests/test_evm_manifest_request_schema.py tests/test_evm_policy_load.py tests/test_qualification_lab.py` with test extras installed.

The lab’s CREATE2 manifest path was inspected in source. The executed tests used simulated direct deployment replies. No native daemon, Foundry deployment, live network or funds were used.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broad.log](broad.log)
- [neighbors.log](neighbors.log)
