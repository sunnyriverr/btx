# Public offer repricing at taker preview

On release-0.34.18 at `12d49e6a57db4233223b1e1587ab4bb709ec5969`, both market applications kept the originally advertised second tier (100 input, 200 gross). After the maker cut its rate from 2:1 to 1:1, the actual requester-bound firm quote had 200 gross and a floor of 197. The indicative quote had 100 gross and a floor of 97. The taker read the same net floor in each preview, with zero mandates and zero financial reservations in its database.

From `contrib/swapnet` on the PR head, run `python -m pytest -q tests/test_market_repricing.py`. For the wider comparison, the original five test modules and the expanded invocation appear in the logs. Each run used fresh copies of 152 release files checked against their Git blob IDs. The sole added file is the test. The separate observation pass verified each retained quote signature using its maker's test identity and recorded price and reservation values. Two application instances, SQLite, in-process transport and simulated inventory were used. The test ends at preview, before confirmation or chain activity.

[Original suite](release.log) · [Suite with regression](with-regression.log) · [Observed quote and preview values](observations.jsonl) · [Observation helper](observe.py)
