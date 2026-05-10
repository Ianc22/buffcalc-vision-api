# visions_geom/debug/report/batch_index.py

def write_batch_index(save_path, batch_results):
    html = []
    html.append("<html><body style='font-family: sans-serif;'>")
    html.append("<h1>Batch Debug Report</h1>")
    html.append("<table border='1' cellpadding='6' cellspacing='0' style='border-collapse: collapse;'>")
    html.append("<tr><th>Screenshot</th><th>Subtype</th><th>Confidence</th><th>Report</th></tr>")

    for r in batch_results:
        flag = "⚠️" if r["flag"] else ""
        html.append(
            f"<tr>"
            f"<td>{r['fname']}</td>"
            f"<td>{r['subtype']}</td>"
            f"<td>{r['confidence']:.3f}</td>"
            f"<td>{flag}</td>"
            f"<td><a href='{r['report']}'>View Report</a></td>"
            f"</tr>"
        )

    html.append("</table>")
    html.append("</body></html>")

    with open(save_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html))
