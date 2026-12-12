# release: propagate strict readiness check failures

Release source `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `5bde4e21c543d712f441ff0ab187370db0b31794`.

macOS ARM64, system Bash 3.2 and CPython 3.9.6. The same disposable shell fixture reported both negative cases green on stock and exit 1 with a failed JSON verdict on candidate. The healthy case and cleanup passed on both. The new regression and the existing #1356 prerequisite and timeout regression both passed in composition.

Run `python3 test/util/verify_btx_production_readiness_live_verdict_test.py` with the same regression on both trees. The local run staged the exact release script and the executable bits read by the prerequisite function. The test invokes the real shell wrapper using disposable command stand-ins.

Native regtest mining, real daemon shutdown, Linux and the full production-readiness checklist were outside this check.

- [stock.log](stock.log)
- [candidate.log](candidate.log)
- [composed.log](composed.log)
