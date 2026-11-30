"""Verify the maintained tests and evidence checker reject two deliberately incorrect exporters."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path(sys.argv[1]).resolve()
check = Path(__file__).resolve().with_name("check_export.py")
failure = 'sys.exit(f"Incomplete block data at height {self.blkCountOut}")'
original = (source / "linearize-data.py").read_text(encoding="utf-8")
if original.count(failure) != 1:
    sys.exit("Run against the patched exporter with its incomplete-record check.")
mutations = {
    "unexpected_exception": 'raise RuntimeError("unexpected exception control")',
    "altered_output": 'self.outF.write(b"X")\n            ' + failure,
}
results = {}
for name, replacement in mutations.items():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        product = root / "linearize-data.py"
        product.write_text(original.replace(failure, replacement), encoding="utf-8")
        maintained = root / "test_linearize_data.py"
        shutil.copy2(source / maintained.name, maintained)
        test = subprocess.run([sys.executable, maintained], capture_output=True, text=True, timeout=15)
        evidence = subprocess.run([sys.executable, check, product], capture_output=True, text=True, timeout=15)
        rows = json.loads(evidence.stdout)
        broken = [row for row in rows if not all(row[k] for k in (
            "expected_output_matches", "expected_status_matches", "expected_diagnostic_matches")) or row["traceback"]]
        assert test.returncode == evidence.returncode == 1, (test, evidence)
        assert {row["case"] for row in broken} == {"truncated_last_block", "truncated_cached_block"}, broken
        if name == "unexpected_exception":
            assert all(row["traceback"] and not row["expected_diagnostic_matches"] for row in broken)
        else:
            assert all(not row["expected_output_matches"] and row["expected_diagnostic_matches"] for row in broken)
        results[name] = dict(maintained_exit=test.returncode, evidence_exit=evidence.returncode, rejected=broken)
print(json.dumps(results, indent=2))
