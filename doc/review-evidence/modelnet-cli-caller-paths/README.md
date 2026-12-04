# Standalone ModelNet caller-relative file paths

Client base: BTX `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The same untouched helper from the official v0.34.18 CPU archive (`12d49e6a`) ran on Ubuntu 24.04 x86-64 through Rosetta in a no-NIC Apple Silicon guest. [Identities and hashes](MANIFEST.json)

- [Stock native verdicts](stock-native.json): 5/8. An operator-relative directory failed preview and host when the standalone helper had a different working directory. The relative share card failed too. The absolute-path, read-only preview and rejected-suffix controls passed.
- [Candidate native verdicts](candidate-native.json): 8/8. The relative directory preview and host succeeded, the same model ID and 10-byte manifest matched the absolute control, and the relative share card recovered that already-local model. Preview left an empty catalog unchanged. Both helpers ended cleanly.
- [Stock CLI tests](stock-unit.log) and [candidate CLI tests](candidate-unit.log): 2/5 and 5/5 with controlled RPC replies on macOS arm64. The cases retain literal URI, empty input, lexical path spelling, explicit host options and FREE_ONLY behavior. [Existing ModelNet search tests](search-unit.log): 5/5 on the candidate.

The [native fixture](case.py) starts the standalone helper under a different working directory, uses the client under test to preview and host a synthetic 10-byte SafeTensors file, and checks the catalog, model ID and SHA-384. It uses absolute inputs as controls. In the guest it reads the published helper under `/artifacts/btx-0.34.18` and the CLI under `/quickstart`. The maintained client test can be run directly with `python3 test/util/modelnet_cli_paths_test.py -v` from the checkout.

No external provider retrieval, seeding on a live network, packaged node supervision, native x86-64 host, inference or full ModelNet suite was tested.
