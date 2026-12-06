# swapnet: negotiate provider catalog pages

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `0e08c00c7533bdfb44f4e4aae69851c257345783`.

Mac ARM64 native regtest on 0e08c00. The same Python application fixture reached 32/36 on stock and 36/36 after. The candidate covered cursor retry with a fresh token, exact-page termination, downstream legacy relay and route relearning. The focused and adjacent Python cases passed 41 tests. Native upgraded peers found all 36 exact signed adverts in 38.51 seconds. Stock requester and stock responder cases each found both adverts. CLI matched RPC, no swaps or chain state changed during discovery, and all seven daemon processes shut down cleanly. The existing offer paging, hello, and provider pacing proposals applied cleanly together. That local composition passed 23 cases with one test-only adapter in the #1182 fixture to ignore the newly scheduled legacy request. The broad run left eight timestamp-capacity failures also reproduced on stock and one skip. The 47 initial socket-permission failures cleared when the local socket modules ran with loopback enabled.

On both revisions, copy the maintained test_provider_pages.py to a neutral directory and select the 36-record convergence case with the appropriate source root and test helpers on PYTHONPATH. From contrib/swapnet, run python -B -m pytest -q -p no:cacheprovider tests/test_provider_pages.py tests/test_bootstrap_status.py tests/test_market_application.py tests/test_service.py tests/test_public_market.py on the candidate. The native receipt used exact saved stock binaries for both mixed-version directions, plus a targeted btxd/btx-cli build of the candidate. See the receipt for exact hashes and scope.

Native interrupted-reply timing, continuously changing catalogs, mainnet, settlement, and platforms other than macOS ARM64. The mixed-version cases exercise the legacy small catalog.

- [before.log](before.log)
- [before-final.log](before-final.log)
- [after.log](after.log)
- [composition.log](composition.log)
- [native-build.json](native-build.json)
- [result.json](result.json)
- [suite-qualification.json](suite-qualification.json)
- [loopback-controls.log](loopback-controls.log)
- [timestamp-stock.log](timestamp-stock.log)
- [composition-stock-fixture.log](composition-stock-fixture.log)
