# modelnet: load SafeTensors from a nested checkout

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `96d4f8cd5c430b21ce4a2fbedb9edd849e847133`.

On macOS ARM64 with PyTorch 2.9.1 and Transformers 4.57.3, stock generated from a small offline GPT-2 fixture at the checkout root and refused the same complete files one folder down. The patch produced the same CPU text in both layouts. Ambiguous and split-directory controls still refused. Matched units went from 4/5 to 5/5. A source composition with #1354 passed all six GGUF and five SafeTensors units.

Use Python 3.12 with the pinned environment in runtime-identities.txt. In scratch put the before and after adapter under stock/contrib/modelnet and candidate/contrib/modelnet. Run `python3 fixture.py stock` and `python3 fixture.py candidate`. The fixture locally creates a tiny GPT-2 model and tokenizer and runs the adapter with offline settings. Run compare_units.py with each variant against the candidate test source.

## Raw results

- [runtime-identities.txt](runtime-identities.txt)
- [stock-native.log](stock-native.log)
- [candidate-native.log](candidate-native.log)
- [final-stock-unit.log](final-stock-unit.log)
- [final-candidate-unit.log](final-candidate-unit.log)
- [composed-unit.log](composed-unit.log)
- [composed-gguf-unit.log](composed-gguf-unit.log)

## Limits

Scope is the Python adapter with local synthetic weights. Full native Node or Atlas integration, other Transformers versions, GPU, model quality and distributed inference remain unqualified.
