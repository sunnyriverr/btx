"""Measure the saved Windows daemon graph without executing any build rules."""
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import runpy
import subprocess
import traceback

CONTROL = Path(__file__).resolve().parent
prior = runpy.run_path(str(CONTROL / "daemon-plan.py"))
ROOT, BUILD, SOURCE, RECORDS = (prior[name] for name in ("ROOT", "BUILD", "SOURCE", "RECORDS"))
OLD = "1332e7a6545c19af3fa04da329fd55845aa1981b"
TARGET = "e5b40863045c4ac00f53f75b6d6f753fc30b914f"
MANIFEST = "7133f73a40fe4110b5b52aa3643dd52a9bf85b108009d428d28a30ecab580e61"
COMMANDS = "036b579a598faeba88b192b6bb647875e6a4cb5d7f25e51c7a46cfd05c17e278"
DAEMON = "393b2a2fc5fac5bda577a2b909f6c7d775a26d3e10ca2b8bcddd9eaee729afa1"
KEY = "msvc-959-btxd-checkpoint-46131929127-1"
NINJA = r"C:/ProgramData/chocolatey/bin/ninja.exe"
HASH = prior["get_hash"]
CAPTURE = prior["capture"]
git = prior["git"]


def save(name, value):
    (RECORDS / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def checked(root, name):
    relative = PurePosixPath(name)
    assert not relative.is_absolute() and ".." not in relative.parts and ":" not in name
    path = root.joinpath(*relative.parts)
    assert path.resolve().is_relative_to(root.resolve()), name
    return path


def snapshot(root):
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def restore_files(root, entries, verify_hashes):
    for name, info in entries.items():
        path = checked(root, name)
        current = path.stat()
        assert current.st_size == info["bytes"], name
        if verify_hashes:
            assert HASH(path) == info["sha256"], name
        os.utime(path, ns=(current.st_atime_ns, info["mtime_ns"]))
        assert path.stat().st_mtime_ns == info["mtime_ns"], name


def dry_run(label, env, commands):
    name = f"{label}-dry-run.txt"
    CAPTURE([NINJA, "-C", str(BUILD), "-n", "-v", "-d", "explain", "btxd"], name, env, 90)
    data = (RECORDS / name).read_text(encoding="utf-8")
    rows = re.findall(r"^\[(\d+)/(\d+)\] (.+)$", data, re.M)
    if not rows:
        assert "no work to do" in data, data
    ordered = [command.strip() for index, count, command in rows]
    assert all(int(index) == n and int(count) == len(rows) for n, (index, count, _) in enumerate(rows, 1))
    assert not (Counter(ordered) - Counter(commands)), "Unexpected command outside the saved btxd graph"
    return ordered


def classify(command):
    if "vs_link_exe" in command:
        assert "bin\\btxd.exe" in command.lower() or "bin/btxd.exe" in command.lower()
        return "link", "bin/btxd.exe"
    if "GenerateBuildInfo.cmake" in command:
        return "generator", "src/bitcoin-build-info.h"
    if "generate_embedded.py" in command:
        return "generator", "src/swapnet-generated/swapnet/frozen_sources.h"
    if "cmcldeps.exe RC " in command:
        return "resource", "src/CMakeFiles/btxd.dir/bitcoind-res.rc.res"
    if "lib.exe " in command and "/out:" in command.lower():
        path = re.search(r'/out:(?:"([^"]+)"|(\S+))', command, re.I)
        return "archive", next(x for x in path.groups() if x).replace("\\", "/")
    obj = re.search(r'(?:^|\s)[/-]Fo(?:"([^"]+)"|(\S+))', command, re.I)
    assert obj, command
    path = next(x for x in obj.groups() if x).replace("\\", "/")
    assert path.endswith(".obj") and "test_btx.dir/" not in path and "btx-cli.dir/" not in path
    return "compile", path


def run(result):
    assert os.environ.get("BTX_CHECKPOINT_HIT") == "true", "Saved compiled cache missed"
    _, env = prior["compiler_profile"]()
    _, count = prior["restore_admission"]()
    env["NINJA_STATUS"] = "[%f/%t] "
    assert git("rev-parse", "HEAD").decode().strip() == OLD
    assert not git("status", "--porcelain", "-uno")
    data = gzip.decompress((CONTROL / "checkpoint-manifest.json.gz").read_bytes())
    assert hashlib.sha256(data).hexdigest() == MANIFEST
    manifest = json.loads(data)
    assert manifest["candidate"] == OLD and manifest["cache_key"] == KEY
    build, source = manifest["build_files"], manifest["tracked_source"]
    assert len(build) == 1485 and len(source) == 15051
    assert sum(path.startswith("src/") and path.endswith(".obj") for path in build) == 720
    assert snapshot(BUILD) == set(build), "Restored build inventory differs"
    checkout_files = set(git("ls-files", "-z").decode().strip("\0").split("\0"))
    assert checkout_files == set(source), "Restored checkout inventory differs"
    restore_files(BUILD, build, verify_hashes=True)
    restore_files(SOURCE, source, verify_hashes=False)
    assert build["bin/btxd.exe"]["sha256"] == DAEMON
    assert hashlib.sha256(git("show", "HEAD:vcpkg.json")).hexdigest() == prior["MANIFEST_HASH"]
    result.update(checkpoint_verified=True, restored_dependency_files=count,
                  restored_build_files=len(build), restored_source_timestamps=len(source))
    save("result.json", result)

    cache_text = (BUILD / "CMakeCache.txt").read_text(encoding="utf-8")
    assert f"CMAKE_HOME_DIRECTORY:INTERNAL={SOURCE.as_posix()}" in cache_text
    assert "CMAKE_GENERATOR:INTERNAL=Ninja" in cache_text
    assert "CMAKE_SUPPRESS_REGENERATION:UNINITIALIZED=ON" in cache_text
    CAPTURE([NINJA, "--version"], "ninja-version.txt", env, 10)
    CAPTURE([NINJA, "-C", str(BUILD), "-t", "commands", "btxd"], "saved-commands.txt", env, 30)
    commands = [line.strip() for line in (RECORDS / "saved-commands.txt").read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(commands) == 741
    assert hashlib.sha256(("\n".join(sorted(commands)) + "\n").encode()).hexdigest() == COMMANDS
    assert any("bitcoin_node.dir\\swapnet\\node.cpp.obj" in command for command in commands)
    assert any("btx_swapnet_engine.lib" in command and "vs_link_exe" in command for command in commands)
    CAPTURE([NINJA, "-C", str(BUILD), "-t", "query", "btxd"], "ninja-query-btxd.txt", env, 20)
    baseline = dry_run("baseline", env, commands)

    git("fetch", "--no-tags", "--depth=1", "https://github.com/btxchain/btx.git", TARGET)
    changes = [line.split("\t", 1) for line in git("diff", "--name-status", OLD, TARGET).decode().splitlines()]
    assert changes and all(status == "M" and name in source for status, name in changes)
    for _, name in changes:
        leaf = PurePosixPath(name).name.lower()
        assert leaf not in {"cmakelists.txt", "vcpkg.json", "vcpkg-configuration.json", "cmakepresets.json"}
        assert not name.startswith("cmake/") and not name.lower().endswith((".cmake", ".cmake.in"))
    assert "src/swapnet/node.cpp" in {name for _, name in changes}
    assert "src/shared_p2p/runtime.h" in {name for _, name in changes}
    save("source-delta.json", changes)
    git("checkout", "--detach", TARGET)
    assert git("rev-parse", "HEAD").decode().strip() == TARGET
    assert not git("status", "--porcelain", "-uno")
    assert hashlib.sha256(git("show", "HEAD:vcpkg.json")).hexdigest() == prior["MANIFEST_HASH"]
    changed = {name for _, name in changes}
    for name, info in source.items():
        if name not in changed:
            assert checked(SOURCE, name).stat().st_mtime_ns == info["mtime_ns"], name
    for name in changed:
        assert checked(SOURCE, name).stat().st_mtime_ns > source[name]["mtime_ns"], name

    dirty = dry_run("e5b40863", env, commands)
    before_rows = [classify(x) for x in baseline]
    after_rows = [classify(x) for x in dirty]
    assert ("compile", "src/CMakeFiles/bitcoin_node.dir/swapnet/node.cpp.obj") in after_rows
    assert after_rows[-1] == ("link", "bin/btxd.exe")
    assert snapshot(BUILD) == set(build)
    assert all(HASH(checked(BUILD, name)) == info["sha256"] for name, info in build.items()), "Dry run changed restored files"
    save("actions.json", {"baseline": before_rows, "target": after_rows,
                          "added_by_target": list((Counter(after_rows) - Counter(before_rows)).elements())})
    result.update(complete=True, target=TARGET, source_delta=len(changes), cold_actions=741,
                  baseline_actions=len(baseline), baseline_counts=dict(Counter(kind for kind, _ in before_rows)),
                  target_actions=len(dirty), target_counts=dict(Counter(kind for kind, _ in after_rows)),
                  planned_target="btxd", swapnet_link_inputs_confirmed=True,
                  configure_executed=False, compile_executed=False, archive_executed=False, link_executed=False,
                  saved_build_bytes_unchanged=True)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    RECORDS.mkdir(exist_ok=True)
    report = {"from": OLD, "requested_target": TARGET, "complete": False, "cache_key": KEY}
    try:
        run(report)
    except Exception:
        (RECORDS / "exception.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
    finally:
        save("result.json", report)
