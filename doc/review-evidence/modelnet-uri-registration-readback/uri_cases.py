import os
from pathlib import Path
from shutil import which
import subprocess
import sys

root = Path.cwd()
variant = sys.argv[1]
source = root / variant
dirs = root / (variant + "-environment")
dirs.mkdir(exist_ok=True)
env_bin = dirs / "bin"
env_bin.mkdir(exist_ok=True)
home = dirs / "home"
home.mkdir(exist_ok=True)
for tool in ("awk", "basename", "bash", "cat", "chmod", "cp", "dirname", "env", "grep", "id",
             "ln", "mkdir", "mktemp", "mv", "readlink", "rm", "sh", "touch", "uname"):
    path = env_bin / tool
    if not path.exists():
        path.symlink_to(which(tool))

def shim(name, body):
    path = env_bin / name
    path.write_text("#!/bin/sh\nset -eu\n" + body)
    path.chmod(0o755)
    return path

shim("btx-open", """[ "$#" -eq 1 ] || exit 1
printf '%s\n' action=preview-only wallet=not-opened "canonical=$1" "copy=$1" display=btx://...
""")
xdg = """scheme=x-scheme-handler/btx
receipt="$XDG_CONFIG_HOME/mimeapps.list"
case "$1" in
 default)
   [ "$#" -eq 3 ] && [ "$2" = btx-open.desktop ] && [ "$3" = "$scheme" ]
   printf '%%s=%%s\n' "$scheme" "$2" > "$receipt"
   ;;
 query)
   [ "$#" -eq 3 ] && [ "$2" = default ] && [ "$3" = "$scheme" ]
   [ -f "$receipt" ] || exit 1
   printf '%%s\n' "%s"
   ;;
 *) exit 1 ;;
esac
"""
for case in ("missing-mime", "wrong-default", "correct-default"):
    mime = env_bin / "xdg-mime"
    if case == "missing-mime":
        mime.unlink(missing_ok=True)
    else:
        shim("xdg-mime",xdg % ("other.desktop" if case=="wrong-default" else "btx-open.desktop"))
    env = {"PATH": str(env_bin), "HOME": str(home), "BIN_DIR": str(env_bin), "LC_ALL": "C"}
    result=subprocess.run(["/bin/bash", source / "contrib/modelnet/e2e-os-handler.sh"],
                          env=env, capture_output=True, text=True, timeout=10)
    combined=result.stdout+result.stderr
    Path(f"{variant}-{case}.log").write_text(combined)
    user_pass="E2E_OS_HANDLER_USER_LOCAL PASS" in combined
    end_pass="E2E_OS_HANDLER PASS" in combined
    print(f"{variant} {case}: exit={result.returncode} user_pass={user_pass} end_pass={end_pass}")
    print(combined,end="")
    expected=(variant=="stock" or case=="correct-default")
    assert (result.returncode==0)==expected,(case,combined)
    assert user_pass==expected and end_pass==expected
