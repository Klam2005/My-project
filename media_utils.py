from __future__ import annotations

import base64
import io
from http.client import HTTPException
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageOps


ALLOWED_HOSTS = {"m.media-amazon.com", "images-na.ssl-images-amazon.com", "images.amazon.com"}
PHOTO_DIR = Path(__file__).resolve().parent / "static" / "photos"


@lru_cache(maxsize=384)
def remote_thumbnail(url: str, cache_window: int) -> str:
    """Cache a small thumbnail. A new time window lets failed downloads recover."""
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.hostname not in ALLOWED_HOSTS:
        return ""
    try:
        request = Request(url, headers={"User-Agent": "BeautyRec Lab/2"})
        with urlopen(request, timeout=2.7) as response:
            raw = response.read(4_000_001)
        if len(raw) > 4_000_000:
            return ""
        with Image.open(io.BytesIO(raw)) as image:
            if image.width * image.height > 16_000_000:
                return ""
            thumbnail = ImageOps.exif_transpose(image).convert("RGB")
            thumbnail.thumbnail((480, 480), Image.Resampling.LANCZOS)
            out = io.BytesIO()
            thumbnail.save(out, "WEBP", quality=81)
        return "data:image/webp;base64," + base64.b64encode(out.getvalue()).decode("ascii")
    except (OSError, HTTPException, ValueError, Image.DecompressionBombError):
        return ""


def sources(products: list[dict]) -> dict[str, str]:
    result, missing = {}, []
    for product in products:
        asin = product["asin"]
        if (PHOTO_DIR / (asin + ".webp")).is_file():
            result[asin] = f"app/static/photos/{asin}.webp"
        elif product.get("image"):
            missing.append(product)
    if missing:
        window = int(time.time()) // 1200
        with ThreadPoolExecutor(max_workers=min(8, len(missing))) as pool:
            thumbnails = pool.map(lambda row: remote_thumbnail(row["image"], window), missing)
            result.update((row["asin"], src) for row, src in zip(missing, thumbnails) if src)
    return result
