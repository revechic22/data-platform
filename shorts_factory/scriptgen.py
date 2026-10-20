"""주제/기사 → 숏츠 대본 (Claude API)."""

import json

import anthropic

from .script import SCRIPT_SCHEMA, validate

MODEL = "claude-opus-5-5"

SYSTEM = """너는 한국어 정보형 유튜브 숏츠(40초 내외) 대본 작가다.
영상 형식: 검은 배경, 상단에 고정 제목, 중앙에 '카드'(이모지+키워드 또는 노란색 큰 숫자)와 작은 보조 설명,
하단에 내레이션 자막 한 줄. 카드는 씬마다 바뀌고 자막은 문장마다 바뀐다.

작성 규칙
- title: 호기심을 자극하는 훅. 2줄(\\n 으로 구분), 줄당 12자 이내. 예) "내가 안 팔았는데\\n팔렸다, 빚투 3천억"
- 첫 씬은 가장 충격적인 숫자나 사실로 시작한다(type=number 권장).
- 씬 10~14개, 씬당 lines 1~3줄. 전체 내레이션 합계 230~300자(약 40초).
- lines 는 TTS가 그대로 읽는다. 구어체 해요체, 한 줄 18자 이내, 문장이 줄을 넘어가도 된다.
  숫자는 읽기 쉬운 한글 단위로 쓴다(893억 원, 7.57%).
- type=number: value 에 큰 숫자(예 "893억", "-7.57%"), caption 에 출처/기간(예 "14일 하루 · 7월 말 이후 최대"). emoji, headline 은 "".
- type=icon: emoji 1개, headline 8자 이내 핵심 키워드, caption 16자 이내 부연. value 는 "".
- 구조: 훅 → 상황 설명 → 원리/이유 → 핵심 숫자 → 시사점 → 시청자가 할 행동 → 구독 CTA(마지막 씬).
- 입력 자료에 없는 숫자는 지어내지 않는다. 자료가 없으면 일반적 설명으로 쓴다.
"""


def generate(topic: str, source: str = "", model: str = MODEL) -> dict:
    client = anthropic.Anthropic()
    user = f"주제: {topic}"
    if source.strip():
        user += f"\n\n참고 자료(이 안의 사실과 숫자만 사용):\n<source>\n{source.strip()}\n</source>"

    response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": user}],
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCRIPT_SCHEMA}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("모델이 요청을 거절했습니다. 주제를 바꿔 보세요.")
    text = next(b.text for b in response.content if b.type == "text")
    script = json.loads(text)
    for sc in script["scenes"]:  # 스키마상 모든 필드가 필수라 빈 문자열을 정리
        for k in ("emoji", "headline", "value", "caption"):
            if not sc.get(k):
                sc.pop(k, None)
    return validate(script)
