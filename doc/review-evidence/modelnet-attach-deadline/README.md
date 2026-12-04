# ModelNet attach polling deadline

Tested on macOS arm64 with Python 3.9.6. Baseline `release-0.34.18` at `77dc086c46f13b66af9fdc5a4430f3fb6d64e494`. The real attach command used a disposable Unix socket with controlled replies. It did not contact a live helper.

- [Before](stock.log): a reply delayed by 0.55 seconds returned `GRANITE_ATTACH PASS` despite a 0.2-second polling deadline. With an unfinished job the command exceeded the fixture's 1.5-second safeguard. A timely completed reply passed.
- [After](candidate.log): all three cases passed. The delayed case returned a nonzero timeout before the fixture released its reply, with no catalog call or success verdict. The immediate unfinished reply also timed out. The timely case still queried the exact job and verified the catalog.
- [Catalog controls](catalog.log): all three existing attribution tests passed, including reversed row order and an unrelated model that satisfies the size and seeding checks. [Digests](MANIFEST.json)

To reconstruct, copy the candidate's `contrib/modelnet/test_granite_attach_deadline.py` beside the baseline poller, then run `python3 contrib/modelnet/test_granite_attach_deadline.py -v` in both checkouts. Run `python3 contrib/modelnet/test_granite_attach_catalog.py -v` for the previous catalog cases. Temporary work paths were normalized in the linked logs.

This checks the polling deadline. The catalog check after timely completion retains its separate timeout. Long per-RPC timeouts and fragmented replies were assessed in source. Linux, an actual model download and a public or live helper were not exercised.
