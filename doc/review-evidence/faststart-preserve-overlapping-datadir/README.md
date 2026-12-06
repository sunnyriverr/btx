# faststart: preserve the data directory during forced replacement

Base `885438bafbb1b8d942ccb13bd8d5da8378be6fe7`. Candidate `7ccc33b00ad835cda79564fa9e98581d4d2d6bef`.

macOS ARM64 with a disposable archive and a stubbed bootstrap. The same two tests exposed five risky layouts on stock and passed after the change. The stock outward symlink case lost the path while retaining the external data bytes. Both safe layouts passed before and after. The patched utility suite passed 40 tests.

Run the two named tests in the paired logs with python3 test/util/btx_agent_setup_test.py, then run the whole file for the utility controls.

The full daemon, cross-platform filesystems and data paths overridden via downstream passthrough arguments are outside this fixture.

- [before-matched.log](before-matched.log)
- [after.log](after.log)
- [controls.log](controls.log)
