# Atlas Recent Blocks during a header-only observation

**Stock 1/3, candidate 3/3.** The stock display could not show the hash and time of a known header without a body. The candidate displayed both and kept the unknown count blank. With full data the same regtest block still showed its count. The renderer tests used a DOM stub and replayed native payloads.

[Disposable regtest producer](producer-p2p-final.log) · [Matched RPC payloads](regtest-header.json) · [Retained exact snapshot tip](snapshot-tip.json) · [Session 1 producer](https://github.com/sunnyriverr/btx/actions/runs/45177760929)

On macOS ARM64 the pinned daemon at 6cec29758fc9388515a1fa90d6c9cd4992d5aae9 accepted one normal valid regtest header on a second loopback-only node. Its `getblockheader` returned hash and time without `nTx`, and its full block request failed. The ordinary producer supplied the same header with a transaction count. Session 1's existing snapshot record independently matches its observed base header to the active tip after activation.

[Stock](stock-replay.log) · [Candidate](candidate-replay.log) · [Renderer harness](observe_header.mjs) · [355 JavaScript cases](js-candidate.log) · [61 Rust cases](rust-candidate.log) · [13 static checks](static-candidate.log)

Source baseline `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `0cb54f08236ac33a2255edd91cb4c5adb382fc78`. Native WebView, end-to-end FastStart and official installers were not run.
