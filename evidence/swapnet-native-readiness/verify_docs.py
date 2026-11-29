#!/usr/bin/env python3
"""Verify the guide from a BTX checkout. Only the CLI transport is simulated."""
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import Mock

def command_stub():
    assert sys.argv[1:] == ["-regtest=1", "-stdin", "getswapreadiness"]
    assert json.loads(sys.stdin.read()) == {}
    from swapnet.authorization import Principal
    from swapnet.market_application import Application
    from swapnet.store import Store
    app = Application(Store(Path(os.environ["TEST_JOURNAL"])), "1" * 64, Mock(), None, {}, None)
    try:
        print(json.dumps(app.rpc(Principal("fixture", False, ""), "getswapreadiness", {})))
        assert app.store.db.execute("SELECT count(*) FROM reservations").fetchone()[0] == 0
    finally:
        app.close()

def main():
    root = Path.cwd()
    docs = root / "doc/swapnet"
    guide = (docs / "LIQUIDITY_CONTROLS.md").read_text()
    native = (root / "src/rpc/swapnet.cpp").read_text()
    registered = set(re.findall(r'\{"swapnet", &(\w+)\}', native))
    rpc = (docs / "RPC.md").read_text()
    general = set(re.findall(r"^## (\w+)$", rpc, re.M))
    market = set(re.findall(r"^\| `(\w+)`", (docs / "RPC_MARKET.md").read_text(), re.M))
    assert general | market == registered
    assert len(registered) == 56
    assert "getswaponboarding" not in registered
    assert {"previewswap", "confirmswap", "getswapreadiness"} <= market
    assert "getswaptradepreview" in general
    assert "see doc/swapnet/RPC.md" in native
    assert "(RPC_MARKET.md)" in rpc, "native help target omits the public-market request reference"
    command = re.search(r"`(python3 contrib/swapnet/tools/btx_market.py --regtest status)`", guide)
    assert command, "current native readiness command is missing from the liquidity guide"
    current = guide.split("## Earlier liquidity API")[0]
    links = re.findall(r"\]\(([^)]+)\)", current)
    assert set(links) == {"CLI_MARKET.md", "RPC_MARKET.md", "RPC.md#getswaptradepreview"}
    for link in links + ["RPC_MARKET.md", "#getswaptradepreview"]:
        name, _, anchor = link.partition("#")
        page = docs / (name or "RPC.md")
        assert page.is_file()
        if anchor:
            assert f"## {anchor}" in page.read_text().splitlines()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        shutil.copy(__file__, folder / "btx-cli")
        (folder / "btx-cli").chmod(0o755)
        search_path = os.pathsep.join((str(folder), str(Path(sys.executable).parent), os.environ["PATH"]))
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", TEST_JOURNAL=str(folder / "state.sqlite"),
                   PYTHONPATH=str(root / "contrib/swapnet"), PATH=search_path)
        run = subprocess.run(shlex.split(command[1]), env=env, text=True, capture_output=True, timeout=15)
        assert run.returncode == 0, run.stderr
        answer = json.loads(run.stdout)
        assert answer["wallet_loaded"] is False and answer["automatic_spend_atoms"] == "0"
        assert answer["advertised_pairs"] == [] and answer["peer_count"] == 0
        print(json.dumps({"command": command[1], "registered_methods": len(registered),
                          "general_sections": len(general), "market_rows": len(market),
                          "catalog_entries": len(json.loads((docs / "rpc-catalog.json").read_text())["methods"]),
                          "links_and_anchor": "pass", "readiness": answer}, indent=2))

if __name__ == "__main__":
    command_stub() if Path(sys.argv[0]).name == "btx-cli" else main()
