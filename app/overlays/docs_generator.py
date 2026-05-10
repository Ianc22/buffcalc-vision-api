# app/overlays/docs_generator.py

import inspect
from app.overlays.registry import OVERLAY_REGISTRY

def generate_overlay_markdown() -> str:
    """
    Generates a full Markdown documentation page for all overlays.
    """
    lines = []
    lines.append("# Vision Overlay Documentation\n")
    lines.append("Auto‑generated documentation for all available overlays.\n")
    lines.append("---\n")

    for name, meta in OVERLAY_REGISTRY.items():
        func = meta["func"]
        sig = inspect.signature(func)

        lines.append(f"## `{name}`\n")
        lines.append(f"**Description:** {meta['description']}\n")

        lines.append("### Python Signature")
        lines.append(f"```python\n{func.__name__}{sig}\n```")

        lines.append("### Required Parameters")
        if meta["required_params"]:
            for p in meta["required_params"]:
                lines.append(f"- `{p}`")
        else:
            lines.append("_None_")
        lines.append("")

        lines.append("### Optional Parameters")
        if meta["optional_params"]:
            for p in meta["optional_params"]:
                lines.append(f"- `{p}`")
        else:
            lines.append("_None_")
        lines.append("")

        example_metadata = {p: "<value>" for p in meta["required_params"]}

        lines.append("### Example Metadata")
        lines.append("```json")
        lines.append(f"{example_metadata}")
        lines.append("```")

        lines.append("### Example cURL")
        lines.append("```bash")
        lines.append(
            f"curl -X POST http://localhost:5000/debug/overlays/preview \\\n"
            f"  -F \"overlay_name={name}\" \\\n"
            f"  -F \"image=@your_image.png\" \\\n"
            f"  -F 'metadata={example_metadata}'"
        )
        lines.append("```")

        lines.append("\n---\n")

    return "\n".join(lines)
