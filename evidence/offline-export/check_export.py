"""Run the stock export entry point and inspect its status and on-disk bytes."""
from hashlib import sha256
from pathlib import Path
import json
import struct
import subprocess
import sys
import tempfile


def block(index):
    header = bytearray(80)
    header[:4] = struct.pack("<I", 1)
    header[68:72] = struct.pack("<I", 1700000000 + index)
    payload = b"BTX synthetic block payload" + bytes([index])
    digest = sha256(sha256(header).digest()).digest()[::-1].hex()
    return digest, bytes.fromhex("fabfb5da") + struct.pack("<I", len(header) + len(payload)) + header + payload


def main():
    script = Path(sys.argv[1]).resolve()
    h1, b1 = block(1)
    h2, b2 = block(2)
    results = []
    for label, hashes, data in [
        ("complete", [h1, h2], b1 + b2),
        ("out_of_order", [h1, h2], b2 + b1),
        ("missing_tail", [h1, h2], b1),
        ("wrong_genesis", [h2], b2),
        ("truncated_last_block", [h1, h2], b1 + b2[:-4]),
        ("truncated_cached_block", [h1, h2], None),
    ]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hashes").write_text("\n".join(hashes) + "\n")
            if data is None:
                (root / "blk00000.dat").write_bytes(b2[:-4])
                (root / "blk00001.dat").write_bytes(b1)
            else:
                (root / "blk00000.dat").write_bytes(data)
            output = root / "bootstrap.dat"
            config = root / "linearize.cfg"
            config.write_text(f"genesis={h1}\ninput={root}\nhashlist={root}/hashes\noutput_file={output}\nnetmagic=fabfb5da\n")
            run = subprocess.run([sys.executable, script, config], capture_output=True, text=True, timeout=5)
            output_data = output.read_bytes() if output.exists() else None
            row = dict(case=label, status=run.returncode, bytes_written=len(output_data or b""),
                       complete_archive=output_data == b1 + b2,
                       output_sha256=sha256(output_data).hexdigest() if output_data is not None else None,
                       last_line=(run.stderr or run.stdout).strip().splitlines()[-1].replace(tmp,"<fixture>"))
            results.append(row)
    print(json.dumps(results, indent=2))
    return all(r["status"] == 0 and r["complete_archive"] if r["case"] in ("complete", "out_of_order")
               else r["status"] != 0 and not r["complete_archive"] for r in results)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
