# Applying an AssumeUTXO report while preserving release metadata

The exact `release-0.34.18` input at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` has 29 mainnet snapshot entries. Applying the same synthetic report on a disposable copy produced 13 entries on the original tool, including the new one. It silently dropped 17 existing entries. The corrected tool produced 30 entries and preserved the entire original file byte for byte outside the new entry. A second `--check` passed. The corrected tool also refused a same-height write without `--replace-existing` and rejected an unsupported entry while leaving the input intact.

The fixture only tests the Python release helper. The synthetic pin belongs to the temporary test and is never placed in a repository or passed to a node. To reproduce the maintained suite, run `python3 test/util/apply_assumeutxo_report_test.py` from a checkout of the PR. The separate CLI check uses the exact release source and calls the ordinary `--report` workflow with throwaway copies. The observation script contains the disposable fixture and expects the same stock/candidate directory layout.

[Original CLI result](stock-cli.json) · [Candidate CLI result](candidate-cli.json) · [Original suite](stock-unit.log) · [New cases on original tool](stock-regression.log) · [Candidate suite](candidate-unit.log) · [CLI fixture](check.py)
