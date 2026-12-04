# swapnet: reject the BTX compatibility alias before starting a Bitcoin lab

Release source `e9efdc52013879524c12dd68edcfbd7237255405`. Candidate `778217b1c038fc0a504fbcd02020accd51d8509f`.

macOS ARM, Python 3.11. The lab tests went from 16/17 to 17/17. In a separate CLI subprocess, stock started the recording executable and created the directory; the candidate rejected the alias before either action. A distinct explicit executable still reached startup. All 18 lab tests passed with #1120 applied. With both [#1120](https://github.com/btxchain/btx/pull/1120) and [#1131](https://github.com/btxchain/btx/pull/1131) applied, all 22 lab tests passed.

From contrib/swapnet with the declared test extras, run python -m pytest -q tests/test_qualification_lab.py. For the stock comparison use the same test file on the base. The separate CLI check used disposable executable fixtures that intentionally exit at first launch.

No new daemon startup, wallet funding, settlement, Windows or Linux run. The guard detects the same underlying file. It does not identify independent binary copies.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [cli-launch.log](cli-launch.log)
- [composition.log](composition.log)
- [independent.log](independent.log)
- [neighbors.log](neighbors.log)
