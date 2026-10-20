"""폰트(Pretendard)와 컬러 이모지 로딩."""

import os
import platform
import urllib.request
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .config import FONT_DIR, PRETENDARD_URL

EMOJI_FONT_CANDIDATES = [
    os.environ.get("SF_EMOJI_FONT", ""),
    "C:/Windows/Fonts/seguiemj.ttf",
    "/System/Library/Fonts/Apple Color Emoji.ttc",
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/google-noto-emoji/NotoColorEmoji.ttf",
]


def font_path(weight: str, overrides: dict | None = None) -> Path:
    """Pretendard-<weight>.otf 경로. 없으면 jsDelivr에서 받아 assets/fonts에 캐시."""
    if overrides and weight in overrides:
        return Path(overrides[weight])
    path = FONT_DIR / f"Pretendard-{weight}.otf"
    if not path.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        url = PRETENDARD_URL.format(weight=weight)
        print(f"[font] downloading {url}")
        urllib.request.urlretrieve(url, path)
    return path


@lru_cache(maxsize=64)
def load_font(weight: str, size: int, override: str | None = None) -> ImageFont.FreeTypeFont:
    path = override or str(font_path(weight))
    return ImageFont.truetype(path, size)


def _emoji_font_file() -> str | None:
    for p in EMOJI_FONT_CANDIDATES:
        if p and Path(p).exists():
            return p
    return None


@lru_cache(maxsize=128)
def render_emoji(emoji: str, size: int) -> Image.Image | None:
    """이모지를 size x size RGBA 이미지로. 컬러 이모지 폰트가 없으면 None."""
    path = _emoji_font_file()
    if not path:
        return None
    # Noto/Apple 은 비트맵 폰트라 정해진 크기(109/160)만 로드된다. Segoe 는 아무 크기나 OK.
    font = None
    for s in ([size] if platform.system() == "Windows" else []) + [109, 160, 96, 64]:
        try:
            font = ImageFont.truetype(path, s)
            break
        except OSError:
            continue
    if font is None:
        return None
    canvas = Image.new("RGBA", (font.size * 2, font.size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(canvas).text((font.size // 2, font.size // 2), emoji, font=font, embedded_color=True)
    bbox = canvas.getbbox()
    if not bbox:
        return None
    glyph = canvas.crop(bbox)
    scale = size / max(glyph.size)
    return glyph.resize((max(1, round(glyph.width * scale)), max(1, round(glyph.height * scale))), Image.LANCZOS)
