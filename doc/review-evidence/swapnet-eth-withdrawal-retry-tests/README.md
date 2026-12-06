# test: cover SwapNet ETH withdrawal retry

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `76d0710a6dde42a723f23a2676b439147eab1c81`.

macOS ARM64, Python 3.11.14. Six new test functions exercised ten cases. The targeted suite passed 49 cases. The production code is already present from #939, so this is a test-only candidate and the current behavior passes.

From the checkout using the existing Python environment, run `PYTHONDONTWRITEBYTECODE=1 python -m pytest -q contrib/swapnet/tests/{test_evm_withdrawal_retry,test_driver_rpc_failures,test_execution_v2,test_evm_vault}.py`.

Native daemon, CLI, Atlas, live Ethereum and Anvil were outside this run. Chain RPC replies and broadcasts were simulated.

- [eth-withdrawal-targeted.log](eth-withdrawal-targeted.log)
