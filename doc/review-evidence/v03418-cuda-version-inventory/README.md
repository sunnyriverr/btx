# v0.34.18 CUDA 13 archive version inventory

The published Linux x86-64 CUDA 13 archive (asset ID `808310112`, tag commit `12d49e6a57db4233223b1e1587ab4bb709ec5969`) measured **522,476,927 bytes** and matched the advertised SHA-256 `6a653fd730189117ae92bc1f136470b51c798c2d435f379fdcb36677149cc83c`.

All ten tools identified in repch1c’s CPU archive report contain the `v0.34.18` marker in the CUDA archive: `btx-cli`, `btx-tx`, `btx-util`, `btx-wallet`, `btx-hcpd`, `btx-capability`, `btx-capabilityd`, `btx-hosted`, `btx-modelcheck`, and `btx-native-qualify`. None of those ten contains the `v0.34.17` or `v0.34.16` marker. The scan inventoried 17 ELF entries.

The retained Mac ARM scan streamed the archive without extracting or launching executables. Run the same inspector on the verified download with `python3 -u inspect_versions.py btx-0.34.18-x86_64-linux-gnu-cuda13.tar.gz`. Embedded strings alone cannot establish version flag output or build provenance. CUDA startup, backend selection, and ExactReplay remain untested.

[Raw scan output](observation.log) · [Inspector](inspect_versions.py) · [Official release](https://github.com/btxchain/btx/releases/tag/v0.34.18) · [Repch1c’s CPU report](https://github.com/btxchain/btx/issues/1135)
