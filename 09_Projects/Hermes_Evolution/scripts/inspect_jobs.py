"""只读：解析 /opt/data/cron/jobs.json，输出结构统计到 stdout。"""
import json
from collections import Counter

p = "/opt/data/cron/jobs.json"
d = json.load(open(p, encoding="utf-8"))
if isinstance(d, dict):
    jobs = d.get("jobs", [])
    print("top type: dict, keys:", list(d.keys())[:12])
else:
    jobs = d
    print("top type: list")
print("jobs count:", len(jobs))
items = list(jobs.values()) if isinstance(jobs, dict) else jobs
print("enabled true:", sum(1 for j in items if isinstance(j, dict) and j.get("enabled") in (True, "true", 1)))
print("enabled false/none:", sum(1 for j in items if isinstance(j, dict) and j.get("enabled") in (False, "false", 0, None)))
print("with priority key:", sum(1 for j in items if isinstance(j, dict) and "priority" in j))
if items and isinstance(items[0], dict):
    print("sample job keys:", sorted(items[0].keys()))
shape = Counter()
for j in items:
    if isinstance(j, dict):
        s = j.get("schedule")
        if isinstance(s, dict):
            shape["dict keys:" + ",".join(sorted(s.keys())[:4])] += 1
        else:
            shape[type(s).__name__] += 1
print("schedule shapes:", dict(shape))
names = [j.get("name", "") for j in items if isinstance(j, dict)]
print("first 8 names:", names[:8])
