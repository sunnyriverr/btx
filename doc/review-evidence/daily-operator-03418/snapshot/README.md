# faststart: finish monitoring after snapshot validation

FastStart kept polling after background validation left one validated chainstate with a snapshot base hash. Use the node’s explicit `validated` flag and return after that transition. `--follow` continues watching and reports completion once.

On macOS ARM, three regression methods failed on stock (four failed assertions including subcases), then passed with the fix. All 23 FastStart utility tests passed. The real Python monitor used simulated RPC replies and sleep. A live background sync was outside this check. This preserves the earlier FastStart work in #979, #982 and #988.

The RPC contract and maintained [daemon test](https://github.com/btxchain/btx/blob/ec77bf7c9d4211e247b016b5e2939613e684630f/test/functional/feature_assumeutxo.py#L435-L449) allow a fully validated chainstate to retain its snapshot marker before restart. The regression also checks absent and false validation, intermediate states and explicit follow mode.

## Reproduce

From a clean checkout at `ec77bf7c9d4211e247b016b5e2939613e684630f`, set `evidence` to the absolute path of this evidence directory. Run each line separately so that an expected stock failure does not stop the comparison.

```sh
git apply --include=test/util/btx_faststart_test.py "$evidence/change.patch"
python3 -B test/util/btx_faststart_test.py -v BTXFaststartTest.test_monitor_returns_when_snapshot_is_validated_before_restart BTXFaststartTest.test_completion_requires_one_explicitly_validated_chainstate BTXFaststartTest.test_follow_keeps_watching_after_snapshot_validation
git apply --exclude=test/util/btx_faststart_test.py "$evidence/change.patch"
python3 -B test/util/btx_faststart_test.py -v BTXFaststartTest.test_monitor_returns_when_snapshot_is_validated_before_restart BTXFaststartTest.test_completion_requires_one_explicitly_validated_chainstate BTXFaststartTest.test_follow_keeps_watching_after_snapshot_validation
python3 -B test/util/btx_faststart_test.py -v
```

Recorded outputs: [before.log](before.log), [after.log](after.log), [suite.log](suite.log). Paths in logs are abbreviated.
