# Staging the node service selected by the BTX guide

On release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, the documented systemd start and enable commands selected a unit that launches /usr/bin/bitcoind. The bundled miner binds to btxd.service. The documented macOS command named a plist with label org.bitcoin.bitcoind and program /usr/local/bin/bitcoind. The revised guide at `da5957a015ecebecc301a53e0a81192d216a6afd` selected the BTX service and launch agent on the same template bytes.

The offline reader stages the named files in a temporary directory. It extracts the service selections from the install instructions and template inventory, reads the resulting systemd settings and plist, and checks the chosen OpenRC, Upstart and CentOS files. For the legacy guide's implicit systemd copy and OpenRC conf.d filename it uses the inventory entry and the service name. It parses the wording in these two guide versions. It is a reproduction aid for this comparison.

## Replay

Use Python 3.9 or later with separate checkouts of the release base and candidate. Run these from the evidence directory. Each command only reads its checkout.

```sh
python3 check.py /path/to/release-base --output /tmp/init-guide-stock.json
python3 check.py /path/to/candidate --output /tmp/init-guide-candidate.json
```

Stock exits 1 with 15 mismatches across 23 checks. The candidate exits 0 with 23 passes. Both preserve the miner dependency and ordering, the 3600-second systemd stop timeout and login startup in the launch agent. Each JSON records actual and expected observations and the SHA-256 of each staged file. The figures count checks of guide selections and settings, with several checks per service. No service manager, BTX binary, node, miner or wallet ran. Host installation, OS permissions, startup and migration of an existing installation remain untested.
