from pathlib import Path
import hashlib
import re
import sys
import tarfile

archive = Path(sys.argv[1])
expected_sha256 = '6a653fd730189117ae92bc1f136470b51c798c2d435f379fdcb36677149cc83c'
expected_size = 522476927
digest = hashlib.sha256()
with archive.open('rb') as stream:
    for block in iter(lambda: stream.read(1 << 20), b''):
        digest.update(block)
if archive.stat().st_size != expected_size or digest.hexdigest() != expected_sha256:
    raise SystemExit('Archive bytes differ from GitHub release metadata')
print(f'archive {archive.name} size {expected_size} sha256 {expected_sha256}')
pattern = re.compile(rb'(?<![a-zA-Z0-9])v[0-9]+\.[0-9]+\.[0-9]+(?![a-zA-Z0-9])')
observed = {}
with tarfile.open(archive, 'r|gz') as release:
    for member in release:
        path = Path(member.name)
        if len(path.parts) != 3 or path.parts[1] not in ('libexec', 'bin') or not member.isfile():
            continue
        with release.extractfile(member) as stream:
            if stream.read(4) != b'\x7fELF':
                continue
            found = set()
            pending = b''
            for block in iter(lambda: stream.read(1 << 20), b''):
                current = pending + block
                found.update(m.group().decode() for m in pattern.finditer(current) if m.end() < len(current) - 1)
                pending = current[-64:]
            found.update(m.group().decode() for m in pattern.finditer(pending))
        observed[str(path)] = sorted(found)
for file, versions in sorted(observed.items()):
    print(f'{file} : {", ".join(versions) or "no embedded vX.Y.Z marker"}')
if not any(Path(file).name == 'btxd.real' and 'v0.34.18' in tags
           for file, tags in observed.items()):
    raise SystemExit('Missing expected v0.34.18 daemon marker')
print(f'{len(observed)} ELF tools inventoried. Embedded labels only. No binaries executed.')
