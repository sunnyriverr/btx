# swapnet: recover firm offer capacity after a pre-quote verifier refusal

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `d181b57793997c748aaf15b473d5027c4aab0a61`.

macOS ARM64 with Python 3.11. The real Python market and SQLite used a simulated temporary verifier refusal. On stock the same live offer could not quote after reopen. On the patch it returned a single healthy quote at 197 net atoms. The signed slot survived a later refusal, and the separate durable unsigned quote stayed identical and signed the same terms on retry. Both matched tests passed after the change and 42 adjacent tests with 2 subtests passed.

Run test_market_application.py filtered to the two firm_slot_verifier_refusal cases on matched code, then the related market and public-offer tests. Exact commands and controls are in the logs and report.

The fixture simulates peer callbacks, signing and chains. Native funded settlement and public peer behavior are outside this run.

- [before.log](before.log)
- [after.log](after.log)
- [controls.log](controls.log)
