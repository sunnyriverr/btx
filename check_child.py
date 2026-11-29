"""Qualify functional child output with the real runner and framework logger."""

import argparse
import csv
import json
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile

from check_runner import CASE, execute, redirected_environment, sha256

REVISION = "d442b6829da24f51bc3f58d360f3447abacbee94"
HASHES = {
    "test_runner.py": "ee3a43ddcb68d8ab8fb40377cd69558c124bb00e90dc54765e24a2b747cb8c72",
    "test_framework/test_framework.py": "d5250aba554d00a5dc8e8a85f4157d764b7e4501180753a45794d4a4b0f1974c",
    "combine_logs.py": "106f240f609d66c42014360a6e6590fc3720cb1eb4d0c153618082f5414b7c4e",
}

CHILD = """\
import argparse
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from test_framework.test_framework import BitcoinTestFramework

parser = argparse.ArgumentParser()
parser.add_argument("--tmpdir", type=Path, required=True)
parser.add_argument("--fixture-receipt", type=Path, required=True)
parser.add_argument("--fixture-mode", required=True)
args, _ = parser.parse_known_args()
args.tmpdir.mkdir(parents=True)
fixture = SimpleNamespace(options=SimpleNamespace(tmpdir=str(args.tmpdir), loglevel="INFO", trace_rpc=False))
BitcoinTestFramework._start_logging(fixture)
fixture.log.info("Initializing test directory %s", args.tmpdir)
if args.fixture_mode == "stderr":
    print("FIXTURE-GENUINE-STDERR", file=sys.stderr)
child_exit = 17 if args.fixture_mode == "nonzero" else 0
fixture.log.info("FIXTURE-GENUINE-NONZERO" if child_exit else "FIXTURE-SUCCESS")
args.fixture_receipt.write_text(json.dumps({
    "exit": child_exit,
    "stdout": sys.stdout.encoding,
    "errors": sys.stdout.errors,
    "isatty": sys.stdout.isatty(),
    "path": str(args.tmpdir),
}), encoding="utf-8")
sys.exit(child_exit)
"""


def run_case(root, records, env, name, mode, encoding):
    scratch = root / name
    scratch.mkdir()
    runner = root / "test/functional/test_runner.py"
    summary = scratch / "summary.csv"
    receipt = scratch / "child.json"
    run = execute([
        str(runner), CASE, "--jobs=1", "--combinedlogslen=25",
        f"--configfile={root / 'config.ini'}", f"--tmpdirprefix={scratch}",
        f"--resultsfile={summary}", f"--fixture-receipt={receipt}", f"--fixture-mode={mode}",
    ], {**env, "PYTHONIOENCODING": "utf-8"} if encoding == "utf-8" else env)
    (records / f"{name}.stdout").write_bytes(run.stdout)
    (records / f"{name}.stderr").write_bytes(run.stderr)
    for path in (receipt, summary):
        assert path.exists(), (name, run.returncode, path)
        shutil.copyfile(path, records / f"{name}.{path.suffix[1:]}")
    child = json.loads(receipt.read_text(encoding="utf-8"))
    log = Path(child["path"]) / "test_framework.log"
    shutil.copyfile(log, records / f"{name}.framework.log")
    messages = log.read_text(encoding="utf-8")
    output, errors = run.stdout.decode(encoding), run.stderr.decode(encoding)
    with summary.open(encoding="utf-8", newline="") as handle:
        rows = [row[:2] for row in csv.reader(handle) if row][1:]
    assert "\N{BITCOIN SIGN}_\N{RUNNER}" in child["path"] and not child["isatty"]
    assert "Initializing test directory" in messages and "\N{BITCOIN SIGN}" in messages
    return {
        "runner_exit": run.returncode, "child": child, "summary": rows,
        "unicode_logging_failure": "--- Logging error ---" in output and "UnicodeEncodeError" in output,
        "parent_traceback": "Traceback (most recent call last)" in errors,
        "success": "FIXTURE-SUCCESS" in messages,
        "reported_stderr": "FIXTURE-GENUINE-STDERR" in output,
        "reported_nonzero": "FIXTURE-GENUINE-NONZERO" in output,
        "combined_logs": "Combined log for" in output and "Initializing test directory" in output,
    }


def verify(case, child_exit, passed):
    result = "Passed" if passed else "Failed"
    assert case["child"]["exit"] == child_exit, case
    assert case["runner_exit"] == (0 if passed else 1), case
    assert case["summary"] == [[CASE, result], ["ALL", result]], case
    assert not case["parent_traceback"], case


def qualify(args):
    source = args.source / "test/functional"
    for name, expected in HASHES.items():
        assert sha256(source / name) == expected, name
    args.records.mkdir(parents=True, exist_ok=False)
    report = {"revision": REVISION, "platform": platform.platform(), "python": platform.python_version(), "cases": {}}
    try:
        env, report["streams"] = redirected_environment()
        with tempfile.TemporaryDirectory(prefix="btx-child-output-") as directory:
            root = Path(directory)
            functional = root / "test/functional"
            shutil.copytree(source, functional, ignore=shutil.ignore_patterns("__pycache__"))
            (functional / CASE).write_text(CHILD, encoding="utf-8")
            (functional / "create_cache.py").write_text("# This fixture starts no nodes.\n", encoding="utf-8")
            (root / "config.ini").write_text(
                f"[environment]\nSRCDIR={root.as_posix()}\nBUILDDIR={root.as_posix()}\n"
                "[components]\nENABLE_BITCOIND=true\n", encoding="utf-8",
            )
            cases = report["cases"]
            stock = cases["stock-cp1252"] = run_case(root, args.records, env, "stock-cp1252", "success", "cp1252")
            verify(stock, 0, False)
            assert stock["success"] and stock["unicode_logging_failure"], stock
            runner = functional / "test_runner.py"
            runner.write_bytes(runner.read_bytes().replace(b"\r\n", b"\n"))
            patch = root / "candidate.patch"
            patch.write_bytes(args.patch.read_bytes().replace(b"\r\n", b"\n"))
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", str(patch)], cwd=root, check=True, timeout=15)
            report["candidate_sha256"] = sha256(functional / "test_runner.py")
            for name, mode, encoding, exit_code, passed in (
                ("candidate-cp1252", "success", "cp1252", 0, True),
                ("candidate-stderr", "stderr", "cp1252", 0, False),
                ("candidate-nonzero", "nonzero", "cp1252", 17, False),
                ("candidate-utf8", "success", "utf-8", 0, True),
            ):
                result = cases[name] = run_case(root, args.records, env, name, mode, encoding)
                verify(result, exit_code, passed)
                assert result["child"]["stdout"].lower() == "utf-8" and not result["unicode_logging_failure"], result
                if mode == "stderr":
                    assert result["reported_stderr"] and result["combined_logs"], result
                elif mode == "nonzero":
                    assert result["reported_nonzero"] and result["combined_logs"], result
                else:
                    assert result["success"], result
            report["qualified"] = True
    finally:
        (args.records / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("source", "records", "patch"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    qualify(parser.parse_args())
