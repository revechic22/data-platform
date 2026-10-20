"""대본 스키마 + 검증.

{
  "title": "내가 안 팔았는데\\n팔렸다, 빚투 3천억",
  "voice": "ko-KR-SunHiNeural",          (선택)
  "rate": "+10%",                         (선택)
  "scenes": [
    {"type": "number", "value": "3천억", "caption": "강제로 팔린 빚투 주식",
     "lines": ["빚내서 산 주식, 3천억", "..."]},
    {"type": "icon", "emoji": "😱", "headline": "내가 안 팔았다", "caption": "근데 팔렸다",
     "lines": ["근데 진짜 무서운 건, 내가", "안 팔았는데 팔렸다는 거예요."]}
  ]
}

scene 하나 = 중앙 카드 하나. lines 하나 = 하단 자막 한 줄 = TTS 한 덩어리.
"""

import json
from pathlib import Path

SCENE_TYPES = ("icon", "number")

# Claude 구조화 출력용 JSON Schema
SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string", "description": "상단 고정 제목. 2줄, 줄바꿈은 \\n, 줄당 12자 이내"},
        "scenes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {"type": "string", "enum": list(SCENE_TYPES)},
                    "emoji": {"type": "string", "description": "type=icon 일 때 이모지 1개"},
                    "headline": {"type": "string", "description": "type=icon 일 때 중앙 키워드, 8자 이내"},
                    "value": {"type": "string", "description": "type=number 일 때 큰 숫자 (예: 893억, -7.57%)"},
                    "caption": {"type": "string", "description": "중앙 아래 작은 보조 설명, 16자 이내"},
                    "lines": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "내레이션 겸 하단 자막. 한 줄 18자 이내, 씬당 1~3줄",
                    },
                },
                "required": ["type", "emoji", "headline", "value", "caption", "lines"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["title", "scenes"],
    "additionalProperties": False,
}


def validate(script: dict) -> dict:
    if not script.get("title"):
        raise ValueError("title 이 비어 있습니다")
    scenes = script.get("scenes") or []
    if not scenes:
        raise ValueError("scenes 가 비어 있습니다")
    for i, s in enumerate(scenes):
        t = s.get("type")
        if t not in SCENE_TYPES:
            raise ValueError(f"scene[{i}] type 은 {SCENE_TYPES} 중 하나여야 합니다: {t!r}")
        if t == "number" and not s.get("value"):
            raise ValueError(f"scene[{i}] number 씬에 value 가 없습니다")
        if t == "icon" and not s.get("headline"):
            raise ValueError(f"scene[{i}] icon 씬에 headline 이 없습니다")
        lines = [l.strip() for l in s.get("lines", []) if l.strip()]
        if not lines:
            raise ValueError(f"scene[{i}] lines 가 비어 있습니다")
        s["lines"] = lines
    return script


def load(path: str | Path) -> dict:
    return validate(json.loads(Path(path).read_text(encoding="utf-8")))


def save(script: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")
