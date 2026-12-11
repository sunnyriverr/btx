# release: fail readiness when a required executable is missing

Release source `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `3c2af7e13a97ff99a764270380752f024ad39441`.

macOS ARM64, system Bash 3.2.57. The same readiness regression failed on stock: with the daemon missing, the wrapper exited 0 with both verdicts marked pass. After the fix it exited 1, marked both verdicts fail and logged the missing path. Canonical and legacy names, external success and the 3-second external timeout control all behaved as expected.

Run `bash test/util/verify_btx_production_readiness_timeout_guard_test.sh` in either checkout with the test patch applied. The local comparison staged the exact pinned script and executable bits for all referenced repo files, and the regression supplies disposable executable stand-ins for the built binaries.

A real daemon, mining, Linux and the full production-readiness suite were outside this check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
