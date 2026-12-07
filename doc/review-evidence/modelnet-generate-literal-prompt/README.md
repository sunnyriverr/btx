# modelnet: preserve literal opening punctuation in generation prompts

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `7ba638ce7f8dea4212f9891289317bfe4bc03607`.

Mac ARM64, Python 3.9.6. The same nine test methods failed on the two punctuation subcases before any RPC and passed after the fix. Ordinary text, array text, JSON options including Unicode padding, explicit prompts and missing-prompt diagnostics passed. All 23 standalone CLI tests and 49 with #1179, #1256, #1257 and #1264 applied passed.

Run `python3 test/util/modelnet_cli_argv_test.py -v`. Copy the same regression file onto the pinned stock tree for the baseline.

The CLI runs its real argument handler against a mocked RPC boundary. No helper transport, model execution, or packaged build ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
