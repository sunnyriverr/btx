import hashlib, json, sys, tarfile
from pathlib import Path
root = Path(sys.argv[1])
sha = "2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50"
members = ("bin/btxd", "bin/btx-cli", "contrib/mining/start-live-mining.sh")
wanted = {"btx-0.34.18/" + path: path for path in members}
class Reader:
    def __init__(self):
        self.digest = hashlib.sha256()
        self.size = 0
    def read(self, count):
        chunk = sys.stdin.buffer.read(count)
        self.digest.update(chunk)
        self.size += len(chunk)
        return chunk
reader = Reader()
files = {}
modes = {}
with tarfile.open(fileobj=reader, mode="r|gz") as tar:
    for member in tar:
        path = wanted.get(member.name.removeprefix("./"))
        if path:
            assert member.isfile() and member.size < 256 * 1024
            files[path] = tar.extractfile(member).read()
            modes[path] = member.mode
while reader.read(256 * 1024):
    pass
assert reader.digest.hexdigest() == sha and reader.size == 125494841 and set(files) == set(members)
for path, data in files.items():
    target = root / path
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(data)
    target.chmod(modes[path] & 0o755)
print(json.dumps({"archive_sha256":sha,"archive_bytes":reader.size,"files":{p:hashlib.sha256(v).hexdigest() for p,v in files.items()}},indent=2))
