# macOS helper configure prerequisites

On native macOS 26.5.1 ARM64 with CMake 4.4.3, current release source at `d442b682` configured successfully with ModelNet enabled and an isolated CPython 3.13.11 virtual environment selected through `-DPython3_EXECUTABLE`. The selected interpreter passed CMake’s isolated import check for `cryptography`, `sqlite3` and `AESGCM`. CMake found the Python development components and generated a `btx-modeld` target.

An otherwise identical configure with the same Python version and a fresh environment lacking `cryptography` failed at the expected CMake dependency check. Seven changed shell example blocks passed syntax checking. For the Python probe, CPython came from uv. The guide's Homebrew Python installation command, GUI and Metal configurations, binary compilation and runtime were outside this check.

[Result and exact configure options](result.json) · [Sanitized configure excerpts](configure.log) · [Mende’s original report](https://github.com/btxchain/btx/pull/714#issuecomment-7105001072)
