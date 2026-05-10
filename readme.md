# visions_geom  
A fully geometry‑driven screenshot classifier for game comparison screens.  
Zero OCR. Zero anchors. Resolution‑independent. Device‑independent.

`visions_geom` extracts structural information from screenshots using pure geometry:  
vertical edges, horizontal edges, panel bounds, tab strips, hero rows, and layout rhythms.  
It classifies the screenshot shell (mailbox, comparison, battle records) and determines the active comparison subtype (lineup, details, stats, buffs).

The library now also supports **versioned runs**, **override phases**, and **replay‑safe debug asset regeneration**, enabling deterministic pipelines and UI‑friendly workflows.

---

## ✨ Features

### Geometry & Classification
- **Global vertical edge detection**  
  Finds left/right content boundaries and optional central divider.

- **Horizontal edge scanning**  
  Detects panel top, panel bottom, hero rows, and tab strip boundaries.

- **Panel extraction**  
  Crops the true content panel using geometry alone.

- **Vertical structure scanning**  
  Identifies layout rhythms inside the panel (stats tables, hero rows, etc).

- **Comparison subtype detection**  
  Determines active tab by sampling brightness in the tab strip.

### Debug & Developer Tools
- **Debug overlays & profiles**  
  Vertical/horizontal profiles, band slices, overlays, masks.

- **Deterministic replay**  
  Regenerate debug assets from stored geometry — no recompute required.

- **Versioned runs**  
  Override phases or flags and save results under a version ID.

- **Pure geometry pipeline**  
  No OCR. No templates. No anchors. Just structure.

---

## 🧩 Versioning Model (New)

The pipeline supports **three unified modes**, all using the same core engine:

### **1. New Run**
- Geometry computed for all samples  
- Saved under:  
  `runs/{runId}/samples/{sampleId}`  
- Run metadata updated with sampleCount + processedCount  

### **2. Versioned Run (Override)**
- Override phases or flags  
- Geometry recomputed  
- Saved under:  
  `runs/{runId}/samples/{sampleId}/versions/{versionId}`  
- Override ctx saved under:  
  `runs/{runId}/versions/{versionId}`  
- Base run remains untouched  

### **3. Replay / Assets‑Only**
- No geometry recompute  
- Load stored geometry (base or versioned)  
- Regenerate debug assets deterministically  

This model ensures:

- deterministic results  
- clean separation of ctx vs geometry  
- UI can always reconstruct the full picture  
- overrides never mutate the base run  

---

## 📂 Project Structure

```
visions_geom/
    classifier/
    geometry/
    debug/
    utils/
    pipeline/
        processing_context.py
        batch_processing.py
        comparison_pipeline.py
        run_executor.py   ← unified run/version/replay orchestrator
```

---

## 🧠 Pipeline Overview

The classifier follows a strict, layered geometry pipeline:

```
1. Detect global vertical edges
2. Crop content slice (left/right only)
3. Horizontal scan → panel_top, panel_bottom
4. Crop actual panel
5. Vertical scan inside panel
6. Mask + emphasize edges (debug)
7. Draw overlays
8. Shell classification
9. Comparison subtype detection (if applicable)
```

---

## 🔍 Pipeline Diagram (ASCII)

```
+------------------------------+
|        Full Screenshot       |
+------------------------------+
              |
              v
   detect_vertical_edges_global
              |
              v
+------------------------------+
|       Content Slice          |
+------------------------------+
              |
              v
   scan_horizontal_edges_in_panel
              |
              v
   detect_horizontal_breaks
   → panel_top, panel_bottom
              |
              v
+------------------------------+
|         Panel Image          |
+------------------------------+
              |
              v
   scan_vertical_structure
              |
              v
   detect_layout_breaks
              |
              v
   shell_detectors
              |
              +--> mailbox
              |
              +--> battle_records
              |
              +--> comparison
                        |
                        v
            detect_comparison_subtype
```

---

## 🎨 Pipeline Diagram (Mermaid)

```mermaid
flowchart TD

A[Full Screenshot] --> B[detect_vertical_edges_global]
B --> C[Crop Content Slice]
C --> D[scan_horizontal_edges_in_panel]
D --> E[detect_horizontal_breaks<br/>panel_top / panel_bottom]
E --> F[Crop Panel Image]
F --> G[scan_vertical_structure]
G --> H[detect_layout_breaks]
H --> I{Shell?}

I -->|Mailbox| J[mailbox_classifier]
I -->|Battle Records| K[battle_records_classifier]
I -->|Comparison| L[detect_comparison_subtype]
```

