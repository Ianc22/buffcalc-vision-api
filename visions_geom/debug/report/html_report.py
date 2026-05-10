# visions_geom/debug/report/html_report.py

def write_debug_report(
    save_path,
    fname,
    subtype,
    confidence,
    fallback_used,
    images,
    brightness  
):
    """
    images: dict label -> filename (relative to report)
    """

    html = []
    html.append("<html><body style='font-family: sans-serif; padding: 20px;'>")

    html.append(f"<h1>Debug Report: {fname}</h1>")
    html.append(f"<p><b>Subtype:</b> {subtype}</p>")
    html.append(f"<p><b>Confidence:</b> {confidence:.3f}</p>")
    html.append(f"<p><b>Brightness:</b> {', '.join(f'{b:.1f}' for b in brightness)}</p>")
    html.append(f"<p><b>Fallback used:</b> {fallback_used}</p>")
    html.append("<hr style='margin: 20px 0;'>")
    

    for label, path in images.items():
        html.append(f"<h2>{label}</h2>")
        html.append(
            f"<img src='{path}' "
            f"style='max-width: 100%; border: 1px solid #ccc; margin-bottom: 30px;'>"
        )

    html.append("</body></html>")

    with open(save_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

# TODO:
# ⭐ Batch Index Can Also Show Thumbnails
# If you want the batch index to show a tiny preview of each screenshot, you can add:

# python
# html.append(
#     f"<td><img src='{r['fname']}.png' style='width: 120px; border: 1px solid #ccc;'></td>"
# )
# But let’s keep the index simple for now unless you want the gallery mode.