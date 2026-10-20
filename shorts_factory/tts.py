"""문장별 TTS → 하나의 wav + 문장별 타이밍.

기본 엔진은 edge-tts (무료, 한국어 뉴럴 보이스, API 키 불필요).
네트워크가 없거나 미리보기만 할 때는 engine="silent" 로 글자 수 기반 무음 타이밍을 만든다.
"""

import asyncio
import subprocess
import wave
from pathlib import Path

SAMPLE_RATE = 48000

VOICES = {
    "ko-KR-SunHiNeural": "여성 (밝음)",
    "ko-KR-InJoonNeural": "남성",
    "ko-KR-HyunsuMultilingualNeural": "남성 (다국어)",
}


def _ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def _wav_duration(path: Path) -> float:
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


async def _edge_tts(text: str, voice: str, rate: str, out: Path) -> None:
    import edge_tts

    await edge_tts.Communicate(text, voice, rate=rate).save(str(out))


def synthesize(lines: list[str], workdir: Path, voice: str = "ko-KR-SunHiNeural",
               rate: str = "+10%", gap: float = 0.12, engine: str = "edge") -> tuple[Path, list[float]]:
    """각 줄을 합성하고 이어 붙인다. (wav 경로, 줄별 길이[초]) 반환."""
    workdir.mkdir(parents=True, exist_ok=True)
    parts: list[Path] = []
    durations: list[float] = []
    for i, text in enumerate(lines):
        wav = workdir / f"line_{i:03d}.wav"
        if engine == "edge":
            mp3 = workdir / f"line_{i:03d}.mp3"
            asyncio.run(_edge_tts(text, voice, rate, mp3))
            _ffmpeg("-i", str(mp3), "-ar", str(SAMPLE_RATE), "-ac", "2",
                    "-af", f"apad=pad_dur={gap}", str(wav))
        elif engine == "silent":
            dur = max(1.0, 0.13 * len(text.replace(" ", ""))) + gap
            _ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=stereo", "-t", f"{dur:.3f}", str(wav))
        else:
            raise ValueError(f"unknown TTS engine: {engine}")
        parts.append(wav)
        durations.append(_wav_duration(wav))

    listfile = workdir / "concat.txt"
    listfile.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    narration = workdir / "narration.wav"
    _ffmpeg("-f", "concat", "-safe", "0", "-i", str(listfile), "-c", "copy", str(narration))
    return narration, durations
