"""웹 UI:  streamlit run shorts_factory/app.py"""

import json
import sys
import tempfile
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from shorts_factory import script as scr  # noqa: E402
from shorts_factory.pipeline import make_video  # noqa: E402
from shorts_factory.render import Cue, Renderer  # noqa: E402
from shorts_factory.tts import VOICES  # noqa: E402

EXAMPLE = Path(__file__).parent / "examples" / "krstock.json"
OUT_DIR = Path(__file__).parent / "output"

st.set_page_config(page_title="Shorts Factory", layout="wide")
st.title("Shorts Factory")

if "script_json" not in st.session_state:
    st.session_state.script_json = EXAMPLE.read_text(encoding="utf-8")

left, right = st.columns([3, 2])

with left:
    st.subheader("1. 대본 생성 (Claude)")
    topic = st.text_input("주제", placeholder="예: 빚투 반대매매 급증")
    source = st.text_area("참고 기사/자료 (붙여넣기)", height=160)
    if st.button("대본 생성", disabled=not topic):
        from shorts_factory.scriptgen import generate

        with st.spinner("대본 작성 중..."):
            data = generate(topic, source)
        st.session_state.script_json = json.dumps(data, ensure_ascii=False, indent=2)
        st.rerun()

    st.subheader("2. 대본 편집")
    st.session_state.script_json = st.text_area("script.json", st.session_state.script_json, height=520)

with right:
    try:
        data = scr.validate(json.loads(st.session_state.script_json))
    except Exception as e:  # noqa: BLE001
        st.error(f"대본 오류: {e}")
        st.stop()

    st.subheader("미리보기")
    si = st.slider("씬", 0, len(data["scenes"]) - 1, 0)
    sc = data["scenes"][si]
    st.image(Renderer(data).frame(Cue(si, sc["lines"][0], 0, 1), 0, 1), width=320)

    st.subheader("3. 영상 만들기")
    voice = st.selectbox("목소리", list(VOICES), format_func=lambda v: f"{v} — {VOICES[v]}",
                         index=list(VOICES).index(data.get("voice", "ko-KR-SunHiNeural")) if data.get("voice") in VOICES else 0)
    rate = st.select_slider("말 속도", ["+0%", "+5%", "+10%", "+15%", "+20%", "+25%"], value=data.get("rate", "+10%"))
    bgm = st.file_uploader("배경음악 (선택)", type=["mp3", "wav", "m4a"])
    name = st.text_input("파일 이름", "short")
    if st.button("렌더링", type="primary"):
        data["voice"], data["rate"] = voice, rate
        OUT_DIR.mkdir(exist_ok=True)
        bgm_path = None
        if bgm:
            bgm_path = Path(tempfile.mkdtemp()) / bgm.name
            bgm_path.write_bytes(bgm.getvalue())
        with st.spinner("TTS + 렌더링 중..."):
            out = make_video(data, OUT_DIR / f"{name}.mp4", bgm=bgm_path)
            scr.save(data, out.with_suffix(".json"))
        st.video(str(out))
        st.download_button("mp4 다운로드", out.read_bytes(), file_name=out.name, mime="video/mp4")
