# scripts/preload_icons.py

import asyncio
from pathlib import Path
from typing import List, TypedDict

import asyncpg
import imagehash
from PIL import Image

from config.settings import REMOTE_DB_URL as DATABASE_URL

ICON_ROOT = Path("icons")


class IconMeta(TypedDict):
    icon_type: str
    name: str
    filename: str
    url: str
    path: str


def compute_phash(path: Path) -> str:
    img = Image.open(path).convert("RGB")
    return str(imagehash.phash(img))


def discover_icons() -> List[IconMeta]:
    """
    Walk the icons/ directory and return metadata for each icon.
    Expected structure:
        icons/<type>/<filename>.png
    """
    items: List[IconMeta] = []

    for icon_type_dir in ICON_ROOT.iterdir():
        if not icon_type_dir.is_dir():
            continue

        icon_type = icon_type_dir.name  # hero, skill, ring, mount

        for file in icon_type_dir.glob("*.png"):
            items.append({
                "icon_type": icon_type,
                "name": file.stem.replace("_", " ").title(),
                "filename": file.name,
                "url": f"/static/icons/{icon_type}/{file.name}",
                "path": str(file),
            })

    return items


async def preload() -> None:
    icons = discover_icons()
    print(f"Found {len(icons)} icons")

    conn = await asyncpg.connect(DATABASE_URL)

    for item in icons:
        phash = compute_phash(Path(item["path"]))

        await conn.execute(
            """
            INSERT INTO icon_hashes (icon_type, name, filename, url, phash)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (icon_type, name)
            DO UPDATE SET
                filename = EXCLUDED.filename,
                url = EXCLUDED.url,
                phash = EXCLUDED.phash,
                updated_at = NOW();
            """,
            item["icon_type"],
            item["name"],
            item["filename"],
            item["url"],
            phash,
        )

        print(f"Loaded {item['icon_type']}: {item['filename']}")

    await conn.close()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(preload())
