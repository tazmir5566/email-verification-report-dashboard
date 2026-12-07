import html
import json

STYLE = """
:root{--bg:#fff;--fg:#1a1a1a;--mut:#555;--bd:#d0d0d0;--ok:#1b6e3c;--bad:#a12222;--ca:#8a5a00;--un:#445}
@media(prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mut:#aaa;--bd:#444;--ok:#6fd49a;--bad:#ff8a8a;--ca:#f0c070;--un:#a9b4d0}}
body{font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);margin:0;padding:1rem;max-width:62rem;margin-inline:auto}
.banner{border:2px solid var(--ca);padding:.6rem .8rem;border-radius:6px;margin:.8rem 0}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:.6rem}
.card{border:1px solid var(--bd);border-radius:6px;padding:.5rem .7rem}.card b{font-size:1.5rem;display:block}
table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid var(--bd);padding:.35rem .4rem;text-align:left;vertical-align:top}
.wrap{overflow-x:auto}.valid{color:var(--ok)}.invalid{color:var(--bad)}.catch_all{color:var(--ca)}.unknown{color:var(--un)}
label,select,input,button{font:inherit}input,select{padding:.25rem;margin:.2rem .4rem .2rem 0}
.bar{display:flex;height:.9rem;border-radius:4px;overflow:hidden;border:1px solid var(--bd)}.bar i{display:block}
.sr{position:absolute;left:-9999px}
"""

SCRIPT = """
const D=JSON.parse(document.getElementById('data').textContent);
const tb=document.querySelector('#t tbody'),q=document.getElementById('q'),s=document.getElementById('s'),c=document.getElementById('c'),n=document.getElementById('n');
function draw(){const t=q.value.trim().toLowerCase();let k=0;tb.textContent='';
for(const r of D.records){if(s.value&&r.status!==s.value)continue;if(c.checked&&!r.conflict)continue;if(t&&!r.email.includes(t))continue;k++;
const tr=tb.insertRow();let x=tr.insertCell();x.textContent=r.email;x=tr.insertCell();x.textContent=r.status.replace('_','-');x.className=r.status;
x=tr.insertCell();x.textContent=r.conflict?'yes':'';x=tr.insertCell();x.textContent=r.providers.join(', ');x=tr.insertCell();x.textContent=r.reasons.join(' | ');}
n.textContent=k+' of '+D.records.length+' shown';}
[q,s,c].forEach(e=>e.addEventListener('input',draw));draw();
"""


def render(records, m, rejects, sources):
    colors = {"valid": "var(--ok)", "invalid": "var(--bad)", "catch_all": "var(--ca)", "unknown": "var(--un)"}
    bar = "".join(f'<i style="width:{m["percent"][s]}%;background:{colors[s]}" title="{s}: {m["counts"][s]}"></i>' for s in m["counts"])
    cards = "".join(f'<div class="card"><span class="{s}">{html.escape(s.replace("_","-"))}</span><b>{m["counts"][s]}</b>{m["percent"][s]}%</div>' for s in m["counts"])
    extra = (f'<div class="card">unique emails<b>{m["unique_emails"]}</b></div>'
             f'<div class="card">duplicates removed<b>{m["duplicates_removed"]}</b></div>'
             f'<div class="card">conflicts<b>{m["conflicts"]}</b></div>'
             f'<div class="card">rejected rows<b>{m["rejected_rows"]}</b></div>')
    data = json.dumps({"records": records}).replace("</", "<\\/")
    rej = "".join(f"<li>{html.escape(r['provider'])} line {r['line']}: {html.escape(r['reason'])}</li>" for r in rejects) or "<li>none</li>"
    src = ", ".join(html.escape(s) for s in sources)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Email report dashboard (synthetic demo)</title><style>{STYLE}</style></head><body>
<h1>Email verification report dashboard</h1>
<div class="banner"><b>Synthetic data. Nothing was verified here.</b> This page summarises result labels copied from provider reports
({src}). It does not check any address, does not send email and makes no deliverability claim. Statuses are only as good as the report they came from.</div>
<div class="cards">{cards}{extra}</div>
<p class="sr" id="barlabel">Share of each status</p><div class="bar" role="img" aria-labelledby="barlabel">{bar}</div>
<h2>Records</h2>
<div><label>Search <input id="q" type="search" placeholder="part of an email"></label>
<label>Status <select id="s"><option value="">all</option><option>valid</option><option>invalid</option><option>catch_all</option><option>unknown</option></select></label>
<label><input id="c" type="checkbox"> conflicts only</label> <span id="n" role="status"></span></div>
<div class="wrap"><table id="t"><thead><tr><th>Email</th><th>Status</th><th>Reports disagree</th><th>Reports</th><th>Reasons in report</th></tr></thead><tbody></tbody></table></div>
<h2>Rejected rows</h2><ul>{rej}</ul>
<script type="application/json" id="data">{data}</script><script>{SCRIPT}</script></body></html>"""
