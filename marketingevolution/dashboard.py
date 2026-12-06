"""Static HTML report from actual local experiment evidence; no external scripts."""
import argparse
import html
from pathlib import Path
from .store import Store
from .journey import simulate
def render(store):
    p=store.active(); m=simulate(p,42,500,7,20.)
    rows=[]
    for e in store.history(30):
        report=store.get(e["id"])["report"]
        rows.append("<tr><td>"+html.escape(e["id"])+"</td><td>"+html.escape(e["status"])+"</td><td>"+
                    f'{report["paired_delta"]:.4f}'+"</td><td>"+f'{report["approx_95_lower"]:.4f}'+"</td></tr>")
    bars=[]
    for d in m["timeline"]:
        width=round(100*d["conversions"]/max(1,m["population"]))
        bars.append(f'<div class="day">Day {d["day"]}: {d["conversions"]} conversions <div class="bar" style="width:{width}%"></div></div>')
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MarketingEvolution OS | Evidence dashboard</title><style>
body{font-family:system-ui;background:#f1f5f9;color:#172554;max-width:1080px;margin:32px auto;padding:18px}section{background:#fff;border-radius:12px;padding:20px;margin:16px 0}
h1{font-size:2rem}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:10px;border-bottom:1px solid #cbd5e1;overflow-wrap:anywhere}.bar{min-height:7px;background:#0f766e;border-radius:5px}.day{margin:14px 0}code{overflow-wrap:anywhere}
</style><h1>MarketingEvolution OS</h1><p>Synthetic research dashboard — no real marketing lift is claimed.</p><section><h2>Active policy</h2><code>"""+html.escape(p.id)+"""</code></section><section><h2>Seven-day synthetic journey</h2>"""+f'<p>Unique conversions: {m["unique_conversions"]}/{m["population"]} · Spend: {m["spend"]:.2f} synthetic units</p>'+''.join(bars)+"""</section><section><h2>Experiment evidence</h2><table><thead><tr><th>Experiment</th><th>Status</th><th>Paired delta</th><th>Approx. lower bound</th></tr></thead><tbody>"""+''.join(rows)+"""</tbody></table></section></html>"""
def main():
    p=argparse.ArgumentParser();p.add_argument("--db",default="marketing.db");p.add_argument("--out",default="dashboard.html")
    args=p.parse_args();Path(args.out).write_text(render(Store(args.db)),encoding="utf-8")
if __name__=="__main__":main()
