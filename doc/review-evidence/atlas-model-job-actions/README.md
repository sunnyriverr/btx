# Atlas Downloads job actions

On the release base, the catalogue-only row offered job inspection and cancellation without a job identifier. At 4329fb966f59fb08b925504deb8ecc83bad8ba99 the catalogue entry still opens its details and only actual jobs offer job operations. Inspection read the exact active job ID. The cancellation form carried that ID through to native review preparation.

A clean pinned checkout ran the normal JavaScript view with the maintained DOM fixture and a simulated node bridge. macOS 26.5.1 ARM64, Node v24.13.0. [Stock failure](before.log) and [candidate results](after.log). Two tests passed, zero skipped. No daemon, live transfer, native GUI or cancellation execution.

On a checkout containing the base and candidate commits, use a fresh working directory.

```sh
git switch --detach 4329fb966f59fb08b925504deb8ecc83bad8ba99
git restore --source=12d49e6a57db4233223b1e1587ab4bb709ec5969 -- gui/atlas/web/views/models.js
node --test gui/atlas/tests/model-transfer-job.test.mjs
git restore -- gui/atlas/web/views/models.js
node --test gui/atlas/tests/model-transfer-job.test.mjs gui/atlas/tests/downloads-refresh.test.mjs
```

The first invocation should exit 1 at the catalogue row inspection assertion. The second should exit 0.
