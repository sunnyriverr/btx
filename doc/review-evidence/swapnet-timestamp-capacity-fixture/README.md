# test: restore SwapNet EVM timestamp capacity coverage

Base `885438bafbb1b8d942ccb13bd8d5da8378be6fe7`. Candidate `af7213f8857c343e475f2635917640bc60eff371`.

macOS ARM64 with Python 3.11.14, real Python coordinator and SQLite journal, and simulated chains and signing. The same three modules went from 8 setup failures and 18 passes on stock to 26 passes on the candidate. The restored assertions cover healthy, pending and invalid observations, restart and later reorg.

From contrib/swapnet with the source on PYTHONPATH, run python -B -m pytest -q -p no:cacheprovider tests/test_timestamp_capacity.py tests/test_maker_terminal_capacity.py tests/test_execution_v2.py.

Native nodes, funded settlement, live signing and the full suite are outside this run.

- [before.log](before.log)
- [after.log](after.log)
