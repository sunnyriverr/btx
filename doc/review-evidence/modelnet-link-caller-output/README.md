# modelnet: write explicit share card paths from the CLI caller

Release source `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `2a985532c134d3408deca6906ca5fdb4beef512c`.

macOS ARM64, Python 3.9.6. The same 13 CLI tests went from 9/13 to 13/13. The controlled helper wrote four explicit relative outputs from its own directory on stock. The candidate wrote them under the caller directory. Absolute, stdout and older-helper controls passed on both. All 28 link, input-path and search tests passed together.

Run `python3 test/util/modelnet_cli_link_test.py -v` from the repository root. For the stock comparison, put only the candidate test file over the base and use the same command. For the 28-case check, run the three files named in broader.log through unittest discovery.

The native helper’s output was represented by a controlled local stand-in. No native daemon, real model, package or Windows run.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
