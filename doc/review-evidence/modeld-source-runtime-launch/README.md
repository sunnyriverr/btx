# modelnet: launch a source-built helper with its OpenSSL prefix

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `f813f5d0d56cbea1179c43f73dc0e0c813bbfdbc`.

macOS ARM64 Bash 3.2 with disposable Linux-like source and bundle layouts. Stock failed before running the source-build recorder. Candidate handed the intended executable its prefix lib or lib64, OpenSSL executable, unchanged argv and exit status. The packaged sibling and executable override controls passed, and explicit bare names do not fall back to PATH. All four launcher tests passed.

Run `python3 test/util/modelnet_run_modeld_test.py -v` against both script revisions with the same tests. The actual Bash wrapper runs inert executables in disposable source and bundle layouts. Published verdicts normalize temporary paths.

No native Linux dynamic-loader execution, PQ1 connection or cryptographic qualification, official package run or full repository suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
