# ci: preserve scratch files for active platform jobs

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `9265ba060132bf6bc392c6132848952a73f3c0cc`.

macOS ARM64 Bash 3.2 using the actual `platform-native-centos` dispatcher with an inert Docker and CI fixture. Stock deleted the old live job’s nested marker; the candidate retained it. Both cleaned the expired exited root and the current run’s root, left the fresh root intact, and preserved CI exit status 37.

Run `python3 -B test/util/ci_platform_root_cleanup_test.py -v` with the same test on each tree. All scratch files are disposable. A local live process and an exited process supply the PID controls.

No actual Docker run, Linux host, concurrent native compilation or cross-user PID/permission check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
