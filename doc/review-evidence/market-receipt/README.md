# Market CLI result-file recovery

On release-0.34.17 at d442b6829da24f51bc3f58d360f3447abacbee94 the market CLI calls btx-cli before reserving the output file. The tested original blob matches GitHub (ed3bbaaa616455881d0ee1de5e3d68c34fa3607a).

A real invocation of the wrapper on macOS with a counting btx-cli stand-in requested the harmless observe mode. With an existing file and with a missing parent directory the wrapper exited 1, although each request changed the fixture state and was sent once. The patch exclusively reserves the owner-private destination before invoking btx-cli. Both now exit 1 with zero dispatches, the original state and file intact. Healthy output is submitted once and saved. Node refusal still exits 7 and leaves no result file.

Seven maintained unit cases include a successful native return followed by an injected fsync error. The caller reports that the operation succeeded but its result could not be saved, without printing private result bytes or retrying. The clean destination can be reused after refusal or timeout; stdout-only behavior is unchanged. The same suite recorded two failures and one error on stock and 7/7 passed on the candidate. fixture.json compares the four end-to-end wrapper controls. No daemon, chain transaction, live wallet, or full release suite was exercised.

Targeted public searches found no PR for the output reservation. The patch changes only contrib/swapnet/tools/btx_market.py and contrib/swapnet/tests/test_market_cli_output.py. Evidence: fixture.json, before.log, after.log, check_cli.py, candidate.patch.
