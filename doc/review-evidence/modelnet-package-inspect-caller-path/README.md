# modelnet: inspect the package selected by the CLI caller

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `e05f041fe31156366264dd7318926360b4d3375f`.

macOS ARM64. The stock and candidate CLIs inspected two tracked unsigned regtest package vectors under the same filename in different directories. Using the same retained native `cbf65894` helper, both returned PASS but stock reported the helper’s collection-package ID (`f5bd8d6e…`), while the patched CLI reported the caller’s model-package ID (`73e72380…`). The identical maintained client test also matched the exact selected file digest. Its absolute path, hex and missing-file controls passed.

Run `python3 -B test/util/modelnet_cli_package_path_test.py -v` using the repository’s tracked model-agent and collection-agent vectors. The matched supplemental native comparison used the retained macOS helper SHA-256 `ec92facce2c381daa59c4ddabafc9d3f7a7d69d2b44279c3014df50712acf200` in a disposable regtest directory with Unix RPC only.

No current-release helper rebuild, package import, trust verification, remote peer call or Windows run. The native helper was older than the tested client source.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [native-pair.log](native-pair.log)
