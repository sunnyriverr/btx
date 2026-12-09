# autoupdate: restore the old launcher after a failed cold start

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `49f68d24bf8be603e441d0723c492b796f53d621`.

Mac ARM64 with Python 3.11.14 and the real shell installer. Stock left the failed fixture release active. The patch restores the previous CLI through the public launcher, stops the tracked unhealthy fixture process, and keeps the previous daemon stopped. Healthy, failed first install, leave-stopped and running-node rollback controls passed.

From test/functional, run `BTX_MIN_FREE_GB=0 python3 -B -c 'import feature_autoupdate_installer as t; t.test_initially_stopped_node(); t.test_rollback_stops_the_release_that_failed_its_probe(); t.test_failed_cold_start_keeps_previous_installation()'`. The free-space override applies only to disposable fixtures. Apply the regression file to both stock and candidate trees.

Native BTX, an actual signed update or release archive, and cleanup of a daemon that forks without a tracked PID.

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
