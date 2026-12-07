# modelnet: preview pasted share URIs in the standalone CLI

Release source `1ad5770a6ad1002077295622e8663552e76e2d19`. Candidate `c606ac2e01870209cdffa17d572ab006f188caaa`.

Mac ARM64, Python 3.9.6. The same six cases went from 4/6 to 6/6. Stock rejected the pasted URI and copy text without a helper request. The candidate returned the expected preview from the controlled helper. File and stdin previews and both invalid-file controls passed. The preview sent only the expected read requests. The 31-test CLI suite passed with both changes and #1179 applied.

Run `python3 test/util/modelnet_cli_open_test.py -v`. For the base comparison copy only that test to the base tree and run the same command.

The CLI ran against controlled helper responses. No native helper, network retrieval, model execution or package ran.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [broader.log](broader.log)
- [composition.log](composition.log)
