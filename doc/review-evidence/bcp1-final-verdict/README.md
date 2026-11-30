# BCP/1 final reporting on macOS ARM64

The unmodified shell wrapper returned 1 after the test child printed all fourteen rows and then exited 5. Its last stdout line still read `14/14 PASS`. The candidate keeps the nonzero exit, records the row count and ends stdout with `BCP/1 certification FAILED`.

| Simulated child | Final candidate verdict | Wrapper exit |
|---|---|---|
| All rows, exit 0 | PASSED | 0 |
| One row missing, exit 0 | FAILED | 1 |
| Skip, exit 77 | SKIPPED | 77 |
| All rows, exit 5 | FAILED | 1 |

The maintained regression ran against the stock and patched wrapper with the same pinned row definitions. Three stock verdict checks failed and the skip control passed. All four candidate checks passed. Run `python3 contrib/bcp1/test_run_certification.py -v` from a checkout of the proposed commit. The test runs Bash, substitutes a temporary transcript-producing child, and confines cleanup. It exercises terminal output, diagnostics and exit status. A real custody certification, wallet, signer, and native daemon were outside this test.
