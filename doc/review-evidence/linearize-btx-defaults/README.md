# Export BTX block records using the release defaults

Using the real Python exporter from release-0.34.18 at `12d49e6a`, both the mainnet example and implicit defaults printed “Genesis block not found in hashlist” and produced no bootstrap. With explicit regtest genesis and magic the old 80-byte default still skipped every block. The fixed exporter wrote the exact requested bytes in all three cases. Explicit sizes of 182 bytes and 80 bytes preserved their previous output, with a custom list for the 80-byte override.

The [results](results.json) include exit codes, requested identities, output digests, and the native import verdict. Python 3.9.6, macOS 26.5.1 ARM64. The release source defines a 182-byte serialized header and block identity in `src/primitives/block.h` and `block.cpp`. Mainnet, testnet, signet and default regtest genesis values were cross-checked with `src/kernel/chainparams.cpp`.

## Replay the mainnet example

From clean checkouts of stock and candidate, run this script from this evidence directory with the checkout as its sole argument. The included [mainnet genesis](main-genesis.hex) came from an offline, disposable node. The replay changes only paths in the copied example and requires no daemon, credentials or network.

```sh
python3 replay.py /path/to/checkout
```

## Native reimport

The native control used three original records from an earlier disposable regtest chain. Candidate output contained genesis and the following two blocks, 1,114 bytes unchanged. The saved v0.34.17 ARM64 daemon loaded the export into a fresh datadir with networking disabled. Under the original regtest flags it accepted two external blocks, reached the original height-2 hash and shut down cleanly. The same fixture blocks under default regtest policy were refused for missing product payload. This is the expected boundary for the historical test profile.

The original profile used `-regtestmatmulbindingheight=2147483647 -regtestmatmulproductdigestheight=2147483647 -regtestmatmulrequireproductpayload=0 -regtestmatmulv4height=2147483647 -autoshieldcoinbase=0`. The native binary was older than the exporter. Mainnet beyond genesis, live testnet and signet, a release-head daemon, whole-chain export and the full functional suite were untested.
