# modelnet: return plain text from local GGUF generation

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `1ceb66100f072a841456ff441140b60f2f3c2b33`.

On macOS ARM64, llama.cpp b13132 and the SHA-verified Stories260K GGUF returned interactive UI on stock and nonempty clean text with the patch. Direct completion also returned clean text. The matched adapter units went from 2/4 to 4/4 and kept legacy arguments and structured failure handling.

With the pinned archives and adapter source, run `python3 inputs.py`, then `python3 native_cases.py stock` and `python3 native_cases.py candidate`. Put complete changed sources in the matching subdirectories. Run `python3 unit_compare.py stock -v` and the candidate variant with the same candidate unit test. This is a reconstruction recipe for the observed logs.

## Raw results

- [inputs.log](inputs.log)
- [backend-flags.log](backend-flags.log)
- [final-stock-native.log](final-stock-native.log)
- [final-candidate-native.log](final-candidate-native.log)
- [final-stock-unit.log](final-stock-unit.log)
- [final-candidate-unit.log](final-candidate-unit.log)

## Limits

Native ModelNet daemon and direct C++ generation, other llama.cpp releases, multipart models, quality and GPU inference.
