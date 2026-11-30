# Preserve the sample config when daemon help fails

Stock returned 0 for a spaced build path while omitting the known option, and returned 0 and replaced the previous sample after a child help exit of 9. The candidate wrote the option for the spaced path, propagated exit 9 and kept the previous sample byte-for-byte. Both the sample regression and the existing profile-generator suite passed.

## Reproduce

Use the release base `12d49e6a57db4233223b1e1587ab4bb709ec5969` and the candidate `dc865eeb0a04ee9f1f6e8951678a828fcd6e458d` from PR branch `codex/config-sample-recovery` on sunnyriverr/btx. In a disposable checkout of each revision, copy the candidate's regression file into the same path before running the command. On the base, its new regression fails. On the candidate, the command passes.

```sh
bash test/util/gen_bitcoin_conf_test.sh && bash test/util/gen_btx_node_conf_test.sh
```

Regression file: `test/util/gen_bitcoin_conf_test.sh`. The observed macOS results are in [results.json](results.json). The sample test used a local substitute for the daemon's version/help output. It did not build BTX, compare the full shipped option inventory, or run Windows or Linux.
