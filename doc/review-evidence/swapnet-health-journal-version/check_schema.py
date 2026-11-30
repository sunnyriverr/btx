"""Compare getswaphealth with an independent read-only SQLite connection."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / 'tests')]
from test_public_market import Identity, NETWORK, NOW
from swapnet.authorization import Principal
from swapnet.journal import Journal
from swapnet.market_application import Application
from swapnet.store import Store


def observe(path, stage):
    app = Application(Store(path), NETWORK, Identity('schema-operator'), None, {},
                      lambda *args: True, clock=lambda: NOW)
    try:
        report = app.rpc(Principal('operator', True), 'getswaphealth', {})
        reader = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
        try:
            version = reader.execute('PRAGMA user_version').fetchone()[0]
            schema = reader.execute(
                'SELECT type, name, sql FROM sqlite_master ORDER BY type, name').fetchall()
        finally:
            reader.close()
        return dict(stage=stage, health_schema=report['database_schema'], disk_schema=version,
                    downgrade_warning=report['downgrade_requires_explicit_migration'],
                    public_offer_table=any(row[1] == 'sn_public_offers' for row in schema),
                    schema_sha256=hashlib.sha256(json.dumps(schema).encode()).hexdigest(),
                    saved_setting=app.journal.setting('schema-fixture-marker'))
    finally:
        app.close()


def inspect(directory):
    case = Path(directory)
    fresh = case / 'fresh.sqlite'
    existing = case / 'existing.sqlite'
    store = Store(existing)
    Journal(store).set_setting('schema-fixture-marker', 'before-market')
    store.close()
    results = []
    for name, path in [('fresh', fresh), ('existing_v2', existing)]:
        for phase in ['open', 'reopen']:
            results.append(observe(path, name + '_' + phase))
    return results


with tempfile.TemporaryDirectory() as temporary:
    print(json.dumps(inspect(temporary), indent=2, sort_keys=True))
