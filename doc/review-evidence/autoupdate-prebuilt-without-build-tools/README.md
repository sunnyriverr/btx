# autoupdate: defer build tools until a source build is needed

Base `9bd47ea80070612eda68f838e0b680f0ac579592`. Candidate `a71bd47e2fc88ade19b13aa2f1883654af3f826b`.

macOS ARM64, Python 3.12.12. Both new tests failed on stock and passed after the change using the same PATH without build tools. A valid prebuilt installed and the selected fixture process passed the health probe. A wrong digest was refused before the source-tool diagnostic, with the previous active link and both processes preserved. All 23 existing portable updater controls passed on the candidate.

From the campaign directory run python3.12 -B matched_updater_cases.py TREE/test/functional/feature_autoupdate_installer.py for stock and candidate. The existing portable scenarios run through existing_updater_controls.py with fixture-only BTX_MIN_FREE_GB=0. Both launchers call the maintained test file’s functions.

The real updater shell processed a disposable local tarball and its actual SHA-256. Signature verification, daemon and RPC were simulated. The fixture used real local process stop/restart. Official archives, native BTX, real signing, a real source build and the optional macOS compiled identity case were outside the run.

- [stock-baseline.log](stock-baseline.log)
- [candidate-matched.log](candidate-matched.log)
- [stock-controls.log](stock-controls.log)
- [candidate-controls.log](candidate-controls.log)
