# SwapNet lab shutdown result

Base `e9efdc52013879524c12dd68edcfbd7237255405`, branch `release-0.34.18`. The local copy matched all 181 Git blobs under `contrib/swapnet`. Both versions used the same regression file on macOS arm64 with CPython 3.11.14 and pytest 9.0.2.

Run `python3 -m pytest -v -p no:cacheprovider --tb=short contrib/swapnet/tests/test_qualification_lab.py` from the checkout with the SwapNet test dependencies installed. To reproduce the baseline comparison, copy the candidate's test file into a checkout of the base commit first. The original run exited 1 with 13 passes and two expected regression failures. The patched run exited 0 with 15 passes. Local filesystem paths were shortened in the published logs.

- Original: a simulated stop failure left node B's RPC cookie present after the wait. The command still printed “Lab stopped” and returned normally. On partial startup failure it re-raised the original error but omitted the cleanup timeout.
- Patched: the command returned 1, named B on stderr and omitted the success line. Cleanup after a startup failure named the remaining node and re-raised the original startup error.
- Controls: confirmed shutdown remained successful, the lab's pair record was preserved, and successful cleanup of a failed startup remained quiet. The eleven pre-existing lab configuration checks passed on both versions.

The fixture uses real temporary files with simulated RPC responses and a fake clock. It exercises the command's cookie-based result, without verifying process exit or port reuse. No actual daemons, signals, Anvil, native settlement, or other platform were exercised.

Thanks to repch1c for the lab builder and its native qualification evidence, and Numair for integrating the builder on the release branch.

[Original pytest log](stock.txt) · [Patched pytest log](candidate.txt)
