# ModelNet local-generation archive handoff

The retained official Linux CUDA archive at `12d49e6a` includes its quick-start guide and ModelNet CLI. The quick-start link points to a missing local generation guide. The documented adapter is absent too.

Using the stock and patched packager inputs at `328acef6e3d9cfd8607e89fe70be5206a9720ee4`, we built real Linux-format tarballs on macOS ARM64 with CPython 3.12.12 and inert binary fixtures. Stock omitted both paths. The candidate preserved the existing quick-start and CLI, included both exact source files, and set executable mode 0755 on the adapter. Running that extracted adapter against a dummy GGUF checkout without a configured backend returned exit 2 and `NOT_RUN`. The existing Linux archive fixture passed on the candidate.

To reproduce, run the linked script against stock and candidate source trees with `python3.12 -B reproduce.py SOURCE_TREE`. For the existing packaging control, run `python3.12 -B test/util/package_release_archive_test.py PackageReleaseArchiveTest.test_linux_archive_includes_binaries_and_helpers` on the candidate. Native generation, release builds on other platforms and live release replacement remain untested.

[Official archive inventory](official.txt) · [Stock verdict](before.log) · [Candidate verdict](after.log) · [Existing control](control.log) · [Fixture](reproduce.py)
