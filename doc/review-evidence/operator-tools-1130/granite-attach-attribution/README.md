# modelnet: verify the retrieved model in the attach poller

Baseline release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`. Candidate `25bdd2ca9d225c75082983def3cdbc87c44d8237`. macOS ARM64, Python 3.9.6. The fixture mirrors the existing getmodeljob and listmodels contracts in Numair’s helper.

The stock poller falsely accepted the unrelated model and rejected the target in the second position. The patched entry point passed all three test methods. Controls covered both orders, missing identities and targets, incorrect size, seeding and admission, and both supported verification fields.

To replay, check out the candidate head and run `python3 contrib/modelnet/test_granite_attach_catalog.py -v`. In a disposable checkout at the baseline, copy only that same test file into its original location and run the identical command. No external service or dependencies are required.

[Before](before.log) · [After](after.log). Limits: Helper transport, an actual model transfer, model bytes, inference, a daemon and native GPU execution.
