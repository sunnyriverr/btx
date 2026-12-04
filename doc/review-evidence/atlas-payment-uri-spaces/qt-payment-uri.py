"""Compare Atlas's written URI with Qt Core's default queryItems consumer."""
import json
from pathlib import Path
import subprocess
import sys

from PySide6.QtCore import QUrl, QUrlQuery, qVersion

atlas = Path(sys.argv[1]) / "gui/atlas/web/core/uri.js"
producer = """
const {makePaymentUri, parseBTXUri} = await import(process.argv[1]);
const address = 'atlasdisposablefixture123';
const request = {address, amount:'0.00000001', label:'Rent July', message:'Coffee and pastry'};
const plus = makePaymentUri({address, label:'Fees+tax'});
const legacy = parseBTXUri(`btx:${address}?label=Earlier+request&message=Fees%2Btax`);
console.log(JSON.stringify({written:makePaymentUri(request), plus, legacy}));
"""
generated = subprocess.run(
    ["node", "--input-type=module", "-e", producer, atlas.resolve().as_uri()],
    text=True,
    capture_output=True,
    check=True,
)
uri = json.loads(generated.stdout)
qt = QUrl(uri["written"])
assert qt.isValid() and qt.scheme() == "btx"
decoded = dict(QUrlQuery(qt).queryItems())
print(f"Qt Core {qVersion()} decoded {uri['written']}")
print(json.dumps(decoded, sort_keys=True))
assert qt.path() == "atlasdisposablefixture123"
assert decoded["amount"] == "0.00000001"
assert uri["plus"].endswith("label=Fees%2Btax")
assert uri["legacy"]["label"] == "Earlier request"
assert uri["legacy"]["message"] == "Fees+tax"
print("address, amount, literal plus escaping and legacy Atlas reads: PASS")
if decoded["label"] != "Rent July" or decoded["message"] != "Coffee and pastry":
    print("Qt preserved form-style plus signs where the producer intended spaces")
    raise SystemExit(1)
print("Qt decoded Atlas label and message spaces: PASS")
