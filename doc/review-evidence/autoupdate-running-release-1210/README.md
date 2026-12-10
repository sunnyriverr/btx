# autoupdate: restart a managed daemon still running the previous release

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `40a556a23e7ca6e3d33b0db1d330beeb6b9c7192`.

Mac ARM64, Python 3.11.14. With the same real shell installer fixture, stock reported already-current in three cases where the older process was still live; both equal-commit controls passed. The candidate starts the requested process, cleanly returns to the original release when the replacement fails its probe, and reports pending restart without touching the old process when restart is disabled. Both equal-commit controls still pass. All 31 cases in the functional fixture and the existing restart-helper shell regression passed.

Stock reproduction: apply the candidate regression file only, leaving `contrib/autoupdate/install.sh` at the base. Set `BTX_MIN_FREE_GB=1.25` for the simulated, tiny installs and run `python3 -m pytest -q --tb=line -k 'already_current_running or already_installed_release' test/functional/feature_autoupdate_installer.py`. Candidate: set the same fixture disk minimum and run `python3 test/functional/feature_autoupdate_installer.py`; then `bash test/util/autoupdate_install_restart_test.sh`.

The real installer ran with disposable source trees and live fixture processes. Build, signature verification, and node RPC were simulated. Native signed delivery, packaged daemon replacement, service managers that respawn an explicit old executable, and live wallets were untested.

- [stock-final.log](stock-final.log)
- [candidate-focused.log](candidate-focused.log)
- [candidate-final.log](candidate-final.log)
- [restart-guards.log](restart-guards.log)
