from importlib.metadata import distribution
from pathlib import Path
import runpy
import struct
import subprocess
import sys
import tempfile
import zipfile

root = Path(sys.argv[1]).resolve()
package_source = root / "scripts/release/package_release_archive.py"
fixtures = runpy.run_path(str(root / "test/util/verify_release_btxd_test.py"))
inputs = runpy.run_path(str(package_source))["SUPPORT_FILES"]

pip = distribution("pip")
def launcher(name):
    entry = next(x for x in pip.files if x.name == name)
    return Path(pip.locate_file(entry)).read_bytes()

def machine(data):
    offset = struct.unpack_from("<I", data, 60)[0]
    assert data[offset:offset+4] == b"PE\0\0"
    return struct.unpack_from("<H", data, offset+4)[0]

amd64 = launcher("t64.exe")
arm64 = launcher("t64-arm.exe")
x86 = launcher("t32.exe")
assert (machine(amd64), machine(arm64), machine(x86)) == (0x8664, 0xaa64, 0x014c)

with tempfile.TemporaryDirectory(prefix="btx-paired-win64-") as directory:
    work = Path(directory)
    source = work / "support"
    for rel in inputs:
        dst = source / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text("Test support fixture\n")
    btxd = work / "btxd.exe"
    cli = work / "btx-cli.exe"
    util = work / "btx-util.exe"
    btxd.write_bytes(fixtures["make_pe"]([]))
    cli.write_bytes(amd64)
    util.write_bytes(amd64)
    output = work / "out"
    archive = output / "btx-0.34.18-x86_64-w64-mingw32.zip"
    command = [
        sys.executable, str(package_source), "--version", "0.34.18", "--platform-id", "windows-x86_64",
        "--btxd", str(btxd), "--btx-cli", str(cli), "--btx-util", str(util),
        "--output-dir", str(output), "--source-root", str(source),
    ]
    def package():
        return subprocess.run(command, capture_output=True, text=True, timeout=15)
    healthy = package()
    assert healthy.returncode == 0, healthy.stderr
    good_bytes = archive.read_bytes()
    with zipfile.ZipFile(archive) as staged:
        assert staged.read("btx-0.34.18/bin/btx-cli.exe") == amd64
        assert staged.read("btx-0.34.18/bin/btx-util.exe") == amd64
    print("all-x64 accepted; emitted ZIP preserves exact companion bytes")
    passed = True
    for tool, wrong in ((cli, arm64), (util, x86), (cli, b"Ordinary text, no PE header")):
        archive.write_bytes(good_bytes)
        tool.write_bytes(wrong)
        result = package()
        unchanged = archive.read_bytes() == good_bytes
        if result.returncode == 0:
            with zipfile.ZipFile(archive) as staged:
                member = staged.read(f"btx-0.34.18/bin/{tool.name}")
            assert member == wrong
            emitted = f" emitted-machine={machine(member):#06x}" if member.startswith(b"MZ") else " emitted-non-PE"
        else:
            emitted = ""
        print(f"{tool.name} input={'PE '+hex(machine(wrong)) if wrong.startswith(b'MZ') else 'non-PE'} "
              f"exit={result.returncode} prior-preserved={unchanged}{emitted}")
        if result.returncode != 0:
            print(result.stderr.strip().splitlines()[-1])
        passed &= result.returncode != 0 and unchanged
        tool.write_bytes(amd64)
    if not passed:
        sys.exit(1)
