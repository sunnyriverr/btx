import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

work = Path.cwd()
variant = sys.argv[1]
source = work / variant / "contrib/modelnet"
files = ("e2e-all.sh", "e2e-parallel-a.sh", "e2e-os-handler.sh", "install-os-handler.sh")
def shell(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\nset -eu\n" + body + "\n")
    path.chmod(0o755)

for runner in files[:2]:
    for case in ("selected-only", "conflicting", "bin-dir-only", "default", "child-failure"):
        folder = work / "runs" / variant / runner / case
        scripts = folder / "contrib/modelnet"
        scripts.mkdir(parents=True,exist_ok=True)
        for file in files:
            shutil.copy2(source / file, scripts / file)
        text = (scripts / runner).read_text()
        children = set(re.findall(r'\$ROOT/contrib/modelnet/([^"/\s]+\.sh)', text)) - set(files)
        for child in children:
            shell(scripts / child,"exit 0")
        (scripts / "reference").mkdir(exist_ok=True)
        (scripts / "reference/test_v11.py").write_text("")
        tools = folder / "tools"
        shell(tools / "python3", "exit 0")  # Reference suite is unrelated to the dispatch boundary.
        shell(tools / "xdg-mime", """case "$1" in
default) [ "$2" = btx-open.desktop ] && [ "$3" = x-scheme-handler/btx ]
  printf '%s\n' "$2" > "$XDG_CONFIG_HOME/default" ;;
query) [ "$2" = default ] && [ "$3" = x-scheme-handler/btx ]
  cat "$XDG_CONFIG_HOME/default" ;;
*) exit 1 ;;
esac""")
        home = folder / "home"
        home.mkdir(exist_ok=True)
        record = folder / "preview.log"
        record.unlink(missing_ok=True)
        selected = folder / "new build/bin"
        stale = folder / "stale build/bin"
        default = folder / "build-gcc13/bin"
        for label, where in (("selected",selected),("stale",stale),("default",default)):
            for binary in ("test_btx","btxd","btx-cli","btx-modeld"):
                shell(where / binary,"exit 0")
            if case == "selected-only" and label == "default":
                continue
            stub = "exit 1" if case == "child-failure" and label == "selected" else """
[ "$#" -eq 1 ] || exit 1
printf '%s\n' action=preview-only wallet=not-opened "canonical=$1" "copy=$1" display=btx://...
"""
            shell(where / "btx-open", f"""printf '%s\n' '{label}' >> "$SELECTION_LOG"
{stub}""")
        env = {"PATH": str(tools)+":/usr/bin:/bin", "HOME":str(home), "SELECTION_LOG":str(record), "LC_ALL":"C"}
        if case in ("selected-only","conflicting","child-failure"):
            env["BIN"] = str(selected)
        if case in ("conflicting","child-failure"):
            env["BIN_DIR"] = str(stale)
        if case == "bin-dir-only":
            env["BIN_DIR"] = str(selected)
        result = subprocess.run(["/bin/bash",scripts / runner],env=env,capture_output=True,text=True,timeout=30)
        raw=result.stdout+result.stderr
        child=folder/"e2e-scratch/parallel-logs/os_handler.log"
        if child.exists():
            raw+=child.read_text()
        (folder/"verdict.log").write_text(raw)
        observed = record.read_text().splitlines() if record.is_file() else []
        print(f"{variant} {runner} {case}: exit={result.returncode} preview={observed} "
              f"uri_pass={'E2E_OS_HANDLER_USER_LOCAL PASS' in raw}",flush=True)

        if case == "default":
            expected,status="default",0
        elif case == "bin-dir-only":
            expected,status="selected",0
        elif variant == "candidate":
            expected,status="selected",int(case=="child-failure")
        elif case == "selected-only":
            expected,status=None,1
        else:
            expected,status="stale",0
        assert result.returncode==status,(runner,case,raw)
        assert bool(observed)==(expected is not None) and all(o==expected for o in observed),raw
        assert ("E2E_OS_HANDLER_USER_LOCAL PASS" in raw)==(status==0),raw
