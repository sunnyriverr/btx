# mining: keep the RPC loop running through cookie rotation

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `ec49b5ea0b3b11341617fd06ca4689beca9b6106`.

macOS ARM64 Python with the actual keepalive subprocess and a disposable localhost response fixture. The same test stopped the stock loop at the first refresh with and without the strict backend check. The candidate process continued in both cases and reached a successful fixture response with the replacement cookie. All five test methods passed, including existing explicit-cookie, rotation and configured-credentials cases. A strict backend mismatch made no generation request, and missing startup credentials still exited before any request.

Use the same revised `test/util/mining_rpc_cookie_restart_test.py` in both source trees and run `python3 test/util/mining_rpc_cookie_restart_test.py -v`. Both use the real Python loop; the temporary HTTP endpoint returns inert synthetic verdicts. Public logs normalize temporary paths.

No real daemon, mining, wallet, live network, native Linux or Windows, official package, or full suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
