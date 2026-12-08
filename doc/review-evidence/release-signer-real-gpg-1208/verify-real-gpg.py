#!/usr/bin/env python3
"""Exercise the signed-bundle handoff with temporary OpenPGP keys."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.request import urlopen


BASE = "9bd47ea80070612eda68f838e0b680f0ac579592"
PR_HEAD = "fe24d9cbab50940ea91f6648c6610714f25063d8"
PR_BLOB = "7ed55835310efd0132d61d29dbf8ab2fe4863486"
SCRIPTS = {
    "collect_release_assets.py": "fff249cd3e5d12c45cce0b3bcf19c0de29907e04",
    "verify_release_btxd.py": "5d02a6bd511c541090d7e39816a6628257099849",
    "publish_github_release.py": "8c989445a704ae68f22499567995a605bb79cffc",
    "sign_release_bundle.py": "3603bea5f1a8e3d60aca748bb6197693dbe05c43"
}
SIGNER = "sign_release_bundle.py"
PUBLISHER = "publish_github_release.py"
MANIFEST = "btx-release-manifest.json"
CHECKSUMS = "SHA256SUMS"
SIGNATURE = "SHA256SUMS.asc"
TAG = "v0.0.0-signer-fixture"


def require(condition, label):
    if not condition:
        raise RuntimeError(label)


def fetch(repo, head, name, blob):
    url = f"https://raw.githubusercontent.com/{repo}/{head}/scripts/release/{name}"
    with urlopen(url, timeout=30) as response:
        contents = response.read()
    header = f"blob {len(contents)}".encode() + b"\x00"
    require(hashlib.sha1(header + contents).hexdigest() == blob, f"unexpected Git blob for {name}")
    return contents


def install_scripts(root):
    stock = root / "stock"
    stock.mkdir()
    for name, blob in SCRIPTS.items():
        (stock / name).write_bytes(fetch("btxchain/btx", BASE, name, blob))
    tested_signer = fetch("sunnyriverr/btx", PR_HEAD, SIGNER, PR_BLOB)
    original = (stock / SIGNER).read_bytes()
    old_line = b"    _, manifest = publisher.ensure_bundle(bundle_dir)\n"
    new_line = b"    _, manifest, _ = publisher.ensure_bundle(bundle_dir)\n"
    require(original.count(old_line) == 1, "stock signer no longer has the expected call")
    require(original.replace(old_line, new_line) == tested_signer, "PR signer has other differences")
    candidate = root / "candidate"
    shutil.copytree(stock, candidate)
    (candidate / SIGNER).write_bytes(tested_signer)
    print(f"Release scripts verified at {BASE}; exact #1190 signer verified at {PR_HEAD}")


def capture(args, env):
    return subprocess.run(args, env=env, text=True, capture_output=True, timeout=30)


def checked(args, env):
    result = capture(args, env)
    require(result.returncode == 0, result.stderr)
    return result.stdout


def make_key(label, env):
    name = f"BTX disposable signer {label} <{label.lower()}@example.invalid>"
    checked(["gpg", "--batch", "--pinentry-mode", "loopback", "--passphrase", "",
             "--quick-generate-key", name, "ed25519", "sign", "0"], env)
    records = checked(["gpg", "--batch", "--with-colons", "--list-keys", name], env)
    return next(row.split(":")[9] for row in records.splitlines() if row.startswith("fpr:"))


def make_bundle(root):
    root.mkdir()
    manifest = {
        "format_version": 1,
        "release_tag": TAG,
        "source_repository": "btxchain/btx",
        "source_commit": BASE,
        "checksum_file": CHECKSUMS,
        "signature_file": None,
    }
    (root / MANIFEST).write_text(json.dumps(manifest) + "\n")
    (root / "marker.dat").write_bytes(b"BTX release signing fixture\n")
    rows = []
    for path in sorted(root.iterdir()):
        rows.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n")
    (root / CHECKSUMS).write_text("".join(rows))


def bundle_bytes(root):
    return {path.name: path.read_bytes() for path in root.iterdir()}


def sign(root, bundle, actual, expected, env):
    return capture([sys.executable, str(root / SIGNER), "--bundle-dir", str(bundle),
                    "--sign-with", actual, "--expected-signing-fingerprint", expected], env)


def dry_run(root, bundle, expected, env):
    return capture([sys.executable, str(root / PUBLISHER), "--repo", "btxchain/btx",
                    "--tag", TAG, "--bundle-dir", str(bundle), "--target-commit", BASE,
                    "--expected-signing-fingerprint", expected, "--validate-public-release",
                    "--dry-run", "--prerelease"], env)


def main():
    with tempfile.TemporaryDirectory(prefix="btx-signer-") as tmp:
        root = Path(tmp)
        keyring = root / "gnupg"
        keyring.mkdir(mode=0o700)
        env = {key: val for key, val in os.environ.items()
               if key not in {"BTX_GITHUB_TOKEN", "GITHUB_TOKEN", "GH_TOKEN", "GPG_AGENT_INFO"}}
        env.update(GNUPGHOME=str(keyring), LC_ALL="C")
        print(checked(["gpg", "--version"], env).splitlines()[0])
        install_scripts(root)
        first = make_key("First", env)
        other = make_key("Other", env)
        try:
            bundle = root / "bundle"
            make_bundle(bundle)
            original = bundle_bytes(bundle)
            candidate = root / "candidate"
            unsigned = dry_run(candidate, bundle, first, env)
            require(unsigned.returncode != 0 and "must include a declared SHA256SUMS signature" in unsigned.stderr,
                    "unsigned strict dry run did not refuse the missing signature: " + unsigned.stderr)
            print("PASS unsigned fixture is refused by the strict publisher dry run.")
            stock = sign(root / "stock", bundle, first, first, env)
            require(stock.returncode != 0 and "too many values to unpack" in stock.stderr,
                    "unexpected stock outcome: " + stock.stderr)
            require(bundle_bytes(bundle) == original, "stock changed the unsigned bundle")
            print("PASS stock reproduced the unpacking error before signing; unsigned bytes unchanged.")
            wrong = sign(candidate, bundle, other, first, env)
            require(wrong.returncode != 0 and "Checksum signature signer mismatch" in wrong.stderr,
                    "different key did not reach the real fingerprint check: " + wrong.stderr)
            require(bundle_bytes(bundle) == original, "different key did not restore unsigned bytes")
            print("PASS wrong live signature was refused, unsigned bytes restored, and signature removed.")
            retry = sign(candidate, bundle, first, first, env)
            require(retry.returncode == 0, "same-directory retry failed: " + retry.stderr)
            signed = json.loads((bundle / MANIFEST).read_text())
            require(signed["signature_file"] == SIGNATURE and (bundle / SIGNATURE).is_file(),
                    "signed bundle contract incomplete")
            require((bundle / "marker.dat").read_bytes() == original["marker.dat"],
                    "fixture payload changed")
            report = dry_run(candidate, bundle, first, env)
            require(report.returncode == 0, "signed strict dry run failed: " + report.stderr)
            accepted = json.loads(report.stdout)
            require(accepted["signature_file"] == SIGNATURE
                    and first in accepted["verified_signing_fingerprints"]
                    and accepted["target_commit"] == BASE
                    and accepted["draft"] is True,
                    "publisher did not verify the pinned identity")
            print("PASS #1190 signed on same-directory retry; strict publisher dry run verified fingerprint and source.")
        finally:
            capture(["gpgconf", "--kill", "gpg-agent"], env)


if __name__ == "__main__":
    main()
