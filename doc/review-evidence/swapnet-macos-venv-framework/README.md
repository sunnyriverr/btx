# release: stage the macOS Python framework from a virtual environment

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `873e197af51b9e0c43c7fee323c8d4e6cb3ae7aa`.

macOS ARM64, Homebrew CPython 3.15.2, cryptography 46.0.4. A native Mach-O fixture linked to that framework failed at discovery on stock. The candidate staged the framework and venv dependencies, passed the bundler's own import, dependency and architecture checks, and loaded the framework after moving the staging tree. The relocated interpreter resolved the checked dependencies inside the tree. The matched unit suite went from 9/10 to 10/10.

The fixture uses the real macOS bundler and a small Mach-O that calls Py_GetVersion. It does not use a BTX daemon. Reconstruction uses base and candidate source in `stock/` and `candidate/`, plus Homebrew Python 3.15 in `runtime/` with cryptography 46.0.4 and cffi 2.1.1. Run `runtime/bin/python -B run_component.py stock` and `runtime/bin/python -B run_component.py candidate` from a fresh scratch directory with the attached scripts. Run `runtime/bin/python -B unit_comparison.py stock -v` and then the candidate variant to exercise the same revised unit test against each product version. The harness expects Xcode CLI tools and uses ad-hoc signing inside scratch.

## Raw results

- [final-stock-native.log](final-stock-native.log)
- [final-candidate-native.log](final-candidate-native.log)
- [final-stock-unit.log](final-stock-unit.log)
- [final-candidate-unit.log](final-candidate-unit.log)
- [interpreter.log](interpreter.log)

## Limits

Complete BTX daemon or Atlas packaging, installed release, other Python versions and platforms, Developer ID signing and notarization.
