"""Offline match of the service guide to pinned ModelNet startup semantics."""

from pathlib import Path
import posixpath
import re
import subprocess
import sys


BASE = "328acef6e3d9cfd8607e89fe70be5206a9720ee4"


def git(*args):
    return subprocess.check_output(["git", "--git-dir=delivery.git", *args], text=True)


def source(path):
    return git("show", f"{BASE}:{path}")


service = source("contrib/init/btxd.service")
execstart = re.search(r"^ExecStart=.*", service.replace("\\\n", " "), re.MULTILINE).group()
assert not re.search(r"(?:^|\s)-model(?:net|netrequired|rpcsocket)(?:=|\s|$)", execstart)
node = source("src/init.cpp")
start = node.split("modelnet::HelperLaunchConfig hcfg;", 1)
assert 'if (args.GetBoolArg("-modelnet", true)) {' in start[0][-100:]
assert 'hcfg.external_socket = args.IsArgSet("-modelrpcsocket");' in start[1]
assert 'hcfg.required = args.GetBoolArg("-modelnetrequired", false);' in start[1]
assert 'if (!g_model_helper->Start(helper_err)) {' in start[1]
assert 'model network disabled (-modelnet=0); monetary node continues' in start[1]
supervisor = source("src/modelnet/supervisor.cpp")
assert re.search(r"if \(m_cfg.external_socket\) \{\s*std::lock_guard<std::mutex> lock\(m_mu\);\s*m_st.managed_by_btxd = false;", supervisor)
assert "owned = m_st.managed_by_btxd && m_pid > 0;" in supervisor
assert "if (m_cfg.required) return false;" in supervisor
assert "need_spawn = m_pid <= 0 && !m_cfg.external_socket && !m_cfg.helper_exe.empty()" in supervisor
assert 'CallUnixRpc(m_cfg.rpc_socket, "getmodelnetworkinfo", params, result, err, &m_stop)' in supervisor
example = source("contrib/modelnet/btx-modeld.service.example")
assert re.search(r"-modelrpcsocket=\S+", example)
config = source("share/examples/modelnet.conf.example")
assert re.search(r"(?m)^# modelrpcsocket=<path>$", config)
assert "does not spawn or kill the helper" in config
print(f"Exact source and templates: {BASE}")
print("Default source decision: managed child; external socket: no spawn or stop; modelnet=0: disabled")
print("Startup source decision: helper optional by default; modelnetrequired=1 makes it required")
print("Template correspondence: stock unit has no override; separate helper and btxd use the same configured socket")

doc = Path(sys.argv[1]).read_text(encoding="utf-8")
body = doc.split("Native Model Network helper (separate process)", 1)[1].split("\nService User\n", 1)[0]
flat = " ".join(body.split())
links = [dest for dest in re.findall(r"\[[^\]]*\]\(([^)]+)\)", body)]
assert len(links) == 3
for link in links:
    raw, _, fragment = link.partition("#")
    target = posixpath.normpath(posixpath.join("doc", raw))
    linked = source(target)
    if fragment:
        headings = re.findall(r"(?m)^#+ (.+)$", linked)
        anchors = [re.sub(r"[^a-z0-9 \-]", "", v.lower()).replace(" ", "-") for v in headings]
        assert fragment in anchors, link
print("Guide references: three files found; bridge anchor resolves")

checks = {
    "managed ownership": "`btxd` starts and supervises `btx-modeld`" in flat
        and "when compiled with ModelNet support" in flat
        and "`modelnet=1` (the default)" in flat
        and "**not** started by" not in flat,
    "explicit external socket": "`modelrpcsocket=<path>` in `btx.conf`" in flat
        and "same path to the helper with `-modelrpcsocket=<path>`" in flat,
    "disabled and required modes": "`modelnet=0`" in flat
        and "`modelnetrequired=1`" in flat and "keeps running by default" in flat
        and "makes startup fail" in flat,
}
for claim, passed in checks.items():
    print(f"{'PASS' if passed else 'FAIL'} guide {claim}")
sys.exit(0 if all(checks.values()) else 1)

