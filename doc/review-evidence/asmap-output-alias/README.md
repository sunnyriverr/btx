# Preserve the input when conversion names the same output

Stock lost the input bytes in four cases across encode and decode. On the candidate all four cases returned a same-file diagnostic and preserved the original bytes. Both distinct-file and standard-stream round trips returned the original map. A redirected regular input also remained unchanged when the named output referred to it.

## Reproduce

Use the release base `12d49e6a57db4233223b1e1587ab4bb709ec5969` and the candidate `41be52b430338b5cd8a0b0aa1f9e3973802b499e` from PR branch `codex/asmap-output-alias` on sunnyriverr/btx. In a disposable checkout of each revision, copy the candidate's regression file into the same path before running the command. On the base, its new regression fails. On the candidate, the command passes.

```sh
python3 contrib/asmap/test_asmap_tool.py -v
```

Regression file: `contrib/asmap/test_asmap_tool.py`. The observed macOS results are in [results.json](results.json). Tests used temporary local files and a synthetic ASMap. Windows, the node's ASMap loader and live peer behavior were outside this test. Shell redirection that truncates a file before launching the program is outside its control.
