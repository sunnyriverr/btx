# Retrying a public quote through a different peer

On a fresh copy of release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, the fallback case failed and the direct route passed. The candidate passed both. The flow reopens the taker's SQLite store before it creates a request. Nine negotiated peer IDs are simulated; only the ninth delivers the request to the maker. On stock, the first two attempts went to peers 0–7. On the candidate, the second attempt included peer 8 at three seconds and the original request returned one signed quote with a minimum receive amount of 197 atoms. The maker recorded one quoted slot for that request. With a known route, both versions initially sent only to the maker.

From `contrib/swapnet` on the PR head, run the pytest command in the log. For the original comparison, copy only the added regression file onto the base. The logs include the market application, public market and quote decline controls. The trace excerpts contain generated test request IDs, peer recipients and returned quotes from a separate instrumented run. No real peers, native daemon transport, on-chain funding or settlement were exercised.

[Stock suite](stock.log) · [Candidate suite](candidate.log) · [Stock recipients and RPC output](stock-trace.txt) · [Candidate recipients and RPC output](candidate-trace.txt)
