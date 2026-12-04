# SwapNet lab-generated CREATE2 manifest

Mac ARM, Python 3.11.14. The release lab at `e9efdc52013879524c12dd68edcfbd7237255405` constructed the manifest. With [#1141](https://github.com/btxchain/btx/pull/1141) at `ffe3ec13b0306510cbfaea8fb21ed77fa6a07499`, all five request forms (standalone policy, catalog, local request, positional RPC and named RPC) accepted the prefixed ID. Stock rejected it in every representation. With repch1c’s [#1067](https://github.com/btxchain/btx/pull/1067) at `3c40a59c615878ba13aaf2e8326a64aedb3b28da`, the production verifier accepted the same manifest using a finalized factory read at 0x80. On stock, its factory read at 0x10 failed against the recent-state fixture. The ten maintained tests for the two changes passed together.

The recipe calls the production lab setup function with synthetic creation code and matching fixture pins. The process is simulated. In-process replies stand in for the producer and verifier RPC calls. No Foundry process, deployed contract, native node, network, funds or settlement was involved.

With those three source trees at the revisions above and the SwapNet Python test extras installed, run `python replay.py RELEASE_CHECKOUT PR1067_CHECKOUT PR1141_CHECKOUT`. The recipe copies its inputs to a temporary directory. Original lab builder and recent-state fixture credit to repch1c.

[Original verdict](create2.log) · [Fresh replay](replay.log) · [Replay recipe](replay.py) · [Integration check](roundtrip.py)
