# faststart: preserve cached assets on a failed refresh

Baseline `release-0.34.18` at `e9efdc52013879524c12dd68edcfbd7237255405`.

`python3.11 test/util/btx_agent_setup_test.py -v`

macOS 26.7.3 ARM64 and CPython 3.11.14. The stock helper overwrote the original file in both the interrupted-read and wrong-digest subtests. The candidate preserved the original bytes and removed all staging files in both. A later successful refresh installed its verified replacement. All 38 test methods passed with zero skips.

- [Stock revision with the regression fixture](before.log)
- [Candidate with the same regression fixture](after.log)

The failed HTTP read was injected and the checksum case used local fixture files. No live installer run, daemon startup, or wallet operations were performed. The separate checksum and signature downloads are outside this helper.

The stock traceback uses repository-relative paths. Test output otherwise retains the original result.
