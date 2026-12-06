# swapnet: count all retained sessions in health

Base `6cec29758fc9388515a1fa90d6c9cd4992d5aae9`. Candidate `b4ae2299af9f29deaa31b9a221801643896b8089`.

macOS ARM64, Python 3.11.14, with a real SQLite journal and synthetic session history. Stock returned 512 for 521 rows. The same case passed after the fix, including the empty journal and the existing 512-row listing limit. The two targeted modules passed 21 tests.

From contrib/swapnet with the existing Python test dependencies, run `python -B -m pytest -q -p no:cacheprovider tests/test_journal_reader_completeness.py -k counts_every` on the base with the regression applied. On the candidate run the full journal-reader module and `tests/test_market_application.py` with the same pytest options.

Native daemon, funded swaps and full suite.

- [before.log](before.log)
- [after.log](after.log)
