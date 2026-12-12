# linearize: refuse to mix block exports in a reused directory

Actual CLI, Mac ARM64, CPython 3.12.12, synthetic block records. Stock succeeded with a changed first file and stale tail. Candidate refused before modifying either file or unrelated notes. A fresh directory and six existing controls passed.

Real chain data, node import and concurrent exporters were outside the test.

Run `python3.12 -B contrib/linearize/test_linearize_data.py -v` on the compared source with the same updated test file.

[Stock log](before.log) · [Candidate log](after.log)
