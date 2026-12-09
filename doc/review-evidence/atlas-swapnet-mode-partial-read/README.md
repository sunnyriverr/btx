# atlas: retain SwapNet discovery mode during diagnostic failures

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `d2ed6324a107f59418360495351338048107a185`.

On macOS ARM64, Node 24.13.0 ran the actual renderer with scripted RPC replies. Stock passed 6/7. The patch retained both active and paused discovery when readiness failed and passed all 23 focused and adjacent checks, all 355 renderer tests and 13 static checks.

Run `node --test tests/swapnet-discovery-observation.test.mjs` from `gui/atlas` on both renderer versions. The fixture uses scripted native read replies and an inert DOM.

- [atlas-stock.log](atlas-stock.log)
- [atlas-candidate.log](atlas-candidate.log)
- [atlas-renderer.log](atlas-renderer.log)
- [atlas-static.log](atlas-static.log)

## Limits

Native Atlas window, published installers, real peer discovery, and live swap settlement or recovery.
