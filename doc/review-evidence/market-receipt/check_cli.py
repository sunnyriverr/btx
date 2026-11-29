"""Compare the released and candidate wrapper against a harmless counting CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

def scenario(program, where):
    where.mkdir()
    cli = where / "btx-cli-fixture"
    cli.write_text("""#!/usr/bin/env python3
import json, sys
from pathlib import Path
p = Path(__file__).parent
assert sys.argv[1:] == ['-stdin', 'setswapmode']
req = json.loads(sys.stdin.read())
with (p/'calls').open('a') as f: print(req['mode'], file=f)
if req['mode'] != 'observe':
    print('fixture refused mode', file=sys.stderr)
    sys.exit(7)
(p/'state').write_text('observe')
print('{"mode":"observe"}')
""")
    cli.chmod(0o700)
    records = []
    for case, name in [('existing','existing'), ('absent-dir','absent/file'), ('success','new'), ('refusal','refused')]:
        out = where / name
        if case == 'existing': out.write_text('original')
        (where/'state').write_text('standby')
        (where/'calls').write_text('')
        request = where / 'request'
        request.write_text(json.dumps({'mode':'refuse' if case=='refusal' else 'observe'}))
        r = subprocess.run([sys.executable, str(program), 'mode', '--cli', str(cli), '--output', str(out), '--request', str(request)], capture_output=True, text=True)
        records.append(dict(case=case, exit=r.returncode, dispatch=len((where/'calls').read_text().splitlines()), state=(where/'state').read_text(), content=out.read_text() if out.exists() else None))
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True, type=Path, help='Released btx_market.py')
    parser.add_argument('--candidate', required=True, type=Path, help='Patched btx_market.py')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        scratch = Path(temp)
        before = scenario(args.stock.resolve(strict=True), scratch / 'before')
        after = scenario(args.candidate.resolve(strict=True), scratch / 'after')
    print(json.dumps({'before':before,'after':after},indent=2))
    assert [r['dispatch'] for r in before]==[1,1,1,1]
    assert [r['dispatch'] for r in after]==[0,0,1,1]
    assert [r['exit'] for r in after]==[1,1,0,7]
    assert before[0]['state']==before[1]['state']=='observe'
    assert after[0]['state']==after[1]['state']=='standby'
    assert before[0]['content']==after[0]['content']=='original'
    assert before[2:]==after[2:]


if __name__ == '__main__':
    main()
