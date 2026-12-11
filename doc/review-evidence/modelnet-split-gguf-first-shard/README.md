# modelnet: open split GGUF checkouts from the first shard

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `e6db2ed563834281cdf6a51ab1449aba680d4ec7`.

On macOS ARM64 with llama.cpp b13132, used its split tool to turn the SHA-verified Stories260K model into three shards. With part two enumerated first, stock passed part two and the native loader refused it. The patch opened part one and returned a nonempty completion. Single-file and part-one-first runs passed both versions. With part one missing, the patch refused before launching the backend. Matched units went from 4/6 to 6/6.

Use Homebrew Python 3.15 on macOS ARM64. Supply the macOS ARM64 llama.cpp b13132 archive (GitHub ggml-org/llama.cpp release b13132) as llama.tar.gz and the ggml-org/tiny-llamas Stories260K weights at revision def3e2dd70df35ecbf6403ea347de4c5977220c1 under checkout/. create_split.py verifies both published SHA-256 identities. From scratch, run `python3 create_split.py /path/to/inputs`, then `python3 split_cases.py stock /path/to/inputs` and the candidate variant. Put each revision's adapter in its corresponding source subdirectory. For the matched unit suite put its final test in the candidate subdirectory and run `python3 unit_compare.py stock -v` and the candidate variant.

## Raw results

- [inputs.log](inputs.log)
- [final-stock-native.log](final-stock-native.log)
- [final-candidate-native.log](final-candidate-native.log)
- [final-stock-unit.log](final-stock-unit.log)
- [final-candidate-unit.log](final-candidate-unit.log)

## Limits

The fixture controlled enumeration order. Native ModelNet daemon, direct C++ generation, GPU, other platforms and other model formats were outside this run.
