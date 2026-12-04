# Atlas SwapNet lookup forms

On `77dc086c46f13b66af9fdc5a4430f3fb6d64e494` all three advertised lookup controls displayed the generic approval form and failed the read-action assertion. Policy editing already displayed the expected approval action. The candidate correctly sent the filtered offer request, caller-status read, and inspection request through the scripted read bridge. Each returned and displayed the provided result. Zero prepare or execute calls in all three read cases. Policy editing still displayed the approval action.

On macOS ARM64 with Node.js 24.13.0, run from the repository root:

```sh
node --test gui/atlas/tests/swapnet-read-lookups.test.mjs
node --test --test-name-pattern='schema and generated catalogue agree' gui/atlas/tests/recovery-export.test.mjs
```

The same first command passed 1/4 stock and 4/4 candidate, with zero skips. The format parity control passed on the candidate. The test drives the real Atlas view and form using the supplied test DOM. There is no native app, node, valid invitation, wallet or funded trade in the fixture. Home paths in the public stock log are shortened.

[Stock](public-before.log) · [Candidate](after.log) · [Catalogue parity](sync.log)
