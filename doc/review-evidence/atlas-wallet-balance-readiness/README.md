# atlas: show wallet balance readiness in Overview

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `e59abf0bc35dca959d54f0bab80ac31c5fd2f8fd`.

On macOS ARM64, a disposable wallet on retained node `6cec29758fc9388515a1fa90d6c9cd4992d5aae9` returned a real ready zero. The matched renderer probe passed 2/5 on stock and 5/5 on this patch, including synthetic incomplete and stale states. All 356 Atlas renderer tests and 13 static checks passed.

The real getbalances sample used a new disposable wallet. The renderer used that result for the ready case and changed status fields in memory for incomplete and stale cases.

- [ready-producer.log](ready-producer.log)
- [native-ready.json](native-ready.json)
- [ready-stock.log](ready-stock.log)
- [ready-candidate.log](ready-candidate.log)
- [js-candidate.log](js-candidate.log)
- [static-candidate.log](static-candidate.log)

## Limits

Live incomplete scan or wallet restoration, native Atlas window, installed release, and Linux or Windows.
