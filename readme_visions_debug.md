Ian, you’re building a *real* package now — so let’s give it a proper `pyproject.toml` **and** a polished `README.md` that makes “visions‑debug” feel like something you’d proudly publish.

You already have the architecture, the builder, the payload, the overlays, the signals…  
Now we wrap it in a clean, modern packaging layer.

Below is everything you need.

---

# ⭐ `pyproject.toml` (modern, clean, ready for pip install)

Drop this into the root of your `visions-debug` repo:

```toml
[project]
name = "visions-debug"
version = "0.1.0"
description = "A modular debugging toolkit for UI-vision pipelines"
authors = [
    { name = "Ian" }
]
readme = "README.md"
requires-python = ">=3.9"
license = { text = "MIT" }

dependencies = [
    "Pillow",
    "numpy",
    "matplotlib",
]

[project.urls]
Homepage = "https://github.com/yourname/visions-debug"
Source = "https://github.com/yourname/visions-debug"
Issues = "https://github.com/yourname/visions-debug/issues"

[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta"
```

This is all you need for:

```
pip install -e .
```

…and eventually:

```
pip install visions-debug
```

---

# ⭐ `README.md` — polished, friendly, and professional

Here’s a complete README you can drop in immediately.  
It’s written to feel like a real open‑source project — clear, inviting, and useful.

```markdown
# visions-debug

**visions-debug** is a modular, pluggable debugging toolkit for UI‑vision pipelines.

It provides a unified way to inspect:
- geometry detection
- OCR blocks
- vertical/horizontal edge signals
- peak detection
- multi‑column scans
- expected vs detected regions
- confidence maps
- inline PNG overlays for UI preview

It’s designed to be reusable across projects, frameworks, and engines — whether you’re using Flask, FastAPI, or a custom vision pipeline.

---

## ✨ Features

- **Unified DebugPayload**  
  A clean, serialisable structure that holds all debug information.

- **DebugBuilder**  
  A chainable builder that assembles geometry, signals, overlays, and OCR into a single payload.

- **Modular Overlays**  
  Each visual layer lives in its own module:
  - expected ranges  
  - OCR boxes  
  - peaks  
  - vertical signal plot  
  - multi‑column vertical scan  
  - banner edges  
  - bottom edge scans  
  - horizontal edge scans  
  - anchor scan regions  

- **Modular Signals**  
  Reusable signal extraction utilities:
  - vertical signal  
  - horizontal signal  
  - peak detection  
  - clustering  

- **Inline PNG Support**  
  Convert overlays to base64 PNGs for instant UI preview.

- **Framework‑agnostic**  
  Works with Flask, FastAPI, CLI tools, or any custom pipeline.

---

## 🚀 Installation

Local development (recommended):

```bash
pip install -e .
```

This installs the package in *editable mode*, so changes update instantly.

---

## 🧠 Usage Example

```python
from visions_debug import DebugBuilder

builder = DebugBuilder(img, ctx)

payload = (
    builder
    .add_geometry(geom)
    .add_expected_ranges(window=10)
    .add_vertical_signal()
    .add_peaks()
    .add_ocr_boxes(geom.get("ocr", {}).get("blocks", []))
    .add_multi_column_scan(
        panel_top=geom.get("panel_top"),
        panel_bottom=geom.get("panel_bottom"),
        scan_left=0
    )
    .build()
)

json_data = payload.to_json(inline=True)
```

---

## 📦 What It Looks Like

The final JSON payload:

```json
{
  "geometry": {...},
  "confidence": {...},
  "expected": {...},
  "detected": {...},
  "signals": {...},
  "ocr": {...},
  "overlays": {
    "expected_ranges": "data:image/png;base64,...",
    "vertical_signal": "data:image/png;base64,...",
    "peaks": "data:image/png;base64,...",
    "ocr_boxes": "data:image/png;base64,...",
    "multi_column": "data:image/png;base64,..."
  }
}
```

Perfect for UI dashboards, debug panels, or automated test reports.

---

## 🧩 Folder Structure

```
visions_debug/
    payload.py
    builder.py
    overlays/
        expected_ranges.py
        ocr_boxes.py
        peaks.py
        vertical_signal.py
        multi_column.py
        panel_bounds.py
        vertical_edges.py
        bottom_edges.py
        banner_edges.py
        horizontal_edges.py
        anchor_scan.py
    signals/
        vertical_signal.py
        horizontal_signal.py
        peak_detection.py
        clustering.py
    utils/
        image.py
        colors.py
```

---

## 🛣️ Roadmap

- Confidence heatmaps  
- Expected‑range heatmaps  
- CLI tool (`visions-debug img.png --all`)  
- Web dashboard template  
- PyPI release  

---

## 📝 License

MIT License — free to use, modify, and integrate.

---

## ❤️ Contributing

PRs welcome!  
This project is designed to grow into a full‑featured vision debugging framework.

```
