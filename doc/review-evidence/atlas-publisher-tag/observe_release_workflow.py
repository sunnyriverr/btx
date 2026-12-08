"""Exercise actual Atlas publisher shell steps with a local git remote and upload recorder."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
workflow = Path(sys.argv[1])
document = json.loads(subprocess.check_output(
    ["ruby", "-ryaml", "-rjson", "-e", "puts JSON.generate(YAML.load_file(ARGV[0]))", workflow]
))
job = document["jobs"]["atlas"]
steps = job["steps"]
publisher = next(step for step in steps if step.get("name", "").startswith("Upload to"))
stage = next(step for step in steps if step.get("name") == "Stage the binary")
resolve = next((step for step in steps if step.get("id") == "release"), None)
supported = ["Linux", "Windows", "macOS"]

with tempfile.TemporaryDirectory(prefix="atlas-publisher-", dir=root) as folder:
    work = Path(folder)
    remote = work / "fake" / "btx.git"
    remote.mkdir(parents=True)
    def git(*args):
        return subprocess.check_output(["git", "-C", remote, *args], text=True).strip()
    git("init", "-q")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("commit", "--allow-empty", "-qm", "previous")
    previous = git("rev-parse", "HEAD")
    git("tag", "v0.34.16")
    git("commit", "--allow-empty", "-qm", "selected")
    current = git("rev-parse", "HEAD")
    git("tag", "-am", "fixture annotated tag", "v0.34.18")
    git("tag", "v0.35.0-rc1")
    recorder = work / "gh"
    recorder.write_text("""#!/bin/bash
printf '%s\n' "$*" >> "$RECORD"
if [[ -e "$EXISTS" && "$*" != *--clobber* ]]; then exit 1; fi
printf '%s\n' "$(cat "$4")" >> "$RECORD"
""")
    recorder.chmod(0o755)
    bin_dir = work / "gui/atlas/target/release"
    bin_dir.mkdir(parents=True)
    (bin_dir / "btx-atlas").write_text("synthetic unix binary")
    (bin_dir / "btx-atlas.exe").write_text("synthetic windows binary")
    record = work / "uploads.txt"
    output = work / "output.txt"
    exists = work / "existing-upload"

    def run(index, ref, sha, *, tag="", existing=False, move_after_staging=False):
        if record.exists():
            record.unlink()
        output.write_text("")
        if existing:
            exists.write_text("preserved")
        elif exists.exists():
            exists.unlink()
        runner = supported[index]
        matrix = job["strategy"]["matrix"]["include"][index]
        env = dict(os.environ, PATH=str(work) + os.pathsep + os.environ["PATH"], RUNNER_OS=runner,
                   GITHUB_REF=ref, GITHUB_SHA=sha, GITHUB_SERVER_URL=work.as_uri(),
                   GITHUB_REPOSITORY="fake/btx", RECORD=str(record), EXISTS=str(exists),
                   GITHUB_OUTPUT=str(output), ASSET_SUFFIX=matrix.get("asset_suffix", ""), RELEASE_TAG=tag)
        replacements = {"runner.os": runner, "matrix.asset": matrix.get("asset", ""),
                        "github.repository": "fake/btx"}
        def step(item):
            script = item["run"]
            for name, value in replacements.items():
                script = script.replace("${{ " + name + " }}", value)
            assert "${{" not in script, item["name"]
            return subprocess.run(["/bin/bash", "-e", "-c", script], cwd=work, env=env,
                                  text=True, capture_output=True, timeout=5)
        if resolve:
            target = step(resolve)
            if target.returncode:
                assert not record.exists()
                return ("refused before staging", [])
            selected = dict(line.split("=",1) for line in output.read_text().splitlines())
            assert selected["tag"] == tag
            assert selected["commit"] == git("rev-parse", f"{tag}^{{commit}}")
            checkout = next(step for step in steps if step.get("uses", "").startswith("actions/checkout"))
            assert checkout["with"]["ref"] == "${{ steps.release.outputs.commit }}"
            env["RELEASE_TAG_OID"] = selected["tag_oid"]
        staged = step(stage)
        assert staged.returncode == 0, staged.stderr
        if resolve:
            env["ASSET"] = dict(line.split("=",1) for line in output.read_text().splitlines())["asset"]
        if move_after_staging:
            git("tag", "-f", "v0.34.18", previous)
        uploaded = step(publisher)
        lines = record.read_text().splitlines() if record.exists() else []
        return ("uploaded" if uploaded.returncode == 0 else "upload refused", lines)

    if not resolve:
        for i, runner in enumerate(supported):
            verdict, lines = run(i, "refs/heads/release-0.34.18", current)
            assert verdict == "uploaded" and lines[0].startswith("release upload v0.34.16 btx-0.34.16-atlas-")
            assert "--clobber" in lines[0]
            print(f"Stock {runner}: {lines[0]}")
        sys.exit(0)

    assert run(0, "refs/heads/release-0.34.18", current) == ("refused before staging", [])
    assert run(0, "refs/heads/release-0.34.18", current, tag="not-a-release") == ("refused before staging", [])
    assert run(0, "refs/heads/release-0.34.18", current, tag="v0.99.0") == ("refused before staging", [])
    print("PASS: no input, invalid input and nonexistent tag refused before staging")
    for i, runner in enumerate(supported):
        verdict, lines = run(i, "refs/heads/release-0.34.18", previous, tag="v0.34.18")
        assert verdict == "uploaded"
        assert lines[0].startswith("release upload v0.34.18 btx-0.34.18-atlas-") and "--clobber" not in lines[0]
        assert lines[-1] == ("synthetic windows binary" if runner == "Windows" else "synthetic unix binary")
        print(f"PASS: {runner} stages matching bytes and uses v0.34.18")
    cutoff, lines = run(0, "refs/heads/main", previous, tag="v0.35.0-rc1")
    assert cutoff == "uploaded" and "v0.35.0-rc1 btx-0.35.0-rc1-" in lines[0]
    print("PASS: lightweight release-candidate tag")
    verdict, lines = run(0, "refs/heads/main", current, tag="v0.34.18", existing=True)
    assert verdict == "upload refused" and "--clobber" not in lines[0] and exists.read_text() == "preserved"
    print("PASS: existing-asset refusal stays a failure")
    assert run(0, "refs/heads/main", current, tag="v0.34.18", move_after_staging=True) == ("upload refused", [])
    print("PASS: moved tag refused before upload")
