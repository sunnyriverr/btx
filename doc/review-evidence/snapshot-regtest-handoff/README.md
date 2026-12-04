# Applying and staging a native regtest rollback snapshot

The fixture made a native 369-byte snapshot at height 1 and observed return to the original height-2 tip. The release applier and the first #1077 head refused the generated regtest report with `unable to locate class block for CRegTestParams`. The new #1077 head applied that same report to a disposable copy of the release source, retaining heights 110, 299 and 61010 and preserving every prior byte outside the inserted entry. A repeat `--check` passed. The same handoff passed from a directory named `chain=regtest` with #1075's generator.

The stock collector's snapshot-stage functions copied the exact native blob and manifest and emitted matching asset and checksum entries. They rejected the actual height-2 dump when paired with the height-1 manifest before staging either file. The amended applier also repeated the original #1077 mainnet-source preservation check and passed all fifteen focused unit cases. The two parameterized class-layout cases failed on the prior PR head.

Test inputs were release `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, generator #1075 at `bd7156637ba418831efe7920631ca06e13303d3d`, previous applier #1077 at `1e5e675128cb88040cb6841333b05e845e69ec32`, and retained walletless regtest binaries from `7d65025bb3bff27e4f6c2fdc95f33e4b859a2df5`. The node and client ran on macOS arm64. The applier used disposable C++ source copies, and the test called the snapshot-specific staging functions without a platform archive or signing process. No shielded-dev native run, snapshot load, rebuild or full release packaging.

Run `python3 test/util/apply_assumeutxo_report_test.py` on the updated PR for the maintained suite. The linked fixture identifies the retained files and the actual generator and applier invocations.

[Release tools](stock-native.json) · [Previous PR pair](previous-native.json) · [Updated PR pair](candidate-native.json) · [Mainnet source control](candidate-mainnet.json) · [Original tests](stock-unit.log) · [New tests on previous PR](previous-regression.log) · [Final tests](candidate-unit.log) · [Fixture](handoff.py)
