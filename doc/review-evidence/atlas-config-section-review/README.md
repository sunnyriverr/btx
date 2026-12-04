# Atlas configuration section selection

The Settings view now reads the chosen section of the previously selected config file before showing that section's inputs. Review stays disabled during the read. A completed read can populate the form only if it matches the current selection and the latest request. Review forwards the section and digest from the displayed snapshot through the existing native configuration interface.

On stock, opening Global then selecting regtest left the Global value visible. Editing that value and clicking review sent the Global section and its digest to the fixture bridge. The late-response regression also failed on stock because changing the selector never requested either section. The ordinary Global workflow and the existing help test passed. The candidate passed all four tests and an additional 22 Atlas presentation and Qt parity checks, with zero skips.

## Tested scope

BTX `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, macOS 26.7.3 ARM64, Node.js 24.13.0. The paired command from the campaign's settings directory is `/bin/sh exercise.sh`, which runs `node --test --test-reporter=spec tests/settings-help.test.mjs` from `gui/atlas`. The maintained tests run the actual settings JavaScript view against an in-process DOM and a scripted native bridge. The arbitrary distinct digest sentinels verify exact forwarding of the reply's digest. There were no native Atlas interactions, actual file changes, approval actions or full release checks.

[Stock](before.log) · [Candidate](after.log) · [22 additional controls](adjacent.log)

Only `gui/atlas/web/views/settings.js` and `gui/atlas/tests/settings-help.test.mjs` changed. The candidate uses the existing native config read command and preserves the existing native approval and file update.
