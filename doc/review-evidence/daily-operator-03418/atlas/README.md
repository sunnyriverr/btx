# atlas: distinguish a quote refusal from a pending response

The Quotes view showed a provider’s refusal and simultaneously told the requester to wait for a reply. Suppress that advice when the response contains a decline. Refresh and previews from other providers stay available.

On macOS ARM, the same five Node tests gave 4/5 on stock and 5/5 with the fix. The new case covers pending, declined, quoted and mixed responses in the real view using a simulated DOM and read bridge. No native app, signature check or funded trade was exercised.

The real view received the same request ID in each of the four refreshes. The product returned no prepared operation. Node.js 24.13.0 ran the maintained Atlas market test file.

## Reproduce

From a clean checkout at `ec77bf7c9d4211e247b016b5e2939613e684630f`, set `evidence` to the absolute path of this evidence directory. Run each line separately so that an expected stock failure does not stop the comparison.

```sh
git apply --include=gui/atlas/tests/swapnet-market.test.mjs "$evidence/change.patch"
node --test gui/atlas/tests/swapnet-market.test.mjs
git apply --exclude=gui/atlas/tests/swapnet-market.test.mjs "$evidence/change.patch"
node --test gui/atlas/tests/swapnet-market.test.mjs
```

Recorded outputs: [before.log](before.log), [after.log](after.log). Paths in logs are abbreviated.
