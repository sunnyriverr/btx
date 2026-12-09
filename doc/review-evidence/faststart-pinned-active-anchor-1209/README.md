# faststart: confirm the pinned anchor before skipping a snapshot

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `ce452b409de2c6f345a68f10acae650c06868618`.

Mac ARM64, Python 3.11.14. Real FastStart manifest and checksum processing with simulated RPC replies. Stock skipped the differing anchor in both cases. The patch passes the direct lower-work refusal, legitimate native-load control and matching-anchor load race. The full utility test file ran before and after. Stock passed 27 of 30; the candidate passed all 30.

Run `python3 -B test/util/btx_faststart_test.py` from the checkout root. Apply the regression file to both stock and candidate trees.

Native daemon behavior, actual snapshot loading, public chains and published archive qualification.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