---

## 🧩 Developer Mental Model

The classifier is built around a simple principle:

> **Screens have structure. Structure produces edges. Edges reveal layout.**

Everything flows from that:

- Vertical edges → content boundaries  
- Horizontal edges → panel boundaries  
- Vertical rhythm → table vs hero rows  
- Brightness sampling → active tab  

No OCR. No templates. No anchors.  
Just geometry.

---

## 🧪 Testing Strategy (coming soon)

- Unit tests for geometry primitives  
- Snapshot tests for debug overlays  
- Golden‑image tests for classifier outputs  
- Synthetic screenshots for edge cases  

---

## 🚀 Roadmap

- Hero row detection  
- Tab strip refinement  
- Confidence scoring  
- Layout fingerprinting  
- Batch classifier  
- CLI tool  
- Web demo  

---

## 🤝 Contributing

Contributions welcome — especially new detectors, debug tools, and layout heuristics.

---

## 📄 License

MIT


┌──────────────────────────────────────────────────────────────┐
│ classify_screen                                               │
│  • detect_vertical_edges_global                               │
│  • classify_shell → COMPARISON                                │
│  • crop content_slice (panel area)                            │
│  → handle_comparison_screen                                   │
└───────────────┬──────────────────────────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────────────────────────┐
│ handle_comparison_screen                                      │
│  • create ComparisonPipeline(ctx, content_slice)              │
│  • pipeline.run()                                             │
└───────────────┬──────────────────────────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────────────────────────┐
│ ComparisonPipeline.run                                        │
│  • detect_geometry()                                          │
│  → returns ComparisonGeometryResult                           │
│  • wrap in ClassifyScreenshotResult                           │
└───────────────┬──────────────────────────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────────────────────────┐
│ detect_geometry                                               │
│  • emit SSE events                                            │
│  • call _compute_geometry()                                   │
│  • return ComparisonGeometryResult                            │
└───────────────┬──────────────────────────────────────────────┘
                │
                ▼
┌──────────────────────────────────────────────────────────────┐
│ _compute_geometry (PURE GEOMETRY ENGINE)                      │
│                                                              │
│  1. CLEANUP                                                   │
│     clean = prepare_comparison_strip(img)                     │
│       • crop right-side strip                                 │
│       • scan_region                                            │
│       • suppress_ribbon_trio                                   │
│       • detect panel_top / panel_bottom                        │
│                                                              │
│  2. GEOMETRY (3-phase structural walk)                        │
│     geom_result = detect_geometry_raw(clean.strip, phases)    │
│       • Phase 1: header (first_next)                          │
│       • Phase 2: tab_row (first_next)                         │
│       • Phase 3: content (first_last)                         │
│                                                              │
│  3. REGION EXTRACTION                                          │
│     regions = extract_regions(full_img, geom, clean)          │
│       • header                                                 │
│       • tab_row                                                │
│       • content                                                │
│                                                              │
│  4. TAB SEGMENTATION                                           │
│     segments, seg_bounds = segment_tab_buttons(tab_row_img)   │
│                                                              │
│  5. TAB SELECTION                                              │
│     • yellow_scores                                            │
│     • brightness fallback                                      │
│     • selected_idx                                             │
│                                                              │
│  6. SUBTYPE DECISION                                           │
│     comparison_subtype = _decide_subtype(segments)            │
│                                                              │
│  7. BUILD RESULT                                               │
│     ComparisonGeometryResult(…)                               │
│                                                              │
└──────────────────────────────────────────────────────────────┘


full screenshot
┌──────────────────────────────────────────────┐
│                                              │
│   content_slice (panel area)                 │
│   ┌──────────────────────────────────────┐   │
│   │                                      │   │
│   │  clean.strip (right-side strip)      │   │
│   │  ┌──────────────────────────────┐    │   │
│   │  │                              │    │   │
│   │  │  vertical_signal             │    │   │
│   │  │  → phases detect:            │    │   │
│   │  │     • panel_top              │    │   │
│   │  │     • header_bottom          │    │   │
│   │  │     • tab_top/bottom         │    │   │
│   │  │     • content_top/bottom     │    │   │
│   │  └──────────────────────────────┘    │   │
│   │                                      │   │
│   └──────────────────────────────────────┘   │
│                                              │
└──────────────────────────────────────────────┘
