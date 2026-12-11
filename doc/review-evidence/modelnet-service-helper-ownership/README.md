# docs: explain who starts and stops the ModelNet helper

Release source `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `ef65c90784052adb036146a74c6dd06ec40fef57`.

macOS ARM64 offline source and guide check at `328acef6`. The unchanged check confirmed the systemd unit leaves ownership to the node, the external socket does not spawn or stop a child, and startup is optional unless explicitly required. Stock failed all three guide claims. Candidate passed all three. Both resolve the three existing guide references, including the bridge anchor.

From a workspace with `delivery.git` at the pinned commit, run `python3 check-guide.py PATH_TO_INIT_MD` with stock and candidate documents. The evidence contains the exact source/template assertion recipe.

No live systemd or current-release runtime test, package install or service changes.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [check-guide.py](check-guide.py)
