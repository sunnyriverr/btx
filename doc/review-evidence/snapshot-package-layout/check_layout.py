"""Exercise the runbook's path selection in a disposable tree; never start a node."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

stock, candidate, members = map(Path, sys.argv[1:])
stock_text, candidate_text = stock.read_text(), candidate.read_text()
hashes = {
    "bin/btxd": "62a4412f57b91f68484ad698e545715e96606f143a2854325ae9a7932f1d5b07",
    "bin/btx-cli": "e3df2c1206939dc0c8bf9a1668e264518197bdeb60220baf43e5a0e26fa03c6c",
    "contrib/mining/start-live-mining.sh": "767e83c6494c29e3ba895023e6609882ceab48f0d7b568e8b04ecc55e578abcd",
}

def block(doc, needle):
    matches = [b.strip() for b in re.findall(r"```bash\n(.*?)\n```", doc, re.S) if needle in b]
    assert len(matches) == 1, (needle, matches)
    return matches[0]

def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)

def check(root):
    package = root / "package with spaces"
    copied = root / "bin"
    copied.mkdir()
    build = root / "source build"
    source = root / "source checkout"
    binaries = ["btxd", "btx-cli"]
    for name, digest in hashes.items():
        src = members / name
        assert hashlib.sha256(src.read_bytes()).hexdigest() == digest and os.access(src, os.X_OK)
        dest = package / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copy2(src, dest)
    (package / "lib").mkdir()
    (package / "lib/libssl.so.3").touch()
    for name in binaries:
        stub = f'#!/bin/sh\n[ "$#" -eq 1 ] && [ "$1" = "-version" ] || exit 90\n'
        # Make relative libexec and library-directory selection observable; no ELF is executed.
        bundle_check = 'test -d "$LD_LIBRARY_PATH" && test -f "$LD_LIBRARY_PATH/libssl.so.3" || exit 91\n'
        put(package / f"libexec/{name}.real", stub + bundle_check + f'echo archive:{name}:"$1"\n')
        put(build / f"bin/{name}", stub + f'echo source:{name}:"$1"\n')
    target = source / "contrib/mining/start-live-mining.sh"
    target.parent.mkdir(parents=True)
    shutil.copy2(package / "contrib/mining/start-live-mining.sh", target)

    # Pass only the two commands allowed by the fixture. Never invoke system sudo or change owners.
    prelude = """
set -eu
sudo() {
    if [ "$1" = "-u" ] && [ "$2" = "btx" ]; then
        shift 2
        "$@"
    elif [ "$1" = "install" ] && [ "$2" = "-o" ] && [ "$3" = root ] &&
         [ "$4" = "-g" ] && [ "$5" = root ]; then
        shift 5
        install "$@"
    else
        return 99
    fi
}
"""
    def run(script, cwd=root):
        p = subprocess.run(["/bin/bash", "-c", prelude+script], cwd=cwd, capture_output=True, text=True,
                           env={"PATH":"/usr/bin:/bin:/usr/sbin:/sbin","HOME":str(root)}, timeout=10)
        # Temporary paths vary per execution and contain no operator data.
        detail = (p.stdout or p.stderr).strip().splitlines()
        return {"exit":p.returncode,"line":(detail[0].replace(str(root),"<fixture>") if detail else "")}

    def copied_route(origin):
        install = block(stock_text, "sudo install -o root")
        setup = install.replace("/path/to/btxd", shlex.quote(str(origin / "bin/btxd"))).replace("/var/btx/bin", shlex.quote(str(copied)))
        assert run(setup, cwd=origin / "bin")["exit"] == 0
        version = block(stock_text, "/var/btx/bin/btxd -version").replace("/var/btx/bin", shlex.quote(str(copied)))
        return [run(line) for line in version.splitlines()]

    def revised_route(assignments):
        verify = block(candidate_text, '"$BTX_BIN_DIR/btxd" -version')
        return [run(assignments+"\n"+line) for line in verify.splitlines()]

    before = copied_route(package)
    for name, res in zip(binaries, before):
        assert res["exit"] == 127 and "packaged binary is missing" in res["line"] and res["line"].endswith(f"libexec/{name}.real"), res
    old_helper = block(stock_text, "start-live-mining.sh").split()[0]
    before_helper = run(f"{shlex.quote(old_helper.replace('/var/btx/bin',str(copied)))} --help")
    assert before_helper["exit"] != 0 and "No such file" in before_helper["line"],before_helper

    archive_settings = block(candidate_text, "BTX_ROOT=/opt/btx-0.34.18").replace("/opt/btx-0.34.18",shlex.quote(str(package)))
    source_settings = block(candidate_text,"BTX_BIN_DIR=/path/to/build/bin").replace("/path/to/build/bin",shlex.quote(str(build/"bin"))).replace("/path/to/btx/contrib/mining",shlex.quote(str(target.parent)))
    source_before = copied_route(build)
    intact = [run(shlex.quote(str(package / "bin" / name))+" -version") for name in binaries]
    archive_after, source_after = revised_route(archive_settings), revised_route(source_settings)
    for tag, results in [("archive", intact),("archive",archive_after),("source",source_before),("source",source_after)]:
        assert results[:2] == [{"exit":0,"line":f"{tag}:{name}:-version"} for name in binaries], results
    for res in [archive_after[2],source_after[2]]:
        assert res == {"exit":0,"line":"Usage: start-live-mining.sh [options]"},res

    # Execute the section 8 argv in a shell function that only prints the path and options.
    # A real mining command must never be run here.
    helper_command = block(candidate_text, "--wallet=miner")
    helper_args = run(archive_settings+'\nsudo() { printf "%s|" "$@"; };\n'+helper_command)
    expected = ["-u","btx",str(package/"contrib/mining/start-live-mining.sh"),"--datadir=/var/btx/data",
                "--conf=/var/btx/data/btx.conf","--chain=main","--cli="+str(package/"bin/btx-cli"),
                "--daemon="+str(package/"bin/btxd"),"--wallet=miner",""]
    assert helper_args == {"exit":0,"line":"|".join(expected).replace(str(root),"<fixture>")},helper_args
    section = lambda text: text.split("## 2. Stage And Verify The Snapshot",1)[1].split("## 3. Configure The Mining Node",1)[0]
    assert section(stock_text) == section(candidate_text) and "/var/btx/bin" not in candidate_text
    return {"archive_sha256":"2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50",
            "stock_runbook_sha256":hashlib.sha256(stock.read_bytes()).hexdigest(),
            "candidate_runbook_sha256":hashlib.sha256(candidate.read_bytes()).hexdigest(),"member_sha256":hashes,
            "isolated_wrappers":before,"old_helper":before_helper,"intact_package_control":intact,
            "stock_source_versions":source_before,"revised_archive":archive_after,"revised_source":source_after,
            "section_8_arguments_only":helper_args,"snapshot_verification_section_identical":True}

with tempfile.TemporaryDirectory() as tmp:
    print(json.dumps(check(Path(tmp)), indent=2))
