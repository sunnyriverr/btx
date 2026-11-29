"""Exercise tagged test staging through configure, checkout and incremental build."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

REVISION = "d442b6829da24f51bc3f58d360f3447abacbee94"
STAGING_BLOB = "44f77056eb03731c6c459291f851b5f8bc3e171c"
CONFIG_BLOB = "d9f872fbe59b55754f75c3ec595230a2a8980c20"
TEST_SCRIPT = "test/functional/staging_probe.py"
DATA_FILE = "test/functional/staging_probe.json"
FILES = (TEST_SCRIPT, DATA_FILE)
ROOT_CMAKE = """\
cmake_minimum_required(VERSION 3.22)
project(functional_staging_probe LANGUAGES NONE)
file(APPEND "${CMAKE_BINARY_DIR}/configure-invocations.txt" "configured\n")
add_subdirectory(test)
add_custom_target(run_probe ALL
  COMMAND "${PYTHON_EXECUTABLE}" "${CMAKE_BINARY_DIR}/test/functional/staging_probe.py"
  VERBATIM)
"""
PROBE = """\
import json
from pathlib import Path

data = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
print("STAGING_PROBE script={revision} data=" + data["revision"])
"""


def git_blob(payload):
    return hashlib.sha1(f"blob {len(payload)}".encode() + b"\x00" + payload).hexdigest()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args, cwd, log):
    process = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             timeout=45, encoding="utf-8", errors="replace")
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"\n{args!r}\n{process.stdout}")
    if process.returncode:
        raise RuntimeError(f"exit {process.returncode}: {args!r}\n{process.stdout}")
    return process.stdout


def write_revision(src, value):
    (src / TEST_SCRIPT).write_text(PROBE.format(revision=value), encoding="utf-8")
    (src / DATA_FILE).write_text(json.dumps({"revision": value}) + "\n", encoding="utf-8")


def fixture(root, staging, config, *, candidate):
    root.mkdir()
    src, build = root / "src", root / "build"
    src.mkdir()
    log = root / "commands.log"

    def command(*args):
        return run(list(args), src, log)

    def git(*args):
        return command("git", *args).strip()

    def observe():
        output = command("cmake", "--build", str(build))
        marker, = [line.strip() for line in output.splitlines() if line.startswith("STAGING_PROBE ")]
        return {
            "marker": marker,
            "source_sha256": {file: digest(src / file) for file in FILES},
            "staged_sha256": {file: digest(build / file) for file in FILES},
            "same_inode": {file: (src / file).samefile(build / file) for file in FILES},
            "symlinks": {file: (build / file).is_symlink() for file in FILES},
            "configure_count": len((build / "configure-invocations.txt").read_text().splitlines()),
            "built_files": sorted(p.name for p in (build / "test" / "functional").iterdir()),
        }

    def configure():
        command("cmake", "-S", str(src), "-B", str(build), "-G", "Ninja",
                f"-DPYTHON_EXECUTABLE={Path(sys.executable).as_posix()}")

    (src / "CMakeLists.txt").write_text(ROOT_CMAKE, encoding="utf-8")
    (src / "test" / "functional").mkdir(parents=True)
    (src / "test" / "CMakeLists.txt").write_bytes(staging)
    (src / "test" / "config.ini.in").write_bytes(config)
    for name in ("fuzz/test_runner.py", "util/rpcauth-test.py", "util/test_runner.py"):
        path = src / "test" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text("# Staging fixture.\n", encoding="utf-8")

    git("init", "-q")
    git("config", "user.name", "BTX staging fixture")
    git("config", "user.email", "test-fixture@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("config", "core.autocrlf", "false")

    def commit(value):
        write_revision(src, value)
        git("add", ".")
        git("commit", "-qm", f"Fixture revision {value}")
        return git("rev-parse", "HEAD")

    first = commit("A")
    second = commit("B")
    git("checkout", "--detach", first)
    configure()
    initial = observe()
    assert initial["marker"] == "STAGING_PROBE script=A data=A", initial
    assert initial["source_sha256"] == initial["staged_sha256"], initial
    time.sleep(1.1)
    git("checkout", "--detach", second)
    incremental = observe()
    assert all(incremental["source_sha256"][file] != initial["source_sha256"][file] for file in FILES)

    cache = src / "test" / "functional" / "__pycache__"
    cache.mkdir()
    (cache / "staging_probe.cpython-311.pyc").write_bytes(b"not a tracked test input")
    cached = observe()
    assert cached == incremental, (incremental, cached)
    recovered = None

    if os.name == "nt":
        assert not any(initial["symlinks"].values()) and not any(incremental["symlinks"].values())
        if candidate:
            assert incremental["marker"] == "STAGING_PROBE script=B data=B", incremental
            assert incremental["staged_sha256"] == incremental["source_sha256"], incremental
            assert incremental["configure_count"] == initial["configure_count"] + 1, incremental
        elif incremental["marker"] == "STAGING_PROBE script=A data=A":
            assert incremental["staged_sha256"] == initial["staged_sha256"], incremental
            assert incremental["configure_count"] == initial["configure_count"], incremental
            configure()
            recovered = observe()
            assert recovered["marker"] == "STAGING_PROBE script=B data=B", recovered
            assert recovered["staged_sha256"] == recovered["source_sha256"], recovered
    else:
        assert all(initial["symlinks"].values()) and all(incremental["symlinks"].values()), incremental
        assert incremental["marker"] == "STAGING_PROBE script=B data=B", incremental
        assert incremental["staged_sha256"] == incremental["source_sha256"], incremental
        assert incremental["configure_count"] == initial["configure_count"], incremental

    return {"fixture_commits": [first, second], "initial": initial, "incremental": incremental,
            "after_python_cache": cached, "manual_configure": recovered}


def main(args):
    args.records.mkdir(parents=True, exist_ok=False)
    src = args.source / "test"
    staging = (src / "CMakeLists.txt").read_bytes().replace(b"\r\n", b"\n")
    config = (src / "config.ini.in").read_bytes().replace(b"\r\n", b"\n")
    assert git_blob(staging) == STAGING_BLOB and git_blob(config) == CONFIG_BLOB
    marker = b"    set(symlink)\n"
    assert staging.count(marker) == 1
    added = (b"    # Git can replace a source file without updating its staged hard link or copy.\n"
             b'    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/${script}")\n')
    candidate = staging.replace(marker, marker + added)
    assert candidate != staging

    report = {"platform": platform.platform(), "revision": REVISION, "stock_blob": STAGING_BLOB,
              "candidate_sha256": hashlib.sha256(candidate).hexdigest(), "qualified": False}
    try:
        with tempfile.TemporaryDirectory(prefix="btx-staging-") as scratch:
            root = Path(scratch)
            report["tools"] = {prog: run([prog, "--version"], root, args.records / "tools.log").splitlines()[0]
                               for prog in ("git", "cmake", "ninja")}
            try:
                stock = report["stock"] = fixture(root / "stock", staging, config, candidate=False)
                if os.name == "nt" and stock["manual_configure"] is None:
                    report["outcome"] = "stock_did_not_reproduce"
                    return
                report["candidate"] = fixture(root / "candidate", candidate, config, candidate=True)
                report["outcome"] = "windows_before_after" if os.name == "nt" else "posix_unchanged"
                report["qualified"] = True
            finally:
                for name in ("stock", "candidate"):
                    log = root / name / "commands.log"
                    if log.exists():
                        shutil.copyfile(log, args.records / f"{name}.log")
    finally:
        (args.records / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--records", type=Path, required=True)
    main(parser.parse_args())
