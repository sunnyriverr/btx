"""Exercise actual release extraction and path selection without booting or mining."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
from unittest import mock


ASSET = "btx-0.34.18-x86_64-linux-gnu.tar.gz"
SHA256 = "2789f335e5a2fe923b611ebe7ff9d5379b62ec7c94dd591097e82236c4ea8e50"
MEMBERS = ("start-live-mining.sh", "stop-live-mining.sh")


def call_installer(script, archive, expect_fixed):
    spec = importlib.util.spec_from_file_location("agent_setup", script)
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    with tempfile.TemporaryDirectory(prefix="btx-handoff-") as temp:
        root = Path(temp)
        os.link(archive, root / ASSET)
        snapshot = root / "snapshot.manifest.json"
        snapshot.write_text('{"chain":"regtest","description":"synthetic control; not loaded"}\n')
        manifest = root / "btx-release-manifest.json"
        manifest.write_text(json.dumps({
            "release_tag": "v0.34.18",
            "checksum_file": "SHA256SUMS",
            "snapshot_manifest": snapshot.name,
            "assets": [
                {"name": ASSET, "sha256": SHA256},
                {"name": snapshot.name, "sha256": installer.sha256_file(snapshot)},
            ],
            "platform_assets": {"linux-x86_64": {
                "platform_id": "linux-x86_64", "asset_name": ASSET, "archive_format": "tar.gz",
            }},
        }))
        (root / "SHA256SUMS").write_text(
            f"{installer.sha256_file(manifest)}  {manifest.name}\n"
            f"{SHA256}  {ASSET}\n{installer.sha256_file(snapshot)}  {snapshot.name}\n"
        )
        archive_prefix = "btx-0.34.18/contrib/mining/"
        with tarfile.open(archive, "r:gz") as package:
            expected = {name: hashlib.sha256(package.extractfile(archive_prefix + name).read()).hexdigest()
                        for name in MEMBERS}
        install = root / "install"
        selected_mining_dir = install / archive_prefix
        launch_order = []

        def simulate(command, *, json_mode):
            name = command[1] if command[0] == sys.executable else command[0]
            path = Path(name)
            if not path.is_file():
                raise FileNotFoundError(f"missing handoff file: {path.name}")
            assert path.is_relative_to(install)
            launch_order.append(path.name)

        def simulate_sync(command):
            assert Path(command[0]).is_relative_to(install)
            launch_order.append("RPC ready")

        output = io.StringIO()
        with mock.patch.object(installer, "SCRIPT_DIR", root / "standalone"), \
                mock.patch.object(installer, "run_logged_subprocess", side_effect=simulate), \
                mock.patch.object(installer, "wait_for_mining_sync", side_effect=simulate_sync), \
                mock.patch.object(installer, "adhoc_codesign_macos_binaries"), contextlib.redirect_stdout(output):
            try:
                rc = installer.main([
                    "--release-manifest", str(manifest), "--platform", "linux-x86_64",
                    "--install-dir", str(install), "--datadir", str(root / "node"),
                    "--preset", "miner", "--chain", "regtest", "--start-mining", "--json",
                ])
            except FileNotFoundError as error:
                assert not expect_fixed and str(error) == "missing handoff file: start-live-mining.sh"
                assert launch_order == ["btx-faststart.py", "RPC ready"]
                assert all(digest(installer, selected_mining_dir / name) == expected[name] for name in MEMBERS)
                return "stock: both helpers extracted and verified, selected start helper was missing outside the archive"

        assert expect_fixed and rc == 0
        assert launch_order == ["btx-faststart.py", "RPC ready", "start-live-mining.sh"]
        result = json.loads(output.getvalue())
        for field, name in zip(("start_live_mining_command", "stop_live_mining_command"), MEMBERS):
            selected = Path(result[field][0])
            assert selected == selected_mining_dir / name
            assert digest(installer, selected) == expected[name]
        return "candidate: archive start and stop bytes matched; bootstrap, readiness and start handoff observed in order"


def digest(installer, file):
    return installer.sha256_file(file)


if __name__ == "__main__":
    stock, candidate, archive = (Path(value).resolve() for value in sys.argv[1:])
    print(call_installer(stock, archive, expect_fixed=False), flush=True)
    print(call_installer(candidate, archive, expect_fixed=True), flush=True)
