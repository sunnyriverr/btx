# SwapNet lab case planning and restart qualification

On macOS 26.5.1 ARM64, Python 3.11.14, eleven regression checks failed across five new test methods on `3bf0e4aa345e7c3ed431b0326053914e2f7b2d8e`. All five methods and the six existing entry-point and offer-selection methods passed on `ddf8f27e39524fa96a6bcdefe63774770b9e94ac`. Tests used controlled CLI/RPC participants and process responses. Stock accepted a delayed old process and a failed relaunch as a successful restart. Eight invalid case plans enabled both makers on stock and zero on the correction.

## Reproduce the fixture

With the normal SwapNet Python dependencies installed, copy [the regression](test_live_market_restart.py) to `contrib/swapnet/tests/test_live_market_restart.py` on each checkout. Run each command separately on the candidate. On stock only the first is needed.

```sh
python3 -B -m unittest discover -v -s contrib/swapnet/tests -p test_live_market_restart.py
python3 -B -m unittest discover -v -s contrib/swapnet/tests -p test_daily_offer_selection.py
python3 -B -m unittest discover -v -s contrib/swapnet/tests -p test_live_market_runner.py
```

The retained comparison ran the five methods on stock and all eleven together from an isolated three-module test directory on the candidate. Local paths in the logs are abbreviated. [Stock](before.log) · [Candidate](after.log)

## Native positive control

An independent run called the same restart helper against a saved 0.34.17 macOS ARM64 daemon and a fresh disposable, wallet-disabled regtest datadir. It used local cookie RPC with networking and SwapNet disabled. The directly launched node was stopped through RPC. After restart on the same port and datadir, the original process exited successfully, the replacement had a different PID and the same regtest genesis tip, and a final stop removed the PID file. The receipt gives the binary and measured runner digests. The later case-name preflight correction left the restart helper byte-for-byte identical. [Observed processes and hashes](native.json)

The fixture models delayed shutdown, failed restart and daemonizing launch. The native probe exercised one direct launch. Full settlement, funding, native daemonizing launch, other operating systems and other release builds remain untested here.
