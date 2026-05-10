# app/routes/overlays.py

from fastapi import APIRouter, UploadFile, File, Form
from fastapi.responses import HTMLResponse, PlainTextResponse
from PIL import Image
import base64, io, json, inspect

from app.overlays.registry import OVERLAY_REGISTRY
from app.overlays.docs_generator import generate_overlay_markdown
from app.overlays.schemas import (
    OverlayListResponse,
    OverlayPreviewResponse,
    OverlayDocsResponse,
    OverlayListItem,
    OverlayDocsItem,
)

router = APIRouter()


# ---------------------------------------------------------
# List overlays
# ---------------------------------------------------------

# @router.get("/debug/overlays", response_model=OverlayListResponse)
# def list_overlays():
#     overlays = []
#     for name in sorted(OVERLAY_REGISTRY.keys()):
#         meta = OVERLAY_REGISTRY[name]

#         overlays.append({
#             "name": name,
#             "description": meta["description"],
#             "required_params": meta["required_params"],
#             "optional_params": meta["optional_params"],
#         })
#     return {"success": True, "overlays": overlays}

@router.get("/debug/overlays", response_model=OverlayListResponse)
def list_overlays():
    overlays = [
        OverlayListItem(
            name=name,
            description=meta["description"],
            required_params=meta["required_params"],
            optional_params=meta["optional_params"],
        )
        for name, meta in sorted(OVERLAY_REGISTRY.items())
    ]
    return {"success": True, "overlays": overlays}


# ---------------------------------------------------------
# Preview overlay
# ---------------------------------------------------------

@router.post("/debug/overlays/preview", response_model=OverlayPreviewResponse)
async def overlay_preview(
    overlay_name: str = Form(...),
    metadata: str = Form("{}"),
    image: UploadFile = File(...)
):
    if overlay_name not in OVERLAY_REGISTRY:
        raise ValueError(f"Unknown overlay '{overlay_name}'")

    meta = OVERLAY_REGISTRY[overlay_name]
    func = meta["func"]

    # Load image
    img_bytes = await image.read()
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")

    # Parse metadata
    try:
        params = json.loads(metadata)
    except Exception as e:
        raise ValueError(f"Invalid metadata JSON: {e}")

    # Validate required params
    missing = [p for p in meta["required_params"] if p not in params]
    if missing:
        raise ValueError(f"Missing required params: {missing}")

    # Generate overlay
    overlay_img = func(img, **params)

    # Encode
    buf = io.BytesIO()
    overlay_img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("utf-8")

    return {
        "success": True,
        "overlay_name": overlay_name,
        "image_base64": encoded,
    }


# ---------------------------------------------------------
# Demo page
# ---------------------------------------------------------

@router.get("/debug/overlays/demo")
def overlay_demo_page():
    html = """
    <html>
    <body>
        <h1>Overlay Demo</h1>
        <p>Use /debug/overlays to list overlays.</p>
        <p>Use /debug/overlays/preview to generate previews.</p>
        <p>This is a developer-only tool.</p>
    </body>
    </html>
    """
    return HTMLResponse(html)


# ---------------------------------------------------------
# JSON docs
# ---------------------------------------------------------

@router.get("/debug/overlays/docs", response_model=OverlayDocsResponse)
def overlay_docs():
    docs = []

    for name, meta in OVERLAY_REGISTRY.items():
        func = meta["func"]
        sig = inspect.signature(func)

        example_metadata = (
            {meta["required_params"][0]: "<value>"}
            if meta["required_params"]
            else {}
        )

        docs.append(
            OverlayDocsItem(
                name=name,
                description=meta["description"],
                required_params=meta["required_params"],
                optional_params=meta["optional_params"],
                python_signature=str(sig),
                example_metadata=example_metadata,
                example_curl=f"""
curl -X POST http://localhost:5000/debug/overlays/preview \\
  -F "overlay_name={name}" \\
  -F "image=@your_image.png" \\
  -F 'metadata={example_metadata}'
""".strip(),
            )
        )

    return {"success": True, "overlays": docs}


# ---------------------------------------------------------
# Markdown docs
# ---------------------------------------------------------

@router.get("/debug/overlays/markdown")
def overlay_markdown():
    md = generate_overlay_markdown()
    return PlainTextResponse(md, media_type="text/markdown")


# ⭐ 3. Optional: Write Markdown to Disk (CI or Local Script)
# If you want to generate docs during build:

# python
# if __name__ == "__main__":
#     md = generate_overlay_markdown()
#     with open("docs/overlays.md", "w", encoding="utf-8") as f:
#         f.write(md)
#     print("Generated docs/overlays.md")