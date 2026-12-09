# windows: verify the selected build configuration

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `5dedc55c74416d09ec7aa11742261660dbe42b32`.

PowerShell 7.5.4 on macOS ARM64, using the real resolver and four real call-site expressions against disposable files laid out as Visual Studio outputs. Stock chose stale flat files for Debug, stale Release files for RelWithDebInfo, and accepted stale Release when Debug was absent. The same test selected each requested pair and refused missing Debug after the patch. Clean Release remained valid. The same test recorded 13 incorrect path or forwarding checks on stock and zero after the repair.

With PowerShell available, run `pwsh -NoProfile -NonInteractive -File test/util/build_btx_windows_config_test.ps1` using the same test on both trees. The test invokes the resolver and call-site expressions parsed from the source without launching build tools or a daemon. The run used the official ARM64 v7.5.4 archive with SHA-256 `3aaadd7ca62f1e4dbe59145b6af24e926d61f8da8a4782bc535e500c184135f0`.

No native Windows/MSVC build, real BTX executable or regtest launch, custom CMake output overrides, optional wallet or backend output, official package, or full suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
