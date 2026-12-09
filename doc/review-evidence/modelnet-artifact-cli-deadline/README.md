# modelnet: wait for local artifact operations to return

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `2eece841eba1d56f9b4b5921b7e239125f34bd26`.

macOS ARM64 Python with the actual standalone CLI over scratch Unix sockets. All three stock requests exited at the unscaled 60-second timeout. The same candidate requests accepted their normal replies at approximately 63 seconds. The immediate status, FREE_ONLY share-card, and helper-refusal controls passed. Three maintained test methods, including the three changed cases, and 25 adjacent CLI tests passed.

Run `python3 test/util/modelnet_cli_long_artifact_ops_test.py -v` against the same revised test in both trees. Place the [socket driver](socket_replies.py) beside directories named `stock` and `candidate` with each revision under `contrib/modelnet/btx-model`. Run `python3 socket_replies.py` (63-second normal replies and immediate controls).

No native helper, actual large model import, live network, native Linux or Windows, official archive, or full suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [socket-verdict.log](socket-verdict.log)
- [socket_replies.py](socket_replies.py)
