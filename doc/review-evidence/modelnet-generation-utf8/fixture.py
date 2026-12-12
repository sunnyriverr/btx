import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import torch
from tokenizers import Tokenizer
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import Whitespace
from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast

parser = argparse.ArgumentParser(description="Reproduce the two local ModelNet generation locale boundaries.")
parser.add_argument("adapter", type=Path)
parser.add_argument("scratch", type=Path)
parser.add_argument("--gguf", type=Path, help="Optional pinned stories260K model for real CPU generation")
parser.add_argument("--llama", type=Path, help="llama-completion executable for the optional control")
args = parser.parse_args()
if (args.gguf is None) != (args.llama is None):
    parser.error("--gguf and --llama must be supplied together")
adapter = args.adapter.resolve(strict=True)
scratch = args.scratch.resolve()
scratch.mkdir(parents=True, exist_ok=True)
private = scratch / "home"
private.mkdir(exist_ok=True)

def model_checkout():
    checkout = scratch / "tokenizer-v2"
    if not (checkout / "model.safetensors").is_file():
        terms = {"[UNK]": 0, "[PAD]": 1, "plain": 2, "café": 3}
        tokenizer = Tokenizer(WordLevel(terms, unk_token="[UNK]"))
        tokenizer.pre_tokenizer = Whitespace()
        fast = PreTrainedTokenizerFast(tokenizer_object=tokenizer, pad_token="[PAD]", unk_token="[UNK]",
                                        model_input_names=["input_ids", "attention_mask"])
        config = GPT2Config(vocab_size=len(terms), n_layer=1, n_head=2, n_embd=8, n_positions=16,
                            pad_token_id=1, eos_token_id=None, bos_token_id=None)
        model = GPT2LMHeadModel(config)
        with torch.no_grad():
            for param in model.parameters():
                param.zero_()
            model.transformer.ln_f.weight.fill_(1)
            for i in range(len(terms)):
                model.transformer.wte.weight[i, i] = 1
        model.save_pretrained(checkout, safe_serialization=True)
        fast.save_pretrained(checkout)
    return checkout

def request(prompt, *, raw=True):
    return (json.dumps({"prompt": prompt, "max_new_tokens": 2}, ensure_ascii=not raw) + "\n").encode("utf-8")

def run(label, checkout, payload, *, locale="C", backend=None):
    env = {name: val for name, val in os.environ.items()
           if name not in ("PYTHONIOENCODING", "PYTHONHOME", "PYTHONPATH", "BTX_LLAMA_CLI")}
    env.update(LC_ALL=locale, LANG=locale, PYTHONCOERCECLOCALE="0", PYTHONUTF8="0", HOME=str(private),
               HF_HOME=str(scratch / "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               OMP_NUM_THREADS="1", TOKENIZERS_PARALLELISM="false")
    if backend:
        env.update(BTX_LLAMA_CLI=str(backend), BTX_LLAMA_NGL="0", BTX_GENERATE_TIMEOUT_S="14",
                   LLAMA_ARG_DEVICE="none", LLAMA_ARG_FIT="off", LLAMA_ARG_KV_OFFLOAD="0")
    result = subprocess.run([sys.executable, "-B", str(adapter), "--dir", str(checkout)],
                            env=env, input=payload, capture_output=True, timeout=30)
    raw_output = result.stdout.decode("utf-8")
    raw_error = result.stderr.decode("utf-8", "replace")
    print(f"{label} exit={result.returncode} json_lines={len(raw_output.splitlines())}", flush=True)
    if raw_error and result.returncode and not raw_output:
        print(raw_error.splitlines()[-1], flush=True)
    decoded = json.loads(raw_output) if raw_output else {}
    print(json.dumps(decoded, sort_keys=True), flush=True)
    if decoded:
        assert len(raw_output.splitlines()) == 1
    return result.returncode, decoded

synthetic_checkout = scratch / "mock"
synthetic_checkout.mkdir(exist_ok=True)
(synthetic_checkout / "check.gguf").touch()
mock = scratch / "mock-runner"
mock.write_text(f"#!{sys.executable}\nimport os, sys\n"
    "prompt = sys.argv[sys.argv.index('-p')+1]\n"
    "data = b'plain' if prompt == 'plain' else bytes.fromhex('636166c3a920e697a5e69cac')\n"
    "os.write(1, data + bytes([10]))\n", encoding="ascii")
mock.chmod(0o700)

checkout = model_checkout()
escaped = run("SafeTensors ASCII escaped Unicode", checkout, request("café", raw=False))
unicode_control = run("SafeTensors UTF-8 locale raw Unicode", checkout, request("café"), locale="en_US.UTF-8")
unicode_target = run("SafeTensors ASCII raw Unicode", checkout, request("café"))
ascii_control = run("SafeTensors ASCII plain prompt", checkout, request("plain"))
mock_unicode_control = run("GGUF UTF-8 locale UTF-8 completion", synthetic_checkout,
                           request("write a multilingual answer"), locale="en_US.UTF-8", backend=mock)
mock_unicode_target = run("GGUF ASCII locale UTF-8 completion", synthetic_checkout,
                          request("write a multilingual answer"), backend=mock)
mock_ascii = run("GGUF ASCII locale ASCII completion", synthetic_checkout, request("plain"), backend=mock)
real = None
if args.gguf:
    weights = args.gguf.resolve(strict=True)
    assert hashlib.sha256(weights.read_bytes()).hexdigest() == "047bf46455a544931cff6fef14d7910154c56afbc23ab1c5e56a72e69912c04b"
    real = run("Real llama.cpp CPU ASCII control", weights.parent, request("Once upon a time"),
               backend=args.llama.resolve(strict=True))
malformed = run("Malformed JSON control", checkout, b'{"prompt":\n')

def successful(result):
    return result[0] == 0 and result[1].get("generated") is True

assert successful(escaped) and escaped[1]["device"] == "cpu" and escaped[1]["text"] == "café café"
assert unicode_control == escaped
assert successful(ascii_control) and ascii_control[1]["text"] == "plain plain"
assert successful(mock_unicode_control) and mock_unicode_control[1]["text"] == "café 日本"
assert successful(mock_ascii) and mock_ascii[1]["text"] == "plain"
if real is not None:
    assert successful(real) and real[1]["text"]
assert malformed[0] == 2 and malformed[1].get("generated") is False and "stdin json" in malformed[1]["error"]
print("Healthy and refusal controls passed.", flush=True)
errors = []
if unicode_target != escaped:
    errors.append("Raw UTF-8 prompt changed or failed in the ASCII service locale")
if mock_unicode_target != mock_unicode_control:
    errors.append("UTF-8 GGUF completion changed or did not produce JSON")
for error in errors:
    print(error, flush=True)
assert not errors, errors
print("Both locale-sensitive generation boundaries passed.", flush=True)
