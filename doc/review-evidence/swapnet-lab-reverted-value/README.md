# SwapNet EVM lab balance reconciliation after a revert

The documented `lab.py balances` command reports both wallet balances and value reconciliation. A receipt with a failed execution still describes the attempted transaction value, but only gas is charged. The old report counted attempted value as locked and then counted it again as received through the balance calculation. It could show `value_conserved: true` while both fields were wrong. [EIP-658](https://eips.ethereum.org/EIPS/eip-658)

The same command entry point ran against controlled ETH and BSC lab RPC receipts and balances on macOS 26.7.3 ARM64, Python 3.11.14 and pytest 9.0.2. In each profile the fixture first models a successful lock of 50,000 atoms and a withdrawal to the other wallet. It then adds a reverted lock with a transaction value of 70,000 atoms and a gas charge of five atoms.

| Funding wallet result after the revert | Stock | Candidate |
| --- | ---: | ---: |
| Locked atoms | 120,000 | 50,000 |
| Received atoms | 70,000 | 0 |
| Gas atoms including the revert | 7 | 7 |
| Conservation flag | true | true |

Ordinary settlement remains reconciled with identical amounts and gas. A receipt with no status previously produced a successful report. The candidate refuses it before printing totals. The full test file went from 13 passed and 4 failed to 17 passed, zero skipped. [Stock log](before.log) · [Candidate log](after.log)

The stock base was `e9efdc52013879524c12dd68edcfbd7237255405`. Run from `contrib/swapnet` with the package test dependencies installed:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3.11 -B -m pytest -p no:cacheprovider -q -s --tb=short tests/test_qualification_lab.py
```

This fixture exercises the real balance-report command with supplied RPC replies. No daemon, chain client, funded swap or production wallet was used. The report remains scoped to isolated disposable lab accounts with a known starting balance. It does not qualify real settlement or withdrawal.
