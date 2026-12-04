# Atlas SwapNet diagnostics stop after departure

The Atlas application already disposes the SwapNet workspace when navigation replaces its view. The separate, outer SwapNet status gallery kept processing responses and issuing the rest of its eleven native observation calls after cleanup or a connection change.

The fixture delays the first outer diagnostic, lets the child pane settle, performs application cleanup or changes the bridge connection epoch, then releases the old reply. Stock dispatches ten further calls in each case (seven total calls before departure, seventeen after). The candidate dispatches no further requests and does not publish the obsolete reply. A healthy gallery still shows a warning for an isolated bootstrap failure, renders the last successful diagnostic, and re-enables Refresh.

The fix retires the outer gallery in the existing cleanup hook and checks the starting connection epoch after every settled reply before continuing. Already-issued native requests still complete. There are no changes to the inner workspace, native concurrency limit, RPC transport, review controls, or authorization.

Exact source base: `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, branch `release-0.34.18`. Platform: macOS 26.7.3 ARM64, Node.js v24.13.0. On each revision, from `gui/atlas`, run:

```sh
node --test --test-reporter=spec tests/swapnet-workflow.test.mjs
```

The existing Atlas workflow tests use the production renderer and Bridge with scripted native replies and a fake DOM. The stock run had 21 passes and two departures fail. The candidate had 23 passes, no failures, and zero skips. The healthy control passed on both. [Stock log](before.public.log) · [Candidate log](after.log)

In a disposable copy of the same exact candidate, apply only the tracked diff from open [#1099](https://github.com/btxchain/btx/pull/1099) at `86c2318de9dd497d0e2c3ebc8672c483b87ab3bd`. Then, from `gui/atlas`, run:

```sh
node --test --test-reporter=spec tests/swapnet-workflow.test.mjs tests/swapnet-refresh-navigation.test.mjs
```

The patch applied cleanly and all 30 tests passed with zero skips. This checks compatibility with #1099's separate active-workspace refresh behavior. Neither run exercised packaged Atlas, a real native node, network latency, or slot contention. [Composition log](composition.log)

Changed tracked paths are `gui/atlas/web/views/swapnet.js` and `gui/atlas/tests/swapnet-workflow.test.mjs`. Exact base site-count command is `git grep -nF 'app.cleanup=()=>{workspace.dispose();' 77dc086c -- gui/atlas/web/views/swapnet.js` (one).
