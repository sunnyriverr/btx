# build: read frozen SwapNet sources as UTF-8

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `91ca7408b41227371c1ca9757fb6f5228d006fe1`.

On macOS ARM64 with Python 3.11.14 and Apple Clang 17, the exact generator was run against all 49 tracked Python modules. Stock failed before writing a header when Python selected US-ASCII, and produced different bytes in Latin-1. The patch generated the stock UTF-8 baseline in all three text profiles. The maintained regression passed, and Clang accepted a standalone C++20 translation unit including the generated header.

Use the unchanged package inputs from the base and each revision's generator in `stock/contrib/swapnet` and `candidate/contrib/swapnet`. Run the [matrix driver](verify_freezer.py) from the directory containing both trees. The Latin-1 check runs when that locale is available.

## Raw results

- [stock-regression.log](stock-regression.log)
- [candidate-regression.log](candidate-regression.log)
- [generator-matrix.log](generator-matrix.log)

## Limits

Full BTX engine compile/link, native node startup, Windows and Linux builds, and shipped archives.
