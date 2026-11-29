# Autoupdater could report success after a requested start failed

Tested the pinned release-0.34.17 installer at d442b6829da24f51bc3f58d360f3447abacbee94 on macOS. A manual update used a stopped disposable node, set BTX_START_IF_STOPPED=1 and left the default RPC health check enabled. The version-valid fixture daemon exited 42 on launch. The stock installer warned about the exit but returned 0 and wrote complete/ok. The candidate returned 1 and recorded health-probe/failed. A healthy cold start produced health-probe/healthy and complete/ok. Intentionally leaving the node stopped finished successfully without starting or probing it.

The fix routes requested starts through the existing RPC health check. Rollback remains limited to updates of previously running nodes. A failed cold-start health probe reports the log path and leaves the installed release in place for diagnosis. Operators who explicitly disable the probe keep the existing behavior.

The same maintained test was run against both scripts. Three existing controls on the candidate also passed: healthy restart, unhealthy restart, and stopping a failed release before rollback. Bash syntax and patch application checks passed. The actual updater and file/process handling ran. The source build, signature verification, daemon and RPC replies used the existing functional test doubles. The local fixture build used BTX_MIN_FREE_GB=0. No live node, real package or full release suite ran.

Run the maintained cases from a candidate checkout with Python 3:

    cd test/functional
    python3 -c 'import feature_autoupdate_installer as t; t.test_initially_stopped_node(); t.test_healthy_restart_passes_health_probe(); t.test_unhealthy_restart_triggers_rollback_path(); t.test_rollback_stops_the_release_that_failed_its_probe()'

The stock control uses the same new test with the original install.sh. The original implementation of restart_node already handled short-lived launcher processes and made the probe authoritative on the previously-running path. Thanks to the contributors to #188 for the original restart and rollback diagnosis.
