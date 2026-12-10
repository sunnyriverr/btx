# modelnet: keep machine JSON replies readable under ASCII

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `a8c0d99eba14b8d869413d3be0211891b30ad30c`.

macOS ARM64, Python 3.9.6, actual `btx-model` subprocess with simulated replies over a disposable Unix socket. With `PYTHONIOENCODING=ascii`, stock returned incomplete JSON for a Unicode model name, checkout path and IO diagnostic. The candidate preserved the exact parsed values and the original nonzero helper-error verdict. All five matched tests and all 45 adjacent CLI tests passed.

Run `python3 -B test/util/modelnet_cli_json_locale_test.py -v` with the same test on each tree. Compare the code status, newline, parseable payload, exact string values and successful ordinary mode.

No native helper, real model processing, system locale change, Windows run or full suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [adjacent.log](adjacent.log)
