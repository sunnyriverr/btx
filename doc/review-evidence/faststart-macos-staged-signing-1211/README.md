# faststart: keep the previous install if required Mac signing fails

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Tested source candidate `262ca9e9fffe0af657f803e47a4b926b1bdd1c58`.

Mac ARM64, Python 3.11.14. Stock removed the original in three injected signing failures. The patch preserved and executed the old launcher for both wrapped payload failures and the direct CLI failure. All 41 installer tests passed. A native healthy fixture verified signatures and launched both tools after relocation. A composed run with #1330 passed the installer suite and its two dedicated controls.

The failure cases used stubbed codesign results and fixture archives. The real codesign check used copied system fixture executables. Official Mac release archives, native BTX daemons and Developer ID notarization were untested.

## Evidence

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
- [native-final.log](native-final.log)
- [composition-final.log](composition-final.log)
- [pr1330-controls.log](pr1330-controls.log)
