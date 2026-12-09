# swapnet: preserve UTF-8 recovery receipts on stdout

Base `6baa4fdd1493fcebb4b835882c20a92fc576871f`. Candidate `36394e0d0f988cda6e67833a947af112073d0d0a`.

On macOS ARM64, a Python 3.9.6 subprocess with a forced US-ASCII locale ran the real wrapper against a CLI fixture. Stock passed 6/8 and lost both the Unicode receipt after one dispatch and the exit code for a legacy diagnostic. The patch passed 8/8, including the exact path and digest, ASCII, file output and refusal exit 9. The related market CLI selection passed 25 checks.

Run the expanded `test_market_cli_reply_encoding.py` against both wrapper versions. The harness replaces only the native CLI child, forces ASCII locale and checks one dispatch.

- [cli-stock-final.log](cli-stock-final.log)
- [cli-candidate.log](cli-candidate.log)
- [cli-adjacent.log](cli-adjacent.log)

## Limits

Actual recovery export or restore, native Windows terminal and published packages.
