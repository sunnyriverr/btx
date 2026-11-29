# Native SwapNet readiness and RPC documentation

The release's liquidity guide sends operators to `getswaponboarding`, which the native node does not register. Native RPC help points readers to the general reference, whose 33-method heading omits the separate public-market table. Both references together already cover all 56 native methods.

Tested on macOS 26.5.1 ARM64, Python 3.11.14, with the release sources from `12d49e6a57db4233223b1e1587ab4bb709ec5969` and the two documentation edits in `a1c47d0a2b10aa6dba7289aa169acb9732c72a03`. From the root of this evidence checkout, with Python and the project's Python dependencies installed, run:

```sh
python3 evidence/swapnet-native-readiness/verify_docs.py
```

On the unmodified guides, the check stops because the page named by native help omits the market RPC reference. With the correction, all documented links and the stored-preview anchor resolve. The exact published command selects regtest and makes one `getswapreadiness` request. The CLI transport is a local fixture. The Python RPC dispatch, readiness handler and SQLite journal are the release implementations. There is no loaded wallet, network peer or chain driver. The command returns an empty market, zero automatic spend and zero reservations. [Machine-readable result](result.json)

The check covers CLI argument selection and read-only Python behavior. It does not start a native daemon or test a trade. Legacy tool behavior and all monetary methods are unchanged.
