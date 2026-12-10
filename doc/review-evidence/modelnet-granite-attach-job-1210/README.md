# modelnet: keep Granite attach on the selected retrieval

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `bddb9d7b0adc4e55449d2c49830857a1a86bfa18`.

Mac ARM64, Python 3.11.14. Stock failed three of nine tests. It emitted PASS with the previous job in the failure and disappearance cases, and timed out on a newer job after the original completed. The same nine tests passed after the change, including the explicit ID, deadline, and selected-model catalog checks.

Run `python3 -m unittest discover -s contrib/modelnet -p 'test_granite_attach*.py' -v` against the exact base with only the candidate regression file for the stock failure, then against the full candidate.

The actual poller ran through a disposable Unix socket responder modeling native getmodeljob and listmodels. No native helper, WAN retrieval, GPU or real Granite model ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
