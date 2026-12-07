# devtools: validate the managed-direct slot before printing config

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `8b8a006fdf6d128b48ce78d639eea2d02f611501`.

Mac ARM64. The same regression failed on the documented command and both invalid slot checks, then passed all three. The invalid calls retained their exit status and diagnostic, and stdout dropped from 1,048 bytes to zero. Eight valid templates matched stock byte for byte. The regression also passed with the separate #1220 patch applied.

Run `bash test/util/gen_btx_node_conf_test.sh`. To compare stock, copy just that test onto the pinned source and retain the stock runbook and generator.

The shell test writes disposable templates. It does not start a node or connect to peers. Shell redirection can truncate a target before the generator runs.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
