# Windows release package machine check

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `2ca90dacc625673f3d45d67bf2630ad4df3b65ee`.

On macOS arm64 with CPython 3.12.12, stock accepted an ARM64 CLI and a 32-bit utility in two separate Windows x64 ZIP replacements. The candidate refused both and preserved the prior archive bytes. The all-x64 and non-PE controls passed. The packager suite passed 59 tests with 2 platform skips, the Windows runtime suite passed 13, and all 7 cutter tests passed when composed with #1362.

Run `python3.12 paired.py STOCK_SOURCE` and `python3.12 paired.py CANDIDATE_SOURCE` using pip 25.3. Both roots need the release scripts and `test/util/verify_release_btxd_test.py`. The fixture invokes the real Windows ZIP producer and compares its output bytes and return status. Run `python3.12 test/util/package_release_archive_test.py` and `python3.12 test/util/bundle_windows_python_runtime_test.py` for controls. The separate cutter check uses #1362 head `fdcb563397edf98b33c3027990a4e76dab7b1124` over the candidate.

## Logs and fixture

- [verified-preflight.txt](verified-preflight.txt)
- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [stock-package-summary.log](stock-package-summary.log)
- [package-summary.log](package-summary.log)
- [windows-runtime-suite.log](windows-runtime-suite.log)
- [composition-1362.log](composition-1362.log)
- [paired.py](paired.py)

## Limits

The companion inputs were unmodified, architecture-identified Windows fixtures from pip's distlib, and the daemon was the maintained test PE. No Windows executable, GUI, wallet or live release artifact was run. This checks the native-built producer's PE Machine field.
