# ModelNet CLI inspection from saved cards

On macOS ARM64, CPython 3.12.12 ran the actual CLI against the existing scratch Unix-socket fixture, extended with stubbed manifest and checkout replies. Both trees used the same tests at base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`.

Stock failed six subcases. `files` and `path` sent relative and absolute card filenames the helper could not resolve, and the expected URI-based refusal never reached the operator. The candidate passed all nine tests. Each of four card invocations used exactly one read-only RPC with the same canonical URI, model ID, artifact ID and file hash as the direct URI control. The helper's refusal stayed final. Missing or ordinary .btx-named files kept model-name behavior, and the six existing retrieval tests passed.

Run `TMPDIR=/tmp python3.12 -B test/util/modelnet_cli_get_test.py -v` in both trees, using the candidate version of the test in each. A real Unix socket carried the CLI requests. Replies were simulated. No native helper, wallet, model download or inference was run.

[Stock verdict](before.log) · [Candidate verdict](after.log)
