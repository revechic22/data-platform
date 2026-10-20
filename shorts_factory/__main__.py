"""CLI

  # 주제(+기사)로 대본 생성 → 영상까지
  python -m shorts_factory make --topic "빚투 반대매매 급증" --source article.txt -o out/빚투.mp4

  # 대본만 생성 (검토·수정용)
  python -m shorts_factory script --topic "..." --source article.txt -o out/빚투.json

  # 이미 있는 대본으로 영상 만들기
  python -m shorts_factory render shorts_factory/examples/krstock.json -o out/krstock.mp4

  # 썸네일처럼 특정 씬 한 장만 확인
  python -m shorts_factory preview shorts_factory/examples/krstock.json --scene 3 -o out/s3.png
"""

import argparse
from pathlib import Path

from . import script as scr


def _read_source(path: str | None) -> str:
    return Path(path).read_text(encoding="utf-8") if path else ""


def main() -> None:
    ap = argparse.ArgumentParser(prog="shorts_factory")
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("make", "script"):
        p = sub.add_parser(name)
        p.add_argument("--topic", required=True)
        p.add_argument("--source", help="참고 기사/자료 텍스트 파일")
        p.add_argument("-o", "--out", required=True)
        p.add_argument("--model", default=None)
        if name == "make":
            p.add_argument("--tts", default="edge", choices=["edge", "silent"])
            p.add_argument("--bgm")

    p = sub.add_parser("render")
    p.add_argument("script")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--tts", default="edge", choices=["edge", "silent"])
    p.add_argument("--bgm")

    p = sub.add_parser("preview")
    p.add_argument("script")
    p.add_argument("--scene", type=int, default=0)
    p.add_argument("-o", "--out", required=True)

    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    if a.cmd in ("make", "script"):
        from .scriptgen import MODEL, generate

        data = generate(a.topic, _read_source(a.source), model=a.model or MODEL)
        if a.cmd == "script":
            scr.save(data, out)
            print(f"대본 저장: {out}")
            return
        scr.save(data, out.with_suffix(".json"))
    else:
        data = scr.load(a.script)

    if a.cmd == "preview":
        from .render import Cue, Renderer

        sc = data["scenes"][a.scene]
        Renderer(data).frame(Cue(a.scene, sc["lines"][0], 0, 1), 0, 1).save(out)
        print(f"미리보기 저장: {out}")
        return

    from .pipeline import make_video

    make_video(data, out, engine=a.tts, bgm=Path(a.bgm) if a.bgm else None)
    print(f"영상 저장: {out}")


if __name__ == "__main__":
    main()
