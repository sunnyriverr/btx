# swapnet: leave an offline restore retryable after a write failure

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `f4a8e79eeb20ede9e94cb50fdf68ffd235d34610`.

macOS ARM64, Python 3.11.14, pytest 9.2.0 and cryptography 46.0.4. With an injected I/O error at the final file, stock failed both retry cases and passed 17 controls. The patch passed all 19. Both retried restores reopened the original SQLite marker and refund public key. The precreated directory retained its inode and mode. The candidate also passed 53 related restored-history and observation-only cases.

From contrib/swapnet, run `python -B -m pytest -q -p no:cacheprovider tests/test_restore_tool.py tests/test_runtime_recovery_v2.py`. Apply the regression file to both the stock and candidate trees. The candidate-only controls used the same invocation with tests/test_restored_history.py and tests/test_observation_only.py.

Native daemon or chain tests, Windows, abrupt process termination and a second failure during cleanup.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [adjacent.log](adjacent.log)
