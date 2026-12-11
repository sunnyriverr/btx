# autoupdate: recover the live release after a staged upgrade fails

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Tested source candidate `bf4125a9b865c98a45ae9dcf9dc9fa7f9a77781f`.

Mac ARM64, Python 3.11.14. With the same installer fixture, stock rolled back to B and stopped A when restart was disabled. The patch brings back A after failed C, starts C when healthy, and leaves A serving with a pending restart when disabled. All 34 cases in the complete installer fixture passed.

The real shell installer used local Git trees and live scratch processes. Manifest signature verification, daemon builds and node RPC were simulated. Native signed delivery, real BTX daemons and wallets were untested.

## Evidence

- [stock-final.log](stock-final.log)
- [candidate-final.log](candidate-final.log)
