# Checking repeated wallet backup invocations

On macOS 26.5.1 ARM64, two same-second calls to the release wrapper reused a destination. The second bundle request emptied the first JSON receipt before the CLI refused the existing directory. In legacy mode the existing raw destination was refused. The fix passed two unittest methods covering the ordinary layout, both backup formats, earlier sidecars and four simultaneous callers. The checks read each generation's data, receipt, legacy metadata and checksum. The ordinary unique-timestamp layout and private receipt permissions were preserved.

The test runs the actual shell wrapper and local filesystem. A fixed clock and a simulated CLI model the release RPC's refusal to replace an existing backup destination. No daemon, wallet keys, real balance, native export/restore, full suite or Linux run participated.

To reproduce from a checkout containing both commits and Python 3, Bash, mktemp and shasum:

```sh
git switch --detach 43cf394a90eb9734835aa0459a025157e5bae557
python3 test/util/mining_backup_wallet_test.py -v
```

For the failing control, in a disposable directory copy the same test to test/util/mining_backup_wallet_test.py, then use the release version of contrib/mining/backup-wallet.sh from 12d49e6a57db4233223b1e1587ab4bb709ec5969 at that same relative path. Invoke the same command. The stock control exits 1 with three failed subcases. The fix exits 0 with two passing methods. The test writes dummy data in temporary directories and removes it after each case.

[Stock output](before.log) · [Patched output](after.log) · [Source identities](checks.json)
