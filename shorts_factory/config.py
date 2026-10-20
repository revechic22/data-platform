"""레이아웃·테마 상수. 데모 영상(1080x1920)을 픽셀 단위로 측정해서 맞춘 값."""

from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSET_DIR = ROOT / "assets"
FONT_DIR = ASSET_DIR / "fonts"

PRETENDARD_URL = "https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/public/static/Pretendard-{weight}.otf"


@dataclass
class Theme:
    width: int = 1080
    height: int = 1920
    fps: int = 30

    bg: tuple = (18, 18, 18)            # #121212
    fg: tuple = (255, 255, 255)
    accent: tuple = (254, 209, 63)      # 큰 숫자 노란색 #FED13F
    muted: tuple = (194, 194, 194)      # 보조 캡션 회색

    # 상단 고정 제목 (2줄, y 239~448)
    title_size: int = 104
    title_weight: str = "Black"
    title_center_y: int = 343
    title_line_gap: float = 1.12         # line height = size * gap
    title_max_width: int = 960

    # 중앙 카드
    emoji_size: int = 220
    headline_size: int = 132
    headline_weight: str = "Black"
    number_size: int = 200
    number_weight: str = "Black"
    caption_size: int = 52
    caption_weight: str = "SemiBold"
    card_center_y: int = 955
    card_max_width: int = 960

    # 하단 자막 (y 1412~1475)
    subtitle_size: int = 66
    subtitle_weight: str = "ExtraBold"
    subtitle_center_y: int = 1444
    subtitle_max_width: int = 980

    # 씬 전환 애니메이션: 페이드 + 아래에서 위로 살짝
    anim_duration: float = 0.35
    anim_offset: int = 36

    # 문장 사이 무음
    line_gap: float = 0.12

    font_paths: dict = field(default_factory=dict)  # weight -> path override
