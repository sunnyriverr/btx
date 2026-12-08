# modelnet: show first-time jobs in the incomplete transfer list

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `4102865f5c06b95796ec894591e4b1a45ed139b6`.

macOS ARM64 with a disposable Unix-socket helper fixture and the actual CLI. Both incomplete aliases omitted the queued and failed rows on stock and returned all four expected incomplete rows after the change. Complete, historical and non-job rows were excluded. Unfiltered `ls` and `transfers` still returned the exact reply. Each request used only `getmodeltransfers`. The two new tests and 25 existing CLI controls passed.

Use `python3 test/util/modelnet_cli_transfers_test.py -v` against both CLI revisions with the same test. The Unix-socket fixture reproduces the documented helper producer shapes without using a live transfer. The control log records the separate existing tests.

No native helper execution, download, restart, network transfer, installed package, or full repository suite.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [controls.log](controls.log)
