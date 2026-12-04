# Preserve completed release archives during packaging retries

Exact stock revision `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. Both native cutter format choices share the same packaging entry point, which calls the TAR.GZ or ZIP writer with the final output path. Each writer truncates or creates that path before completing the archive.

The regression invokes `package_release_archive.main()` with two staged fixture launchers. The real TAR.GZ and ZIP writers write one file member, then the fixture injects an ordinary `ENOSPC`. Stock left a partial artifact at the final filename in both fresh cases and altered the existing valid archive bytes in both replacement cases. Ordinary same-path replacement passed on stock. The change stages on the same filesystem as the destination, closes the writer, retains an existing archive's file mode and replaces the visible name once. The identical regression passes after the change. Under both formats the prior archive bytes survive, a fresh failure leaves no final archive, the working output is cleaned, and the same path can be retried. The successful archive has both fixture files, the established member names, times and executable modes, and the normal JSON summary.

The matched test command is `python3 -B test/util/cut_local_release_test.py -v`. macOS 26.7.3 ARM64, Python 3.9.6. Four failing stock subtests, five test methods passing on the candidate, zero skips. [Stock run with workspace prefix shortened](before.public.log) · [Candidate run](after.log).

Four existing packager controls also passed for Linux archive contents, Windows ZIP names, reproducible TAR.GZ bytes, and missing support-file refusal. [Existing package controls](adjacent.log).

Staging and the local write error were controlled. The actual format writers, reread archive files and CLI main routine ran. No native binaries were built or run, no power-loss durability was claimed, and neither signing nor publishing ran.

The #1083 test changes compose cleanly. All six combined tests passed. [Composition run](composition.log)
