# faststart: keep the previous install when requested helpers are missing

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `8f776ad5f0649c8a0b16acfd57c06d73cf5a6ba4`.

macOS ARM64, Python 3.11.14 and pytest 9.2.0. Stock removed the previous launcher both with a missing service bootstrap helper and with an incomplete mining pair. The candidate preserves and executes the old launcher in both cases. A valid install still works, including a surviving later PATH helper and a complete bundled mining pair. All 40 installer tests and 49 subtests passed.

Run the same test file on both trees with Python 3.11.14: `python3 -m pytest -q -p no:cacheprovider test/util/btx_agent_setup_test.py`. Composed run applies both patches at the base and invokes those two test files together.

Official release archives, real daemon startup and Windows PATH behavior. The test uses the actual installer, checksummed disposable archives and inert helper files.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
- [composed.log](composed.log)
