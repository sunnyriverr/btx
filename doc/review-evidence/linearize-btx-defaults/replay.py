"""Replay the release example against one exact offline genesis record."""
from pathlib import Path
import hashlib
import struct
import subprocess
import sys
import tempfile

tools = Path(sys.argv[1]).resolve() / "contrib/linearize"
genesis = bytes.fromhex(Path(__file__).with_name("main-genesis.hex").read_text())
identity = hashlib.sha256(hashlib.sha256(genesis[8:190]).digest()).digest()[::-1].hex()
assert identity == "75a998a39d2d6e25a9ca7de2cc659309c4105839c06cd435ba2b1aabf0fa4601"
assert genesis[:4].hex() == "b7545801" and struct.unpack("<I", genesis[4:8])[0] == len(genesis) - 8
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / "blk00000.dat").write_bytes(genesis)
    (root / "hashlist.txt").write_text(identity + "\n")
    (root / "case.cfg").write_text((tools / "example-linearize.cfg").read_text() + "\ninput=.\noutput_file=output.dat\n")
    subprocess.run([sys.executable, tools / "linearize-data.py", "case.cfg"], cwd=root, check=True, timeout=10)
    output = root / "output.dat"
    if not output.exists() or output.read_bytes() != genesis:
        sys.exit("The example failed to export the requested BTX genesis")
    print("PASS: the output matches the original BTX genesis record")
