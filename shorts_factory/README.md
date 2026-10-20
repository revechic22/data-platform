# Shorts Factory (직접 만든 버전)

정보형 한국어 숏츠(1080x1920, 30fps, 40초 내외)를 자동으로 만든다.
sysmaker.kr/shorts-factory 데모 영상(빚투 반대매매 / 전세금)의 화면 구성을 픽셀 단위로 측정해서 재현했다.

```
주제 + 기사  ──Claude──▶  script.json  ──edge-tts──▶  narration.wav + 문장별 타이밍
                                         └──Pillow + ffmpeg──▶  short.mp4
```

## 화면 구성 (데모와 동일)

| 영역 | 내용 | 스타일 |
|---|---|---|
| 상단 | 고정 제목 2줄 (훅) | Pretendard Black 104px, 흰색 |
| 중앙 | 씬 카드: `icon`(이모지 + 키워드 + 보조설명) 또는 `number`(노란 큰 숫자 + 출처) | 씬 바뀔 때 0.35초 페이드 + 슬라이드업 |
| 하단 | 내레이션 자막 (TTS 문장 단위로 교체) | Pretendard ExtraBold 66px |
| 배경 | `#121212` 단색 | |

색·크기·위치는 전부 `config.py`의 `Theme`에서 바꿀 수 있다.

## 설치

```bash
pip install -r shorts_factory/requirements.txt
# ffmpeg 필요: Windows `winget install ffmpeg` / macOS `brew install ffmpeg`
export ANTHROPIC_API_KEY=...   # 대본 자동 생성 시에만 필요
```

Pretendard 폰트는 처음 실행할 때 `assets/fonts/`에 자동으로 받는다.
이모지는 OS의 컬러 이모지 폰트(Windows Segoe UI Emoji / macOS Apple Color Emoji / Linux Noto Color Emoji)를 쓴다.

## 사용법

```bash
# 웹 UI (주제 입력 → 대본 생성/편집 → 미리보기 → 렌더링)
streamlit run shorts_factory/app.py

# CLI: 주제 + 기사로 한 번에
python -m shorts_factory make --topic "빚투 반대매매 급증" --source article.txt -o out/빚투.mp4

# 대본만 만들어서 손본 다음 렌더링
python -m shorts_factory script --topic "..." --source article.txt -o out/a.json
python -m shorts_factory render out/a.json -o out/a.mp4 --bgm bgm.mp3

# 한 장면만 이미지로 확인
python -m shorts_factory preview shorts_factory/examples/krstock.json --scene 6 -o s6.png
```

`--tts silent` 를 주면 TTS 없이 글자 수 기준 무음으로 타이밍만 잡는다(레이아웃 확인용).

## 대본 형식

```json
{
  "title": "내가 안 팔았는데\n팔렸다, 빚투 3천억",
  "voice": "ko-KR-SunHiNeural",
  "rate": "+10%",
  "scenes": [
    {"type": "number", "value": "893억", "caption": "14일 하루 · 7월 말 이후 최대",
     "lines": ["14일 하루에만 893억 원,", "7월 말 이후 가장 컸어요."]},
    {"type": "icon", "emoji": "😱", "headline": "내가 안 팔았다", "caption": "근데 팔렸다",
     "lines": ["근데 진짜 무서운 건, 내가", "안 팔았는데 팔렸다는 거예요."]}
  ]
}
```

- `scene` 하나 = 중앙 카드 하나, `lines` 한 줄 = 자막 한 줄 = TTS 한 덩어리
- 카드는 그 씬의 첫 줄이 시작될 때 등장, 자막은 음성 길이에 맞춰 자동 교체
- 전체 예시: `examples/krstock.json`

## 파일

| 파일 | 역할 |
|---|---|
| `scriptgen.py` | Claude(`claude-opus-5-5`) 구조화 출력으로 대본 JSON 생성. 거절 시 서버측 fallback 사용 |
| `tts.py` | edge-tts로 문장별 합성 → 이어 붙이기, 문장별 길이 측정 |
| `render.py` | Pillow 프레임 렌더 → ffmpeg(libx264/aac) 파이프. 정적 구간은 프레임 캐시 |
| `pipeline.py` | 위 단계를 묶은 `make_video()` |
| `app.py` | Streamlit UI |

## 확장 아이디어

- 자료 수집 자동화: 네이버 뉴스/RSS 검색 결과를 `--source`로 넘기기
- 업로드 자동화: YouTube Data API `videos.insert`
- TTS 교체: `tts.synthesize`의 `engine` 분기에 ElevenLabs·Supertone·CLOVA Voice 추가
