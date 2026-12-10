# test: verify the default ModelNet URI handler

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `0e61a99aae8119b387793ee23f31beec6413c872`.

On macOS ARM64, ran the exact shell smoke and installer against isolated XDG directories with btx-open, MIME and elevation shims. Stock passed both missing-utility and wrong-default cases. The patch rejected both. The correct-default case still reached both fake elevation controls and the final PASS.

Place the two referenced shell scripts under `stock/contrib/modelnet/` and their candidate counterparts under `candidate/contrib/modelnet/`. Run `python3 uri_cases.py stock` and `python3 uri_cases.py candidate` from scratch. Both scripts must be executable. The harness supplies an isolated PATH and XDG state.

## Raw results

- [final-stock.log](final-stock.log)
- [final-candidate.log](final-candidate.log)

## Limits

Real Linux desktop registration and app launch, native btx-open behavior, and actual privilege escalation.
