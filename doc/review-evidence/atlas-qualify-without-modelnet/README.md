# Atlas startup on a daemon without ModelNet

**Stock:** At its normal entry point, stock Atlas qualification reached the real daemon option parser, which rejected -modelnet=0. No regtest or wallet RPC succeeded.

**Candidate:** With the same producer and fixture, the candidate reached height-zero regtest and got a disposable wallet response. The fixture then stopped before mining. The stop RPC succeeded and the disposable directory was removed.

Producer: retained macOS ARM64 wallet-enabled BTX binaries at `6cec29758fc9388515a1fa90d6c9cd4992d5aae9` with the optional feature disabled. The Atlas scripts are from `1ad5770a6ad1002077295622e8663552e76e2d19` (stock) and `5caaa560485fdc6ecb6a1af72eca22e1865fabea` (candidate). See [hashes](producer.json). The candidate discovers the daemon's actual supported options before starting it. The ModelNet-enabled help control is synthetic.

To reconstruct the startup check, place the two scripts from each commit under `stock/` and `candidate/`, copy the pinned Atlas Cargo.lock under `repo/gui/atlas/`, and place [probe.py](probe.py) and [cli-probe.py](cli-probe.py) beside those directories. Set `ATLAS_FIXTURE_NATIVE_INPUT` to the verified directory containing `BINARY-INPUTS.json`, the daemon, CLI and dependency files. Run `python3 probe.py stock` and `python3 probe.py candidate` in that directory. Both legs use the same wrapper to disable SwapNet in the saved runtime and stop deliberately at the first address request. The qualification result therefore remains FAIL by design. To repeat the ordinary option and height controls, run `python3 -B candidate/test_qualify_status.py`.

Credit Session 1 for the retained build and the analogous SwapNet fix in [#1261](https://github.com/btxchain/btx/pull/1261). The first candidate setup exposed an unrelated embedded SwapNet Python initialization failure in the retained runtime. The compared results below both use the same isolation option.

The run covers native startup and wallet RPCs only. It did not attempt mining, native Atlas, signing, broadcast, package installation, or a native ModelNet-enabled run.

[Native stock](stock.txt) · [Native candidate](candidate.txt) · [Stock controls](controls-stock.txt) · [Candidate controls](controls-candidate.txt)
