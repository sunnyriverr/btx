# release: pass Windows runtime inputs through the local cutter

macOS ARM64 with Python 3.12.12. Stock rejected the runtime flags. The same cutter-to-package-to-collector fixture passed after the change and matched the Python DLL, OpenMP DLL and licence bytes in the ZIP. Missing Python or OpenMP still failed. All seven cutter and 13 downstream runtime tests passed.

The release scripts, archive gate, manifest and ZIP were real. The Windows PE and runtime inputs were synthetic. Native Windows execution, real release signing and live GitHub publication were outside the test.

Base is [328acef6](https://github.com/btxchain/btx/commit/328acef6e3d9cfd8607e89fe70be5206a9720ee4). Run the same regression with `python3.12 -B test/util/cut_local_release_test.py -v` from the stock or patched tree. The added test is applied identically to both trees.

[before.log](before.log) · [after.log](after.log) · [runtime-controls.log](runtime-controls.log)
