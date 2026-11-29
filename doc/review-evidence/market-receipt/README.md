# Market CLI result-file recovery

On release-0.34.17 at d442b6829da24f51bc3f58d360f3447abacbee94 the market CLI calls btx-cli before reserving the output file. The tested original blob matches GitHub (ed3bbaaa616455881d0ee1de5e3d68c34fa3607a).

A real invocation of the wrapper on macOS with a counting btx-cli stand-in requested the harmless observe mode. With an existing file and with a missing parent directory the wrapper exited 1, although each request changed the fixture state and was sent once. The patch exclusively reserves the owner-private destination before invoking btx-cli. Both now exit 1 with zero dispatches, the original state and file intact. Healthy output is submitted once and saved. Node refusal still exits 7 and leaves no result file.

The initial seven maintained unit cases included a successful native return followed by an injected fsync error. The caller reports that the operation succeeded but its result could not be saved, without printing private result bytes or retrying. The clean destination can be reused after refusal or timeout; stdout-only behavior is unchanged. That suite recorded two failures and one error on stock and 7/7 passed on the candidate. fixture.json compares the four end-to-end wrapper controls. No daemon, chain transaction, live wallet, or full release suite was exercised.

Targeted public searches found no PR for the output reservation. The patch changes only contrib/swapnet/tools/btx_market.py and contrib/swapnet/tests/test_market_cli_output.py. Evidence: fixture.json, before.log, after.log, check_cli.py, candidate.patch.

## Reproduce the CLI comparison

Use a POSIX host with Python 3.9 or later on PATH as `python3`, curl, and a writable temporary directory. Download [check_cli.py](check_cli.py) from this evidence commit, then run these commands from the directory containing the downloaded script. Both program inputs are pinned. Each run uses a new disposable directory and a counting CLI stand-in.

```sh
set -eu
inputs=$(mktemp -d)
mkdir -p "$inputs/stock" "$inputs/candidate"
curl -fsSL https://raw.githubusercontent.com/btxchain/btx/d442b6829da24f51bc3f58d360f3447abacbee94/contrib/swapnet/tools/btx_market.py -o "$inputs/stock/btx_market.py"
curl -fsSL https://raw.githubusercontent.com/sunnyriverr/btx/89613ccde7b5e8df86ec12475397f0de693f125d/contrib/swapnet/tools/btx_market.py -o "$inputs/candidate/btx_market.py"
python3 check_cli.py --stock "$inputs/stock/btx_market.py" --candidate "$inputs/candidate/btx_market.py"
```

An exit code of zero means the printed results passed the assertions for the known failure, the repair and the controls. Existing clean checkouts work as well: supply the two script paths directly.

## Reproduce the moved-receipt follow-up

The previous PR head (`dec75596`) could return success after a receipt moved while the request was in progress or after another file took its place. Both new regression cases failed on that head. The amended candidate checks the destination before writing and after closing the stream. It reports the missing receipt after a successful native operation and preserves the replacement file. All nine cases passed on macOS. The first control moves a real open file on macOS before writing. The second simulates a different file identity after flushing. Both use a simulated native return. The identity check describes what the path refers to at the check, and cannot predict a subsequent rename.

To repeat the amended suite, continue in the same shell after the CLI comparison above:

```sh
mkdir -p "$inputs/suite/contrib/swapnet/tests" "$inputs/suite/contrib/swapnet/tools"
cp "$inputs/candidate/btx_market.py" "$inputs/suite/contrib/swapnet/tools/btx_market.py"
curl -fsSL https://raw.githubusercontent.com/sunnyriverr/btx/89613ccde7b5e8df86ec12475397f0de693f125d/contrib/swapnet/tests/test_market_cli_output.py -o "$inputs/suite/contrib/swapnet/tests/test_market_cli_output.py"
python3 -B "$inputs/suite/contrib/swapnet/tests/test_market_cli_output.py" -v
```

For the before control, replace only the suite's wrapper with its previous PR version and repeat the same command. The two new cases should fail:

```sh
curl -fsSL https://raw.githubusercontent.com/sunnyriverr/btx/dec75596b38cfc01ddc73f9d5a3c03b68c387e0b/contrib/swapnet/tools/btx_market.py -o "$inputs/suite/contrib/swapnet/tools/btx_market.py"
python3 -B "$inputs/suite/contrib/swapnet/tests/test_market_cli_output.py" -v
```
