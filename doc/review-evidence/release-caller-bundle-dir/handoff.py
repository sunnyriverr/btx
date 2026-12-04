"""Exercise both real release entry points with disposable downstream command doubles."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


STUB = '''
import hashlib
import json
from pathlib import Path
import shutil
import sys


ASSET = b"BTX release handoff fixture\\n"
MANIFEST = "btx-release-manifest.json"


def archive_filename(version, platform, _format):
    return f"btx-{version}-x86_64-linux-gnu.tar.gz"


def arg(name):
    return sys.argv[sys.argv.index(name) + 1]


def checked_manifest(path, stage):
    if not path.is_file():
        raise SystemExit(f"{stage}: bundle manifest is missing")
    body = json.loads(path.read_text())
    archive = path.parent / body["archive"]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == body["sha256"]
    return body["sha256"]


def note(name, value):
    Path(name + ".trace").write_text(str(value) + "\\n")


def main():
    name = Path(__file__).name
    if name == "package_release_archive.py":
        dest = Path(arg("--output-dir")) / archive_filename(arg("--version"), arg("--platform-id"), None)
        dest.write_bytes(ASSET)
    elif name == "verify_release_btxd.py":
        assert Path(arg("--archive")).read_bytes() == ASSET
    elif name == "collect_release_assets.py":
        bundle = Path(arg("--output-dir"))
        bundle.mkdir()
        source = Path(arg("--source"))
        src = next(source.glob("*.tar.gz")) if source.is_dir() else source
        shutil.copy2(src, bundle / src.name)
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        (bundle / MANIFEST).write_text(json.dumps({"archive": src.name, "sha256": digest}))
        note("collect", digest)
    elif name == "publish_github_release.py":
        assert "--dry-run" in sys.argv and "--publish" not in sys.argv
        note("dry-run", checked_manifest(Path(arg("--bundle-dir")) / MANIFEST, "dry-run"))
    elif name == "btx-agent-setup.py":
        note("smoke", checked_manifest(Path(arg("--release-manifest")), "smoke"))


if __name__ == "__main__":
    main()
'''


ASSET = b"BTX release handoff fixture\n"
DIGEST = hashlib.sha256(ASSET).hexdigest()
MANIFEST = "btx-release-manifest.json"


def run(source, engine, path_kind):
    with TemporaryDirectory(prefix="btx-release-paths-") as temp:
        root = Path(temp).resolve()
        caller, checkout = root / "operator", root / "checkout"
        caller.mkdir()
        scripts = checkout / "scripts/release"
        scripts.mkdir(parents=True)
        smoke = checkout / "contrib/faststart/btx-agent-setup.py"
        smoke.parent.mkdir(parents=True)
        smoke.write_text(STUB)
        for name in ("package_release_archive.py", "verify_release_btxd.py",
                     "collect_release_assets.py", "publish_github_release.py"):
            (scripts / name).write_text(STUB)
        launcher = scripts / ("cut_release.py" if engine == "Guix" else "cut_local_release.py")
        shutil.copyfile(source / launcher.name, launcher)
        entry = "staged bundle"
        expected = caller / entry
        wrong = checkout / entry
        output = entry if path_kind == "relative" else str(expected)
        command = [sys.executable, str(launcher), "--repo-root", str(checkout),
                   "--tag", "v0.0.0", "--bundle-dir", output, "--smoke-platform", "linux-x86_64"]
        if engine == "Guix":
            host = "x86_64-linux-gnu"
            archive = checkout / "guix-build-0.0.0/output" / host / "btx-0.0.0-x86_64-linux-gnu.tar.gz"
            archive.parent.mkdir(parents=True)
            archive.write_bytes(ASSET)
            command += ["--guix-host", host]
        else:
            daemon, cli = caller / "btxd", caller / "btx-cli"
            daemon.touch()
            cli.touch()
            command += ["--platform-spec", "linux-x86_64;btxd;btx-cli"]
        result = subprocess.run(command, cwd=caller, capture_output=True, text=True, timeout=15, check=False)
        at_caller, at_checkout = (expected / MANIFEST).is_file(), (wrong / MANIFEST).is_file()
        stages = {name: (checkout / f"{name}.trace").read_text().strip()
                  for name in ("collect", "dry-run", "smoke") if (checkout / f"{name}.trace").exists()}
        summary_correct = False
        if result.returncode == 0:
            summary = json.loads(result.stdout)
            summary_correct = summary["bundle_dir"] == str(expected) and summary["published"] is False
        passed = (result.returncode == 0 and at_caller and not at_checkout and summary_correct
                  and stages == {"collect": DIGEST, "dry-run": DIGEST, "smoke": DIGEST})
        print(f"{engine} {path_kind}: {'PASS' if passed else 'FAIL'}; exit={result.returncode}; "
              f"bundle_at_caller={at_caller}; bundle_in_checkout={at_checkout}; "
              f"stages_with_matching_bytes={','.join(stages)}; summary_matches={summary_correct}")
        if result.returncode and "smoke: bundle manifest is missing" in result.stderr:
            print("  first failing stage: smoke install could not read the requested bundle manifest")
        elif result.returncode:
            print("  unexpected stage error:", result.stderr.replace(str(root), "<fixture>").strip())
        return passed


def main():
    source = Path(sys.argv[1]).resolve() / "scripts/release"
    result = [run(source, engine, kind) for engine in ("Guix", "local binaries")
              for kind in ("relative", "absolute")]
    return 0 if all(result) else 1


if __name__ == "__main__":
    raise SystemExit(main())
