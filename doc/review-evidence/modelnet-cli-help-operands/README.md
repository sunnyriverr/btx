# ModelNet literal help arguments

Pinned CLI source: `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The same untouched official v0.34.18 CPU helper (`12d49e6a`) ran in separate disposable no-NIC Ubuntu x86-64 guests through Rosetta on Apple Silicon. [Identities and hashes](MANIFEST.json)

- [Stock helper run](stock-native.json): 5/8 passed. Alias add, alias lookup and local search for the literal word `help` each exited 0 with usage text. The helper's alias list showed no `help` alias. The ordinary alias, ordinary search and three help controls passed.
- [Candidate helper run](candidate-native.json): 8/8 passed. The helper read back the `help` alias, lookup and search returned the same local model ID, and all five controls passed. Both helpers stopped cleanly.
- [Stock CLI unit tests](stock-unit.log) and [candidate CLI unit tests](candidate-unit.log): 2/5 and 5/5 with controlled RPC on Mac arm64. [Adjacent search tests](search.log) passed 5/5. [Composition with #1081](combined.log) passed 10/10 parser and path cases.

The [native fixture](case.py) uses the released standalone helper under `/artifacts/btx-0.34.18`, the client under `/quickstart`, and a disposable 10-byte SafeTensors model. To run the maintained CLI test, use `python3 test/util/modelnet_cli_argv_test.py -v`. No peer network, alias restart persistence, bundled node-managed helper or native x86-64 host was tested.
