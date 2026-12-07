# swapnet: refuse occupied ports before starting a qualification lab

Base `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `1e2935a0698d907c359be58bac1d08b5c2e093bb`.

macOS ARM64, Python 3.11. Matched tests used real passive loopback sockets and a simulated launcher. Stock reached the launch delegate when a BTC peer port or ETH RPC port was occupied. The patch refused both before creating the lab and reached normal launch after the port was released. Both unused-port controls still passed. The candidate passed 44 related cases and 15 subtests, and the clean composition with #1261 and #1269 passed 50 cases and 15 subtests.

Run test_qualification_lab.py filtered to test_lab_up_checks_only_ports_it_will_bind on matched stock and candidate. Then run that suite with the live market runner, restart and spacing unit modules as in the logs.

The test starts no daemon and makes no connection to the owned inert listener. Coverage is macOS local preflight only. A separate process can still claim a port after preflight.

- [final-stock.log](final-stock.log)
- [final-source.log](final-source.log)
- [final-controls-source.log](final-controls-source.log)
- [final-controls-composition.log](final-controls-composition.log)
- [composition-tree.txt](composition-tree.txt)
