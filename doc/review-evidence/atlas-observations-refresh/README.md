# Evidence: `atlas-observations-refresh`

- **Base commit:** `12d49e6a57db4233223b1e1587ab4bb709ec5969` (`release-0.34.18`)
- **Candidate head:** `d9a4f4cd79f2b0b448a0ef72dd7f0086c330c6f6` (`agy/atlas-observations-refresh`)
- **Platform:** macOS (`arm64`), Node.js (`node --test`)

## Retained Raw Logs

- [stock.log](./stock.log) — Prospective stock run on `12d49e6a` (`1/4 passed, 3 failed`: single-pass control passes; concurrent `observationView` refresh duplicates panels/sync-lines (`panels=7 syncLines=2`), `activityView` overwrites fresh audit with late stale reply, and `helpPanel` renders missing/non-string reply as valid `"Native help"`).
- [candidate.log](./candidate.log) — Matched candidate run on `d9a4f4cd` (`4/4 passed, 0 failed`).
- [stock-suite.log](./stock-suite.log) — Existing Atlas suite on stock `12d49e6a` (`235/235 pass, 0 fail`).
- [candidate-suite.log](./candidate-suite.log) — Full Atlas suite including `gui/atlas/tests/observations-refresh-help.test.mjs` on `d9a4f4cd` (`238/238 pass, 0 fail`).
