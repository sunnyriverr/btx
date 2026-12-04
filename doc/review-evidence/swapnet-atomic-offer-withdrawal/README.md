# SwapNet public maker withdrawal and retry

On release-0.34.18 at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`, a disposable SQLite write failure during a local firm-offer withdrawal left the signed offer absent after reopening while its 200-atom fixture slot was still reserved. The candidate preserves the original offer and its reservation together when the write fails. After reopening, the same offer can be withdrawn once storage is writable. That releases the unused slot and allows one replacement using the same capacity.

An ordinary withdrawal preserved the existing requester-bound quote, rejected the old offer revision and left the mandate's held and used totals at zero on both versions.

macOS 26.7.3 ARM64, Python 3.9.6, SQLite 3.51.0 and cryptography 46.0.3. From `contrib/swapnet`, run `PYTHONPATH=. python3 -B -m pytest -p no:cacheprovider -q --tb=short tests/test_public_market.py tests/test_offer_publication_status.py`. Use the same new tests on stock and the candidate. Stock recorded one failure and 25 passes. Candidate recorded 26 passes. Seven adjacent market and offer-selection tests passed separately. No skips were reported.

The tests use the production Python market and SQLite store, fake inventory, a deliberately failed local database write, and an Ed25519 fixture identity. No native daemon, P2MR signing, real funds, chain settlement or live maker was tested.

[Stock result](before.log) · [Candidate result](after.log) · [Adjacent controls](adjacent.log)
