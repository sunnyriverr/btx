# test: use the selected ModelNet build for the URI smoke

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `5da453e05faafe31d66669163c0baaef9a006bc8`.

On macOS ARM64, ran both actual launchers through the adopted URI smoke and shell installer using controlled preview, MIME and elevation commands. Stock failed with only BIN and accepted a stale btx-open with conflicting BIN_DIR. The patch used the selected preview tool in both modes and propagated its failure. BIN_DIR-only and default controls passed both variants.

Place each revision's two launchers under `stock/contrib/modelnet/` or `candidate/contrib/modelnet/`. Put the exact current e2e-os-handler.sh and install-os-handler.sh in both folders. Make all four scripts executable. Run `python3 launcher_cases.py stock` and `python3 launcher_cases.py candidate` from fresh scratch.

## Raw results

- [final-stock-native.log](final-stock-native.log)
- [final-candidate-native.log](final-candidate-native.log)

## Limits

The fixture replaces unrelated suite jobs and desktop tools. No complete suite, real Linux registration or GUI launch was run.
