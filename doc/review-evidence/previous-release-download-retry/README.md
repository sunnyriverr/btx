# test: keep previous release downloads retryable

Release source `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `5a3c01b9b2352f8b5f1b32adbb39b095dec87c29`.

macOS ARM64, Python 3.9.6, production `download_binary` routine with a fixture transfer and real successful tar extraction. Stock returned zero on the second call after the failed transfer (18) or extraction (2) while both tools were absent. The candidate kept the final cache clear on failure and retried to the exact executable bytes. Complete-cache reuse, old empty cache recovery, incomplete nonempty cache refusal, and failed explicit-refresh preservation passed. Stock passed 1/6 and the candidate passed 6/6.

Run `python3 -B test/util/previous_release_download_test.py -v` in each tree with the identical test file. The fixture uses a generated archive with executable-mode placeholder files and a fixture checksum. Routine transfer and extraction errors are recorded without connecting to the download server.

No external archive fetch, old node execution, native macOS signing, full compatibility suite or concurrent downloader test.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
