import json, pathlib, re, subprocess, tempfile, datetime
root=pathlib.Path("_site/monitor")
data=json.loads((root/"data.json").read_text())
manifest=json.loads((root/"manifest.json").read_text())
assert manifest["display"]=="standalone"
for icon in manifest["icons"]:
    assert (root/icon["src"]).is_file(), icon["src"]
seen=set()
for t in data["telemetry"]:
    assert t["node"] in ("HUB","A","B","C")
    assert type(t["requests"]) is int and t["requests"]>=0
    datetime.datetime.fromisoformat(t["time"].replace("Z","+00:00"))
    key=(t["node"],t.get("run_id",t["time"]))
    assert key not in seen
    seen.add(key)
    for q in t["quotas"]:
        assert type(q["remaining"]) is int and type(q["limit"]) is int
        assert 0<=q["remaining"]<=q["limit"]
assert len(seen)<=720
html=(root/"index.html").read_text()
ids=re.findall(r'\bid="([^"]+)"',html)
assert len(ids)==len(set(ids)), "duplicate DOM ids"
for ref in re.findall(r"\$\('([^']+)'\)",html):
    assert ref in ids, ref
with tempfile.TemporaryDirectory() as tmp:
    js=pathlib.Path(tmp)/"frontend.js"
    js.write_text("\n".join(re.findall(r"<script>(.*?)</script>",html,re.S)))
    subprocess.run(["node","--check",str(js)],check=True)
subprocess.run(["node","--check",str(root/"sw.js")],check=True)
print("FloppyMonitor validation PASS; samples",len(seen))
