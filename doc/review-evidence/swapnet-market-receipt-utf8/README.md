# SwapNet market wrapper UTF-8 result receipts

The documented recovery export returns the saved bundle path in JSON. A legitimate Unicode datadir can put non-ASCII bytes in that path. The packaged CLI emits the RPC result as UTF-8 JSON. The Python market wrapper previously decoded the subprocess result and wrote the requested file using the local text defaults. With US-ASCII defaults, it reported a decoding failure after the simulated CLI had already accepted one call and removed the incomplete receipt.

The change uses UTF-8 for capturing and saving a requested JSON receipt. It keeps exclusive file reservation, native error exit, unsuccessful-write cleanup, the existing post-save message, and the separate stdout-only path.

## Matched check

macOS 26.7.3 ARM64, CPython 3.11.14. The isolated Python wrapper process reported US-ASCII with `LC_ALL=C`, `PYTHONUTF8=0` and `PYTHONCOERCECLOCALE=0`. A local fixture child emitted ordinary preconstructed JSON. Its log records RPC dispatch count only. No actual node, wallet, recovery file, real passphrase, signing or chain operation ran.

From the repository root, use the same added test with the stock and candidate tool:

```sh
python3.11 -B contrib/swapnet/tests/test_market_cli_reply_encoding.py -v
```

- Stock `e9efdc52013879524c12dd68edcfbd7237255405` passed 3/4. Unicode exit 1, one fixture dispatch, and no receipt. [Stock log](public-before.log)
- Candidate passed 4/4. Unicode exit 0, one fixture dispatch, and a saved JSON result with the original Unicode path. ASCII, refusal and injected disk-full outcomes were unchanged. [Candidate log](after.log)
- Five existing controls passed on the candidate. They cover refusal to overwrite a receipt, missing parent directory, saved-result messaging on a legacy console, timeout, and stdout-only behavior. [Controls](controls.log)

The existing recovery guide documents the returned path, and the release implementation returns it as a string. [Recovery workflow](https://github.com/btxchain/btx/blob/e9efdc52013879524c12dd68edcfbd7237255405/doc/swapnet/RECOVERY.md#backup) · [Native producer](https://github.com/btxchain/btx/blob/e9efdc52013879524c12dd68edcfbd7237255405/contrib/swapnet/swapnet/recovery.py#L46-L49)
