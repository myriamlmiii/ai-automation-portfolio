"""Render review screens from the offline examples for local viewing and CI."""
from html import escape
from pathlib import Path
import json
from workflow import execute

data = json.loads(Path("cases.json").read_text())
Path("preview").mkdir(exist_ok=True)
for name,color in zip(("n8n","make","zapier"),("#ff7188","#b68bff","#ff9758")):
    case = data[name]
    output = execute(name)
    query = escape(case["request"]["messages"][1]["content"])
    page = """<!doctype html><html lang="en"><meta charset="UTF-8">
<style>
*{box-sizing:border-box} body{background:#10162b;color:#f4f6ff;margin:45px;font:19px/1.5 Arial,sans-serif}
header{display:flex;align-items:center;justify-content:space-between} b{color:var(--accent)}
small{letter-spacing:2px;color:#aab8dc}h1{font-size:42px;margin:8px 0 25px}
section{display:flex;align-items:stretch;gap:18px} article{border:1px solid #3a4669;background:#1a233f;padding:22px;width:33%;border-radius:16px}
footer{margin-top:24px; color:#aab8dc}strong{color:#80ebcd}p{margin:10px 0 0}
</style>"""
    page += f"""<body style="--accent:{color}">
<header><b>{name.upper()}</b><small>SYNTHETIC WORKFLOW / OFFLINE PREVIEW</small></header>
<h1>{case["title"]}</h1><section>
<article><b>01 &nbsp; Input</b><p>{query}</p></article>
<article><b>02 &nbsp; LLM request</b><p>{escape(case["request"]["messages"][0]["content"])}</p></article>
<article><b>03 &nbsp; Review draft</b><p>{escape(output["draft"])}</p></article>
</section><footer><strong>Awaiting human review</strong> &nbsp; · &nbsp; Fixture response &nbsp; · &nbsp; No outbound action</footer></body></html>"""
    Path("preview",name+".html").write_text(page)
