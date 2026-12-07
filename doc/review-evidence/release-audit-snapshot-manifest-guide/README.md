# docs: generate the FastStart manifest for an audited snapshot

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `e4389997653c173c934de708e8c47779cd793ec6`.

Mac ARM64, Python 3.9.6. The public 9,202,471-byte snapshot matched Jarek’s reported SHA-256. FastStart refused the raw receipt with `No snapshot entry found for chain 'main'`. The documented generator emitted a manifest that both the stock FastStart parser and collector snapshot-input validator accepted for the same snapshot bytes and checksum. The manifest’s height, block hash, txoutset hash, chain transaction count and shielded pin matched the RPC reply. All 33 existing generator and FastStart utility tests passed.

Use the exact 1ad5770a checkout for stock and the PR head for candidate. Download Jarek’s two linked files into an `inputs` directory. Run `python3 verify-handoff.py stock STOCK_CHECKOUT inputs` and `python3 verify-handoff.py candidate CANDIDATE_CHECKOUT inputs`. The first deliberately returns 1 after the observed reader error. The replay verifies the bytes and uses an offline CLI stand-in for the dump request.

The generator replay used the public bytes and offline RPC receipt. No node, native snapshot load, chain validation, signing or publication of a release ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [unit.log](unit.log)
- [verify-handoff.py](verify-handoff.py)
