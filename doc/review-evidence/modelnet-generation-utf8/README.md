# Local generation UTF-8 checks

Base `328acef6e3d9cfd8607e89fe70be5206a9720ee4`. Candidate `540cfdd6cfd394da3d1d37cff45aafb9567d1b34`.

On macOS 26.7.3 arm64, with Python 3.12.12 and `LC_ALL=C` with UTF-8 mode and locale coercion disabled, stock rejected the raw UTF-8 prompt in the real CPU SafeTensors tokenizer and exited before JSON when a deterministic GGUF runner returned UTF-8. The patch produced `café café` and `café 日本`, matching the corresponding UTF-8 locale controls. Real llama.cpp ASCII generation and malformed JSON refusal passed on both. The adapter suite improved from 4/7 to 7/7. The same fixture and all 14 combined units passed with #1354 and #1357 applied locally.

## Reproduction

On macOS arm64 with Python 3.12.12, torch 2.9.1 and Transformers 4.57.3, run `python -B fixture.py /path/to/contrib/modelnet/generate_local.py /path/to/new-scratch` on each exact revision. This builds tiny CPU weights offline. Add `--gguf /path/to/stories260K.gguf --llama /path/to/llama-completion` to include the real CPU control. That control used [llama.cpp b13132 for macOS ARM64](https://github.com/ggml-org/llama.cpp/releases/tag/b13132) and [stories260K](https://huggingface.co/ggml-org/tiny-llamas/blob/def3e2dd70df35ecbf6403ea347de4c5977220c1/stories260K.gguf). Copy the proposed unit file into the stock test tree for the before result, then run `python -B contrib/modelnet/test_generate_local.py -v` on both.

[Fixture](fixture.py)

## Logs

- [preflight.txt](preflight.txt)
- [stock-unit.log](stock-unit.log)
- [candidate-unit.log](candidate-unit.log)
- [composed-unit.log](composed-unit.log)
- [final-stock-native.log](final-stock-native.log)
- [final-candidate-native.log](final-candidate-native.log)
- [final-composed-native.log](final-composed-native.log)

## Limits

The format-specific checks used local synthetic SafeTensors weights and a deterministic stand-in for multilingual GGUF output. Real llama.cpp was exercised with an ASCII prompt and completion. No native helper process, packaged release, Linux, Windows, GPU, or GGUF argv under an ASCII filesystem encoding was tested.
