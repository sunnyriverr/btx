# modelnet: send dash link output to stdout

The stock tree is `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The tested product tree is `67d72d072c3b16a8d4a76a6c1041744f86cefb05`.

Same standalone CPU helper from v0.34.18 (`12d49e6a`) in separate network-disabled Linux x86-64 guests under Rosetta. Stock passed 2/4, fixed passed 4/4. Both dash forms piped into `open -` for the same resource without creating a file. The explicit stdout flag and ordinary file export/reopen passed on both. Focused CLI tests passed 4/4 and composition with #1081 and #1087 passed 14/14 on macOS arm64.

Run `python3 test/util/modelnet_cli_link_test.py` with the identical test against stock and candidate. The retained no-NIC guest recipe hosts one disposable model, pipes both dash forms to `open -`, checks neither creates a dash file, and retains the `--stdout` and named-card controls. The pinned CPU archive SHA-256 is `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`. The guest runner requires the retained local boot components.

Scope excluded node-managed helper startup, remote discovery, Windows, or native x86-64 hardware.

## Retained results and recipe

- [unit-stock.log](unit-stock.log)
- [unit-candidate.log](unit-candidate.log)
- [composition.log](composition.log)
- [guest-stock.json](guest-stock.json)
- [guest-candidate.json](guest-candidate.json)
- [native-case.py](native-case.py)
- [guest-runner.py](guest-runner.py)
