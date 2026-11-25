"""只读聚合 usage_audit.jsonl 与本地计费库，输出 token/成本分布。"""
import json, sqlite3
from collections import defaultdict
from pathlib import Path

p = Path('/opt/data/cron/usage_audit.jsonl')
agg = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0})
if p.exists():
    for line in p.read_text(encoding='utf-8', errors='replace').splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        m = str(r.get('model') or 'unknown')
        a = agg[m]
        a['calls'] += 1
        a['in'] += int(r.get('prompt_tokens') or 0)
        a['out'] += int(r.get('completion_tokens') or 0)
        a['total'] += int(r.get('total_tokens') or 0)
print('=== usage_audit by model ===')
for m, a in sorted(agg.items(), key=lambda kv: -kv[1]['total']):
    print(m, a)

for db in ['/opt/data/live_billing.db', '/opt/data/state.db']:
    print(f'=== schema {db} ===')
    try:
        con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
        for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 40"):
            cols = [r[1] for r in con.execute(f'PRAGMA table_info("{name}")')]
            print(name, ':', ','.join(cols[:20]))
        con.close()
    except Exception as e:
        print('ERR', e)
