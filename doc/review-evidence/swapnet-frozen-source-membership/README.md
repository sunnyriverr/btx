# build: regenerate embedded SwapNet sources after module removal

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `0632fa129c6f3d0342992dda41218f246e11d95c`.

On macOS ARM64 with CMake 4.4.3, Python 3.11.14, Ninja 1.13.2 and GNU Make 3.81, ran the real SwapNet CMake module and Python generator through an isolated target that builds only the header. Stock detected the removal but kept the deleted module on both build tools. The patch reproduced the original clean header on both. Addition, content edit and no-op controls passed on both. The same checks also passed with #1329 applied and Python using US-ASCII.

Run `python3 contrib/swapnet/qualification/test_frozen_source_build.py` from the source tree with the configured Python and CMake toolchain. For the stock comparison copy only the new test onto the named base. The test uses placeholder translation units to configure the exact CMake module and runs only the production custom header target. The Make case separates edits by whole-second ticks to accommodate older timestamp handling.

## Raw results

- [stock-matched.log](stock-matched.log)
- [candidate-matched.log](candidate-matched.log)
- [compose-1329.log](compose-1329.log)

## Limits

Full BTX engine build/link, native node startup, Windows, Linux, and published packages.
