"""Stage the service files named by BTX's operator guide in a temporary directory."""
import argparse
import configparser
import hashlib
import json
from pathlib import Path
import plistlib
import re
import shlex
import shutil
from tempfile import TemporaryDirectory


def one(pattern, text):
    matches = set(re.findall(pattern, text))
    if len(matches) != 1:
        raise ValueError(f"Expected one {pattern!r}, found {sorted(matches)!r}")
    return matches.pop()


def unit_file(path):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.optionxform = str
    cfg.read_string(path.read_text().replace("\\\n", " "))
    return cfg


def verify(guide, templates, staging):
    text = guide.read_text().replace("`", "")
    install = text.split("Installing Service Configuration", 1)[1]
    sections = dict(re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", install, re.M | re.S))
    sections = {key.split(" (")[0]: body for key, body in sections.items()}
    inventory = text.split("Native Model Network helper", 1)[0]
    files = {}
    checks = {}

    def check(name, value, expected):
        checks[name] = {"actual": value, "expected": expected, "pass": value == expected}

    def stage(source, relative):
        destination = staging / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(templates / source, destination)
        files[relative] = {
            "source": source,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
        }
        return destination

    def selected(ext):
        return one(r"contrib/init/((?:bitcoind|btxd)\." + ext + r")\b", inventory)

    systemd = sections["systemd"]
    name = selected("service")
    copied = re.search(r"copy (?:contrib/init/)?([\w.-]+\.service) to\s+/etc/systemd/system/([\w.-]+\.service)", systemd, re.I)
    source, destination = copied.groups() if copied else (name, name)
    node = unit_file(stage(source, "systemd/" + destination))["Service"]
    check("systemd_inventory_and_copy_agree", name, source)
    miner = unit_file(templates / "btx-miner@.service")["Unit"]
    target = miner["BindsTo"]
    for action in ["start", "enable"]:
        token = one(r"systemctl " + action + r" ((?:bitcoind|btxd)(?:\.service)?)\b", systemd).removesuffix(".service")
        command_unit = token + ".service"
        check("systemd_" + action, {
            "unit": command_unit,
            "staged": (staging / "systemd" / command_unit).is_file(),
        }, {"unit": target, "staged": True})
    binary, *args = shlex.split(node["ExecStart"])
    options = dict(arg[1:].split("=", 1) for arg in args)
    paths = [binary, options["conf"], options["datadir"], node["PIDFile"]]
    check("systemd_paths", paths, ["/usr/bin/btxd", "/etc/btx/btx.conf",
                                   "/var/lib/btxd", "/run/btxd/btxd.pid"])
    linux = text.split("### Linux", 1)[1].split("### macOS", 1)[0]
    listed = [one(r"(?m)^\s*" + re.escape(label) + r":\s+(\S+)", linux) for label in
              ["Binary", "Configuration file", "Data directory", "PID file"]]
    check("systemd_guide_paths", paths, listed)
    check("systemd_account", [node["User"], node["Group"]], ["btx", "btx"])
    accounts = text.split("Service User", 1)[1].split("Configuration\n", 1)[0]
    if re.search(r"bitcoin:bitcoin", accounts):
        documented = ["bitcoin", "bitcoin"]
    else:
        documented = [one(r"use the (\w+) user and group", accounts)] * 2
    check("systemd_guide_account", documented, ["btx", "btx"])
    check("miner_dependency_control", [target, miner["After"]], ["btxd.service"] * 2)
    check("miner_guide_control", all(f"{key}={miner[key]}" in systemd for key in ["BindsTo", "After"]), True)
    check("node_timeout_control", [node["TimeoutStopSec"], "TimeoutStopSec=3600" in systemd], ["3600", True])

    mac = sections["macOS"]
    source = one(r"(org\.[\w.]+\.plist)\b", mac)
    loaded = one(r"launchctl (?:load|bootstrap [^\s]+) [^\n]*?LaunchAgents/(org\.[\w.]+\.plist)", mac)
    stage(source, "LaunchAgents/" + source)
    agent = plistlib.loads((staging / "LaunchAgents" / loaded).read_bytes())
    check("mac_loaded_plist", loaded, "org.btx.btxd.plist")
    check("mac_loaded_label", agent["Label"], "org.btx.btxd")
    check("mac_loaded_program", agent["ProgramArguments"], ["/usr/local/bin/btxd"])
    check("mac_login_control", agent.get("RunAtLoad"), True)

    openrc = sections["OpenRC"]
    name = one(r"\b((?:bitcoind|btxd)\.openrc)\b", openrc)
    service = one(r"/etc/init.d/(bitcoind|btxd) start", openrc)
    target_match = re.search(r"as the executable /etc/init.d/(\w+)|Rename (?:\w+)\.openrc to (\w+) and drop it in /etc/init.d", openrc, re.I)
    script_dest = next(group for group in target_match.groups() if group)
    aux_name = selected("openrcconf")
    aux_install = re.search(r"contrib/init/([\w.]+\.openrcconf) as /etc/conf.d/(\w+)", openrc)
    aux, aux_dest = aux_install.groups() if aux_install else (aux_name, service)
    script = stage(name, "openrc/init.d/" + script_dest).read_text()
    settings = stage(aux, "openrc/conf.d/" + aux_dest).read_text()
    check("openrc_references", [selected("openrc"), aux_name, script_dest, aux_dest], [name, aux, service, service])
    autostart = one(r"rc-update add (bitcoind|btxd)", openrc)
    check("openrc_selection", [name, aux, service, autostart], ["btxd.openrc", "btxd.openrcconf", "btxd", "btxd"])
    check("openrc_defaults", all(item in script and item in settings for item in
                                ["/usr/bin/btxd", "/etc/btx/btx.conf", "/var/lib/btxd", "/run/btxd", "/var/log/btxd"]), True)
    upstart = sections["Upstart"]
    name = one(r"\b((?:bitcoind|btxd)\.conf)\b", upstart)
    job_dest = re.search(r"to /etc/init/([\w.]+\.conf)", upstart)
    job_name = job_dest.group(1) if job_dest else name
    job = stage(name, "upstart/" + job_name).read_text()
    check("upstart_inventory_and_copy_agree", [selected("conf"), name], [name, job_name])
    service = one(r"service (bitcoind|btxd) start", upstart)
    check("upstart_selection", [name, service + ".conf"], ["btxd.conf"] * 2)
    check("upstart_defaults", all(item in job for item in
                                 ["/usr/bin/btxd", "/etc/btx/btx.conf", "/var/lib/btxd", "/var/run/btxd/btxd.pid"]), True)
    centos = sections["CentOS"]
    name = one(r"\b((?:bitcoind|btxd)\.init)\b", centos)
    target = one(r"/etc/init.d/(bitcoind|btxd)\b", centos)
    script = stage(name, "centos/init.d/" + target).read_text()
    service = one(r"service (bitcoind|btxd) start", centos)
    check("centos_inventory_and_copy_agree", selected("init"), name)
    check("centos_selection", [name, target, service], ["btxd.init", "btxd", "btxd"])
    check("centos_defaults", all(item in script for item in
                                 ["/usr/bin/btxd", "/var/lock/subsys/btxd", "/etc/sysconfig/btxd"]), True)
    return {"guide_sha256": hashlib.sha256(guide.read_bytes()).hexdigest(),
            "staged_files": files, "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Source tree containing doc/init.md")
    parser.add_argument("--templates", type=Path, help="Use another checkout's identical contrib/init directory")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as directory:
        result = verify(args.source / "doc/init.md", args.templates or args.source / "contrib/init", Path(directory))
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    failed = [key for key, observation in result["checks"].items() if not observation["pass"]]
    print(f"{len(result['checks'])} checks; {len(failed)} failed: {', '.join(failed)}")
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
