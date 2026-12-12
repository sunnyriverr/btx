# faststart: carry the daemon RPC port into the miner handoff

Actual installer with disposable archives and simulated child replies, Mac ARM64 and CPython 3.12.12. Stock dropped port 19111 from both mining stages. Candidate passed it to both; default, explicit precedence and moving-tip controls passed. Matched suite went from 40/41 to 41/41.

Native daemons, live mining and public release archives were outside the test.

Run `python3.12 -W ignore::DeprecationWarning -B test/util/btx_agent_setup_test.py -v` on the compared source with the same updated test file.

[Stock log](before.log) · [Candidate log](after.log)
