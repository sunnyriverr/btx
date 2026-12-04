# Atlas quote request identity

On `release-0.34.18` at `e9efdc52013879524c12dd68edcfbd7237255405`, an Atlas requester can read quotes for request A, then edit the field to B and still see A's provider and terms. If the first read is in flight, finishing it after the edit populates A's rows under B before a second read starts. The Atlas user guide directs requesters to use Quotes to compare the provider and terms for the chosen request. [User guide](https://github.com/btxchain/btx/blob/e9efdc52013879524c12dd68edcfbd7237255405/doc/swapnet/ATLAS_USER_GUIDE.md#buy-or-sell-btx)

The fix clears the prior read result when the effective request ID changes, and the read completion applies only if the ID and refresh generation still match. Editing does not start a read. Explicit refresh reads the chosen ID and renders its result. Changing only surrounding whitespace still refers to the same ID, and a refresh of that ID updates the terms normally.

## Matched check

macOS 26.7.3 ARM64, Node.js 24.13.0. Run from the repository root with the same added test on both trees:

```sh
node --test gui/atlas/tests/swapnet-quote-request.test.mjs
```

- Stock passed 1/3. The two ID-change cases both failed because the first provider remained visible or appeared after the edit.
- Candidate passed 3/3 with zero skips. Both ID-change cases removed or ignored the first result. The second explicit read rendered the second provider and its exact terms. The same-ID refresh control passed on both versions.

The tests exercise the actual Atlas workspace through the repository's test DOM and a scripted read bridge. They never click Preview or submit any operation. The fixture checks there were no prepare or execute calls. No native app, daemon, wallet, or funds ran. The published stock log shortens the checkout path.

[Stock result](public-before.log) · [Candidate result](after.log)
