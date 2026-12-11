import json
import os
from pathlib import Path
from shutil import copytree
import subprocess
import sys

from tokenizers import Tokenizer
from tokenizers.models import WordLevel
from tokenizers.pre_tokenizers import Whitespace
import torch
from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast

root=Path.cwd()
case_root=root/"cases"
base=case_root/"root-model"
if not (base/"model.safetensors").exists():
    vocab={"[UNK]":0,"[PAD]":1,"[BOS]":2,"one":3,"two":4,"three":5,"four":6}
    tokenizer=Tokenizer(WordLevel(vocab,unk_token="[UNK]"))
    tokenizer.pre_tokenizer=Whitespace()
    fast=PreTrainedTokenizerFast(tokenizer_object=tokenizer,pad_token="[PAD]",unk_token="[UNK]",bos_token="[BOS]")
    torch.manual_seed(7)
    model=GPT2LMHeadModel(GPT2Config(vocab_size=len(vocab),n_layer=1,n_head=2,n_embd=16,n_positions=32,
        bos_token_id=2,pad_token_id=1,eos_token_id=None))
    model.save_pretrained(base,safe_serialization=True)
    fast.save_pretrained(base)
for label,subdirs in (("nested-model",["models/replica"]),("two-models",["parts/first","parts/second"]),
                      ("root-and-nested",[".","another/model"]),("weights-outside",["model"])):
    for directory in subdirs:
        output=case_root/label/directory
        if not (output/"model.safetensors").exists():
            copytree(base,output,dirs_exist_ok=True)
outside=case_root/"weights-outside/stray.safetensors"
if not outside.exists():
    outside.write_bytes((base/"model.safetensors").read_bytes())
variant=sys.argv[1]
source=root/variant/"contrib/modelnet/generate_local.py"
env=dict(os.environ,HOME=str(root/"private-home"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
         HF_HOME=str(root/"offline-hf"),OMP_NUM_THREADS="1",TOKENIZERS_PARALLELISM="false")
for label in ("root-model","nested-model","two-models","root-and-nested","weights-outside"):
    run=subprocess.run([sys.executable,"-B",source,"--dir",case_root/label],env=env,stdin=None,
       input='{"prompt":"one two","max_new_tokens":4}\n',capture_output=True,text=True,timeout=20)
    data=json.loads(run.stdout)
    expected=label in ("root-model","root-and-nested") or label=="nested-model" and variant!="stock"
    print(f"{variant} {label} exit={run.returncode} generated={data['generated']} "
          f"format={data.get('format')} device={data.get('device')} text={data.get('text')!r}",flush=True)
    if not expected:
        print("Refusal:",data.get("error",""))
    assert data["generated"]==expected and (run.returncode==0)==expected
    if expected:
        assert data["ok"] and data["device"]=="cpu" and data["text"]
