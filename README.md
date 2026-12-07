# Check SwapNet lab ports before starting nodes

## Problem

Starting a disposable lab with an already-occupied port can create a scratch tree and try to launch nodes before the operator learns which port conflicts. The same port base is easy to reuse when two labs run on one computer.

## Cause

`lab.py up` computed its port map and went straight to scratch setup and launch.

## Fix

Passively bind the required IPv4 loopback ports before making the scratch directory or launching processes. Report the port role and address when a bind fails, with the existing `--port-base` as the remedy. Probe both BTX RPC and peer ports and the foreign chain RPC port. The foreign UTXO peer listener is disabled and Anvil does not use one, so that unused port is excluded. The port map is unchanged.

## Tested on

macOS 26.7.3 arm64, Python 3.11.14, pytest 9.2.0. Baseline `1ad5770a6ad1002077295622e8663552e76e2d19`. Patch `1e2935a0698d907c359be58bac1d08b5c2e093bb`.

- The unchanged lab reached the simulated first BTX launch when the ETH lab's foreign RPC port or the BTC lab's BTX peer port was already held. The patch identified each conflicting port, left the requested scratch directory absent and launched nothing. Releasing the fixture socket let the exact same invocation reach ordinary setup and the same simulated launch. [Before](before.log) · [After](after.log)
- Holding the unused foreign peer port still let the BSC and Litecoin cases reach ordinary setup. The adjacent qualification group passed 44 tests and 15 subtests. [Controls](controls.log)
- The candidate composed cleanly with [#1261](https://github.com/btxchain/btx/pull/1261) and [#1269](https://github.com/btxchain/btx/pull/1269) in tree `1660b274738277f7b1ed55ff70fc3227f0c2ee64`. The same group passed 50 tests and 15 subtests on that tree. [Composition](composition.log)

The matched test from the checkout root was `PYTHONPATH=contrib/swapnet python3 -B -m pytest -p no:cacheprovider -vv contrib/swapnet/tests/test_qualification_lab.py -k test_lab_up_checks_only_ports_it_will_bind`. With the development dependencies available, the matched test file has SHA-256 `81bc3b4f15084a6733ece8f3189597c67a676bc1d508745457984ceb3b24b27f`. Local workspace paths are abbreviated.

## Not tested

The fixture used real inert loopback sockets and a simulated process launch. It connected to no service and made no RPCs. Linux, Windows, live daemons and full market qualification remain untested. The check closes its probes before launch and does not reserve ports against a subsequent bind.
