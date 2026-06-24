import csv
import html
import io
import json

from .risk import risk_label
from .summary import summarize_results


def result_rows(results):
    for result in results:
        risk, recommendation = risk_label(result.port)
        yield [result.port, result.service, result.status, result.banner, risk, recommendation]


def to_csv(results) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Port", "Service", "Status", "Banner", "Risk", "Recommendation"])
    writer.writerows(result_rows(results))
    return output.getvalue()


def to_json(target: str, ip: str, results, duration: float) -> str:
    data = {
        "target": target,
        "resolved_ip": ip,
        "summary": summarize_results(results, duration),
        "results": [
            {
                "port": row[0],
                "service": row[1],
                "status": row[2],
                "banner": row[3],
                "risk": row[4],
                "recommendation": row[5],
            }
            for row in result_rows(results)
        ],
    }
    return json.dumps(data, indent=2)


def to_html(target: str, ip: str, results, duration: float) -> str:
    rows = "\n".join(
        f"<tr><td>{row[0]}</td><td>{html.escape(row[1])}</td><td>{row[2]}</td><td>{html.escape(row[3])}</td><td>{html.escape(row[4])}</td><td>{html.escape(row[5])}</td></tr>"
        for row in result_rows(results)
    )
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>ScannerPort Report</title>
<style>body{{font-family:Arial;margin:24px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:6px}}th{{background:#eee}}</style></head>
<body><h1>ScannerPort Report</h1><p><b>Authorized systems only.</b></p>
<p>Target: {html.escape(target)}<br>Resolved IP: {html.escape(ip)}<br>{summarize_results(results, duration)}</p>
<table><tr><th>Port</th><th>Service</th><th>Status</th><th>Banner</th><th>Risk</th><th>Recommendation</th></tr>{rows}</table></body></html>"""
