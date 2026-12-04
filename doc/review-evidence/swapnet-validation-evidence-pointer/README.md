# SwapNet qualification evidence pointer

The `getswapvalidationinfo` read and Implementation Status guide direct operators to `evidence/VALIDATION_REPORT.json`. Atlas uses that read in its SwapNet Validation card. The published Linux CPU archive lacks the named report. The fix points to the maintained testing and release guide in the matching source tree, which records qualification requirements and links scoped receipts. The read preserves its existing fields, both versions and the explicit non-certification indicator.

- **Artifact control.** Enumerated 876 members of the retained v0.34.18 Linux x86-64 CPU archive with SHA-256 `2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50`. Found the packaged daemon at `btx-0.34.18/bin/btxd` and zero `VALIDATION_REPORT.json` entries. The testing guide is also outside the archive. The archive's source release commit `12d49e6a57db4233223b1e1587ab4bb709ec5969` still names the missing report. [Inventory output](archive-inventory.log) · [Release source](https://github.com/btxchain/btx/blob/12d49e6a57db4233223b1e1587ab4bb709ec5969/contrib/swapnet/swapnet/application.py#L395-L397)
- **Read comparison.** On macOS 26.7.3 arm64, CPython 3.11.14, the same pytest file invoked the actual Python Application read with temporary SQLite inputs. Stock `77dc086c` passed 6 existing cases and failed the new evidence-pointer assertion. The candidate passed all 7 with zero skips. The repaired RPC returns the existing guide path in the matching source tree and still marks observations as non-certification. [Stock log](before.log) · [Candidate log](after.log)
- **Guide control.** The stock Implementation Status text names the missing report. The candidate's link resolves to the existing qualification guide in the repository. [Link check](guide-link.log)

Reproduce the read check from `contrib/swapnet` with the repository's test dependencies installed. Use the same added test with stock and candidate code.

```sh
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
  python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_validation_info.py
```

The official compressed artifact was inspected without extraction or execution. No native daemon, Atlas GUI, deployment or release qualification test ran. #751 added the existing build version and #768 identified the missing report while cleaning up earlier guide references. [#751](https://github.com/btxchain/btx/pull/751) · [#768](https://github.com/btxchain/btx/pull/768)
