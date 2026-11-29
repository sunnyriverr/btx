# Bitcoin verifier comes online after BTX startup

The tagged Python host did not attach its saved Bitcoin driver when Bitcoin Core returned. Restoring the exact configured endpoint and wallets then restarting the BTX host recovered the existing funded trade. The old refund reached six confirmations on Bitcoin Core 32.1 regtest. The journal finished refunded, with one funding operation and one refund operation.

The check ran on Mac ARM64 with the unchanged host, coordinator and Bitcoin driver from release-0.34.17 at d442b6829da24f51bc3f58d360f3447abacbee94. Funding, HTLC, signatures, mining, refund, and Bitcoin Core shutdown and restart were real on isolated regtest. The Python host was reopened directly. BTX identity, peer and counterleg were simulated. No full daemon or Atlas qualification.

After startup with Core offline the saved policy reported RPC_COOKIE (missing cookie after shutdown). With Core and the configured wallets online, a worker tick and owner resumeswap still returned no usable driver. Resume reported ASSET_UNAVAILABLE. Reapplying the policy while funded returned ASSET_BUSY. Restart with a different loaded funding wallet refused WALLET_UNLOADED. After the correct wallets were loaded another host restart attached the driver. The decoded refund input matched the original funding outpoint and its recorded txid matched the confirmed transaction. No replacement funding operation appeared. All processes stopped and the temporary datadir was removed.

Existing PR #901 tested explicit restart recovery with a simulated endpoint. The guide already prescribes bringing both verifiers current and restarting after a backup restore. The general outage row omits the required host restart when the explicit BTC driver was absent at startup. The attached one-row change documents that case in the open recovery-guide PR #976. Runtime settlement policy remains as qualified.

[Result](native-result.json) · [Fixture](native_control.py) · [Proposed addition](guide.patch) · [Existing coverage](https://github.com/btxchain/btx/pull/901)
