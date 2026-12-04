"""Compare the shipped apply CLI using a disposable copy of real chainparams."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
profile = sys.argv[1]
tool = root / profile / 'scripts/apply_assumeutxo_report.py'
source = root / 'stock/src/kernel/chainparams.cpp'
raw = source.read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest() == '77e82d03f370403e75bf40f3f9b9b1e62daa4b4e'

def main_entries(src):
    main = src.split('class CMainParams',1)[1].split('m_assumeutxo_data = {',1)[1].split('};',1)[0]
    return {int(h.replace("'", "")) for h in re.findall(r"^\s*\.height = ([\d']+),", main, flags=re.M)}

before = raw.decode()
heights = main_entries(before)
out = {'profile':profile,'chainparams_blob':'77e82d03f370403e75bf40f3f9b9b1e62daa4b4e',
       'original_entries':len(heights),'tool_sha256':hashlib.sha256(tool.read_bytes()).hexdigest()}
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    file = base/'chainparams.cpp'
    report = base/'report.json'
    fixture = {'chain':'main','snapshot':{
        'height':234567,'txoutset_hash':'11'*32,'nchaintx':350000,'blockhash':'22'*32,
        'shielded_state_pin':'33'*32,'file_version':9}}
    def run(src, flags=()):
        file.write_text(src)
        report.write_text(json.dumps(fixture))
        cmd = [sys.executable,str(tool),'--report',str(report),'--chainparams',str(file),*flags]
        p = subprocess.run(cmd,text=True,capture_output=True,timeout=8)
        return p.returncode,file.read_text(),p.stderr.strip().replace(tmp,'<temporary>')
    status, after, _ = run(before)
    assert status==0
    retained=main_entries(after)
    removed_rows=sorted(heights-retained)
    out.update(added=sorted(retained-heights),lost_entries=removed_rows,output_entries=len(retained))
    assert out['added']==[234567]
    if profile=='stock':
        assert 228000 in removed_rows
    else:
        assert not removed_rows
        # Removing the new scaffold should restore every byte of the original source.
        insert = re.search(r"(?m)^            \{\n                // main assumeutxo snapshot at height 234'567 \(snapshot v9\)\n.*?^            \},\n",after,re.S)
        assert insert and after[:insert.start()]+after[insert.end():]==before
        out['old_source_preserved_byte_for_byte']=True
        checked, check_source, _ = run(after, ('--check',))
        assert checked==0 and check_source==after
        out['idempotent_check']=True

    fixture['snapshot']['height']=228000
    status, after, error = run(before)
    out['same_height_without_replace']={'exit_code':status,'unchanged':after==before,'error':error}
    if profile=='candidate':
        assert status!=0 and after==before
        fixture['snapshot']['height']=234567
        unsupported = before.replace(".height = 55'000,", ".height = 55'000 + 0,", 1)
        status, after, error = run(unsupported)
        assert status!=0 and after==unsupported
        out['unsupported_existing_entry']={'exit_code':status,'unchanged':True,'error':error}

(root/(profile+'-cli.json')).write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
