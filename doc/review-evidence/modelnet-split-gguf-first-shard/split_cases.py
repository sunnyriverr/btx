import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
from shutil import copyfile
import sys
from unittest.mock import patch

root = Path.cwd()
variant = sys.argv[1]
source = root / variant / "contrib/modelnet/generate_local.py"
spec = importlib.util.spec_from_file_location("adapter", source)
adapter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adapter)

parts = sorted((root / "cases/split").glob("*.gguf"))
assert len(parts) >= 2
backend = next((root / "backend").rglob("llama-completion"))
single = root / "cases/single"
single.mkdir(exist_ok=True)
copyfile(Path(sys.argv[2]) / "checkout/stories260K.gguf", single / "stories260K.gguf")
incomplete = root / "cases/missing-first"
incomplete.mkdir(exist_ok=True)
for part in parts[1:]:
    copyfile(part, incomplete / part.name)
copyfile(single / "stories260K.gguf", incomplete / "unrelated.gguf")
home = root / "disposable-home"
home.mkdir(exist_ok=True)
orig_glob = Path.rglob
for label, checkout, order, expected in (
    ("second-first", parts[0].parent, parts[1:] + parts[:1], variant != "stock"),
    ("first-first", parts[0].parent, parts, True),
    ("single", single, list(single.glob("*.gguf")), True),
    ("missing-first", incomplete, [*(incomplete / p.name for p in parts[1:]), incomplete / "unrelated.gguf"], False),
):
    def ordered(path, pattern, *args, **kwargs):
        if path == checkout and pattern == "*.gguf":
            return iter(order)
        return orig_glob(path, pattern, *args, **kwargs)

    observed_args = []
    orig_run = adapter.subprocess.run
    def recording_run(command, **kwargs):
        observed_args.append(Path(command[command.index("-m")+1]).name)
        reply = orig_run(command, **kwargs)
        if reply.returncode:
            for line in reply.stderr.splitlines():
                if "first split" in line.lower() or "first shard" in line.lower():
                    print("Native diagnostic:", line.strip(), file=sys.stderr)
        return reply

    output, diagnostics = io.StringIO(), io.StringIO()
    with (patch.object(Path, "rglob", ordered), patch.object(adapter.subprocess, "run", recording_run),
          patch.object(sys, "argv", [str(source), "--dir", str(checkout)]),
          patch.object(sys, "stdin", io.StringIO('{"prompt":"Once upon a time","max_new_tokens":8}\n')),
          patch.dict(os.environ, HOME=str(home), BTX_LLAMA_CLI=str(backend), BTX_LLAMA_NGL="0", BTX_GENERATE_TIMEOUT_S="10"),
          contextlib.redirect_stdout(output), contextlib.redirect_stderr(diagnostics)):
        try:
            adapter.main()
        except SystemExit as exc:
            status = exc.code
        else:
            status = 0

    payload = json.loads(output.getvalue())
    print(f"{variant} {label}: order={[p.name for p in order]}, backend_model={observed_args}, exit={status}, "
          f"generated={payload['generated']}, text_chars={len(payload.get('text',''))}")
    print(diagnostics.getvalue(), end="")
    if expected:
        assert status == 0 and payload["generated"] and payload["text"].strip()
    else:
        assert status != 0 and not payload["generated"]
        print("Adapter refusal:", payload["error"])
        if label == "missing-first" and variant != "stock":
            assert not observed_args and "missing first GGUF shard" in payload["error"]
