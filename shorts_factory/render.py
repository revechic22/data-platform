"""대본 + 타이밍 → 1080x1920 mp4.

Pillow 로 프레임을 그려 ffmpeg stdin 으로 raw RGB 를 흘려 넣는다.
정적인 구간은 캐시된 프레임을 재사용하므로 40초짜리 영상이 수십 초 안에 나온다.
"""

import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

from .assets import load_font, render_emoji
from .config import Theme


@dataclass
class Cue:
    scene: int
    text: str
    start: float
    end: float


def build_cues(script: dict, durations: list[float]) -> list[Cue]:
    cues, t, k = [], 0.0, 0
    for si, scene in enumerate(script["scenes"]):
        for line in scene["lines"]:
            cues.append(Cue(si, line, t, t + durations[k]))
            t += durations[k]
            k += 1
    return cues


class Renderer:
    def __init__(self, script: dict, theme: Theme | None = None):
        self.s = script
        self.th = theme or Theme()
        self.base = self._base()
        self._cards: dict[int, tuple[Image.Image, tuple[int, int]]] = {}
        self._subs: dict[str, tuple[Image.Image, tuple[int, int]]] = {}

    # ---------- text helpers ----------
    def _font(self, weight: str, size: int):
        return load_font(weight, size, self.th.font_paths.get(weight))

    def _fit(self, text: str, weight: str, size: int, max_w: int):
        """max_w 안에 들어올 때까지 글자 크기를 줄인다."""
        while size > 20:
            f = self._font(weight, size)
            if f.getlength(text) <= max_w:
                return f
            size -= 4
        return self._font(weight, size)

    def _wrap(self, text: str, weight: str, size: int, max_w: int) -> list[str]:
        f = self._font(weight, size)
        if f.getlength(text) <= max_w or " " not in text:
            return [text]
        words, best = text.split(" "), None
        for i in range(1, len(words)):  # 가장 균형 잡힌 2줄 분할
            a, b = " ".join(words[:i]), " ".join(words[i:])
            w = max(f.getlength(a), f.getlength(b))
            if best is None or w < best[0]:
                best = (w, [a, b])
        return best[1]

    def _text_layer(self, lines: list[tuple[str, object, tuple]], gaps: list[int]) -> Image.Image:
        """세로로 쌓인 텍스트/이미지 블록을 가운데 정렬로 그린 투명 레이어."""
        W = self.th.width
        heights = []
        for item, font, _ in lines:
            heights.append(item.height if isinstance(item, Image.Image) else round(font.size * 1.15))
        total = sum(heights) + sum(gaps)
        layer = Image.new("RGBA", (W, total), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        y = 0
        for idx, ((item, font, color), h) in enumerate(zip(lines, heights)):
            if isinstance(item, Image.Image):
                layer.alpha_composite(item, ((W - item.width) // 2, y))
            else:
                d.text((W // 2, y + h // 2), item, font=font, fill=color, anchor="mm")
            y += h + (gaps[idx] if idx < len(gaps) else 0)
        return layer

    # ---------- layers ----------
    def _base(self) -> Image.Image:
        th = self.th
        img = Image.new("RGBA", (th.width, th.height), th.bg + (255,))
        rows = []
        for line in self.s["title"].split("\n"):
            rows += self._wrap(line, th.title_weight, th.title_size, th.title_max_width)
        rows = [(r, self._fit(r, th.title_weight, th.title_size, th.title_max_width), th.fg) for r in rows]
        gap = round(th.title_size * (th.title_line_gap - 1.15))
        layer = self._text_layer(rows, [gap] * (len(rows) - 1))
        img.alpha_composite(layer, (0, th.title_center_y - layer.height // 2))
        return img

    def card(self, si: int) -> tuple[Image.Image, tuple[int, int]]:
        if si in self._cards:
            return self._cards[si]
        th, sc = self.th, self.s["scenes"][si]
        items, gaps = [], []
        if sc["type"] == "number":
            items.append((sc["value"], self._fit(sc["value"], th.number_weight, th.number_size, th.card_max_width), th.accent))
        else:
            emo = render_emoji(sc.get("emoji", ""), th.emoji_size) if sc.get("emoji") else None
            if emo is not None:
                items.append((emo, None, None))
                gaps.append(8)
            items.append((sc["headline"], self._fit(sc["headline"], th.headline_weight, th.headline_size, th.card_max_width), th.fg))
        if sc.get("caption"):
            gaps.append(18)
            items.append((sc["caption"], self._fit(sc["caption"], th.caption_weight, th.caption_size, th.card_max_width), th.muted))
        layer = self._text_layer(items, gaps)
        self._cards[si] = (layer, (0, th.card_center_y - layer.height // 2))
        return self._cards[si]

    def subtitle(self, text: str) -> tuple[Image.Image, tuple[int, int]]:
        if text in self._subs:
            return self._subs[text]
        th = self.th
        rows = self._wrap(text, th.subtitle_weight, th.subtitle_size, th.subtitle_max_width)
        rows = [(r, self._fit(r, th.subtitle_weight, th.subtitle_size, th.subtitle_max_width), th.fg) for r in rows]
        layer = self._text_layer(rows, [14] * (len(rows) - 1))
        self._subs[text] = (layer, (0, th.subtitle_center_y - layer.height // 2))
        return self._subs[text]

    # ---------- frames ----------
    def frame(self, cue: Cue, scene_start: float, t: float) -> Image.Image:
        th = self.th
        img = self.base.copy()
        card, (x, y) = self.card(cue.scene)
        p = min(1.0, (t - scene_start) / th.anim_duration) if th.anim_duration else 1.0
        if p < 1.0:
            e = 1 - (1 - p) ** 3  # ease-out cubic
            faded = card.copy()
            faded.putalpha(faded.getchannel("A").point(lambda a: round(a * e)))
            img.alpha_composite(faded, (x, y + round(th.anim_offset * (1 - e))))
        else:
            img.alpha_composite(card, (x, y))
        sub, pos = self.subtitle(cue.text)
        img.alpha_composite(sub, pos)
        return img.convert("RGB")

    def render(self, cues: list[Cue], audio: Path, out: Path, bgm: Path | None = None,
               bgm_volume: float = 0.12) -> Path:
        th = self.th
        total = cues[-1].end
        scene_start = {}
        for c in cues:
            scene_start.setdefault(c.scene, c.start)

        cmd = ["ffmpeg", "-y", "-v", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{th.width}x{th.height}", "-r", str(th.fps), "-i", "-",
               "-i", str(audio)]
        if bgm:
            cmd += ["-stream_loop", "-1", "-i", str(bgm),
                    "-filter_complex", f"[2:a]volume={bgm_volume}[b];[1:a][b]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]"]
        else:
            cmd += ["-map", "0:v", "-map", "1:a"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]

        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        n_frames = int(total * th.fps + 0.5)
        ci, cache_key, cached = 0, None, None
        try:
            for fi in range(n_frames):
                t = fi / th.fps
                while ci < len(cues) - 1 and t >= cues[ci].end:
                    ci += 1
                cue = cues[ci]
                start = scene_start[cue.scene]
                if t - start < th.anim_duration:
                    buf = self.frame(cue, start, t).tobytes()
                else:
                    if cache_key != ci:
                        cache_key, cached = ci, self.frame(cue, start, t + th.anim_duration).tobytes()
                    buf = cached
                proc.stdin.write(buf)
        finally:
            proc.stdin.close()
            if proc.wait() != 0:
                raise RuntimeError("ffmpeg 인코딩 실패")
        return out
