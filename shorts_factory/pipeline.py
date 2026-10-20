"""대본 → TTS → 렌더링 전체 흐름."""

import json
from pathlib import Path

from . import tts
from .config import Theme
from .render import Renderer, build_cues


def make_video(script: dict, out: Path, engine: str = "edge", bgm: Path | None = None,
               theme: Theme | None = None) -> Path:
    theme = theme or Theme()
    out = Path(out)
    work = out.with_suffix("")
    work = work.parent / f"{work.name}_work"
    lines = [l for sc in script["scenes"] for l in sc["lines"]]
    audio, durations = tts.synthesize(
        lines, work,
        voice=script.get("voice", "ko-KR-SunHiNeural"),
        rate=script.get("rate", "+10%"),
        gap=theme.line_gap,
        engine=engine,
    )
    cues = build_cues(script, durations)
    (work / "cues.json").write_text(
        json.dumps([c.__dict__ for c in cues], ensure_ascii=False, indent=1), encoding="utf-8")
    Renderer(script, theme).render(cues, audio, out, bgm=bgm)
    return out
