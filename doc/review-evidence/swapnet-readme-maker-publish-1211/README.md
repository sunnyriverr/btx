# SwapNet maker quickstart

The root README on release head [328acef6](https://github.com/btxchain/btx/blob/328acef6e3d9cfd8607e89fe70be5206a9720ee4/README.md#swapnet-native-peer-to-peer-asset-exchange) tells a new maker the mode flag publishes a market. The corrected text separates maker activation from publication and links to the exact [maker setup](https://github.com/btxchain/btx/blob/328acef6e3d9cfd8607e89fe70be5206a9720ee4/doc/swapnet/OPERATIONS.md#maker-activation-and-public-offers).

The same [checker](check_onboarding.py) compared both README versions to the pinned Operations guide and the [retained Linux native BTX/BTC regtest receipt](https://github.com/sunnyriverr/btx/blob/00026227480195113d8b25a8eb039aa6205305fa/doc/review-evidence/swapnet-maker-offer-guide/regtest-receipt.json). Stock [failed](before.log) at the misleading root instruction. The [one-line patch](readme.patch) [passed](after.log), including the default taker, opt-out, budget and reserve controls. The previous guide correction was already incorporated at [182b6cfe](https://github.com/btxchain/btx/commit/182b6cfe). Credit to the existing #1078 guide work and native fixture.

Run with CPython 3.9.6 on macOS ARM64. With the two pinned source files from the links above and the saved JSON, run `python3 -B check_onboarding.py README.md OPERATIONS.md regtest-receipt.json`. Stock exits 1. Apply the patch to the same README, then repeat and expect 0. The published patch replay produced the same bytes as the tested candidate.

The native run is prior evidence from the published `12d49e6a` BTX build and Bitcoin Core 30.4 in Linux regtest. This check did not start a daemon or contact mainnet.
