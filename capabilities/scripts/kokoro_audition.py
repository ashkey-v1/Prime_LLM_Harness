"""Generate a local audition gallery for every Kokoro English voice.

This is an isolated test utility. It does not modify PRIME's voice.py or .env.
"""
from pathlib import Path
from urllib.request import urlretrieve
import html
import time

from kokoro_onnx import Kokoro
import soundfile as sf

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ROOT = PROJECT_ROOT / "capabilities" / "data" / "kokoro_audition"
ROOT.mkdir(parents=True, exist_ok=True)
MODEL = ROOT / "kokoro-v1.0.int8.onnx"
VOICES = ROOT / "voices-v1.0.bin"
AUDIO = ROOT / "audio"
AUDIO.mkdir(exist_ok=True)

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
ASSETS = {
    MODEL: BASE + "kokoro-v1.0.int8.onnx",
    VOICES: BASE + "voices-v1.0.bin",
}

VOICE_GROUPS = {
    "American English · Female": [
        "af_heart", "af_alloy", "af_aoede", "af_bella", "af_jessica",
        "af_kore", "af_nicole", "af_nova", "af_river", "af_sarah", "af_sky",
    ],
    "American English · Male": [
        "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam",
        "am_michael", "am_onyx", "am_puck", "am_santa",
    ],
    "British English · Female": [
        "bf_alice", "bf_emma", "bf_isabella", "bf_lily",
    ],
    "British English · Male": [
        "bm_daniel", "bm_fable", "bm_george", "bm_lewis",
    ],
}

# Identical wording lets you compare the voices fairly.
SAMPLE_TEXT = (
    "Good evening. I am PRIME, your personal AI assistant. "
    "All systems are operational. I can help you plan, analyze information, "
    "solve problems, and carry out tasks with precision. "
    "How may I assist you today?"
)

def download_if_missing(path: Path, url: str):
    if path.exists() and path.stat().st_size > 1_000_000:
        print(f"Already downloaded: {path.name}")
        return
    print(f"Downloading {path.name}...")
    urlretrieve(url, path)
    print(f"Downloaded {path.name} ({path.stat().st_size / 1_000_000:.1f} MB)")

def voice_label(voice: str) -> str:
    return voice.replace("_", " ").title()

def main():
    for path, url in ASSETS.items():
        download_if_missing(path, url)

    print("\nLoading Kokoro INT8 model on ONNX Runtime...")
    tts = Kokoro(str(MODEL), str(VOICES))
    cards = []
    failures = []
    total = sum(len(v) for v in VOICE_GROUPS.values())
    index = 0
    started = time.perf_counter()

    try:
        for group, voices in VOICE_GROUPS.items():
            for voice in voices:
                index += 1
                filename = f"{voice}.wav"
                output = AUDIO / filename
                print(f"[{index}/{total}] Synthesizing {voice}...")
                try:
                    samples, sample_rate = tts.create(
                        SAMPLE_TEXT,
                        voice=voice,
                        speed=1.0,
                        lang="en-gb" if voice.startswith("b") else "en-us",
                    )
                    sf.write(str(output), samples, sample_rate, subtype="PCM_16")
                    cards.append((group, voice, filename))
                    print(f"    Saved {output}")
                except Exception as exc:
                    failures.append((voice, str(exc)))
                    print(f"    FAILED: {exc}")
    finally:
        try:
            tts.voices.close()
        except Exception:
            pass

    sections = []
    for group in VOICE_GROUPS:
        items = [(g, v, f) for g, v, f in cards if g == group]
        if not items:
            continue
        entries = "\n".join(
            f'''<article class="voice">
  <div class="voice-name">{html.escape(voice_label(voice))}</div>
  <div class="voice-id">{html.escape(voice)}</div>
  <audio controls preload="none" src="audio/{html.escape(filename)}"></audio>
</article>'''
            for _, voice, filename in items
        )
        sections.append(f'<section><h2>{html.escape(group)}</h2><div class="grid">{entries}</div></section>')

    failure_html = ""
    if failures:
        failure_html = "<section><h2>Generation errors</h2><ul>" + "".join(
            f"<li>{html.escape(v)}: {html.escape(e)}</li>" for v, e in failures
        ) + "</ul></section>"

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PRIME · Kokoro Voice Audition</title>
<style>
:root {{ color-scheme: dark; --bg:#0b1018; --panel:#131c29; --line:#26364a; --text:#e7edf5; --muted:#94a7bc; --accent:#65b8d9; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; padding:34px 22px 60px; background:var(--bg); color:var(--text); font:15px/1.55 Segoe UI,system-ui,sans-serif; }}
main {{ max-width:1050px; margin:auto; }}
header {{ padding:26px; border:1px solid var(--line); border-radius:18px; background:linear-gradient(135deg,#17283a,#101722); }}
h1 {{ margin:0 0 8px; font-size:30px; letter-spacing:.02em; }}
p {{ color:var(--muted); }}
.sample {{ padding:14px 16px; border-left:3px solid var(--accent); background:#0d1520; border-radius:8px; color:#dce8f2; }}
section {{ margin-top:30px; }}
h2 {{ font-size:18px; color:var(--accent); margin-bottom:12px; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(245px,1fr)); gap:12px; }}
.voice {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:14px; }}
.voice-name {{ font-weight:650; }}
.voice-id {{ color:var(--muted); font:12px ui-monospace,monospace; margin:2px 0 10px; }}
audio {{ width:100%; height:38px; }}
.note {{ font-size:13px; }}
</style>
</head>
<body><main>
<header>
  <h1>PRIME · Kokoro Voice Audition</h1>
  <p>Listen to all {len(cards)} successfully generated English voices. Every sample uses the same script and normal speed.</p>
  <div class="sample">{html.escape(SAMPLE_TEXT)}</div>
  <p class="note">Local audition gallery · Kokoro 82M INT8 · PRIME's current Piper voice has not been changed.</p>
</header>
{''.join(sections)}
{failure_html}
</main></body></html>'''
    index_file = ROOT / "index.html"
    index_file.write_text(page, encoding="utf-8")
    elapsed = time.perf_counter() - started
    print(f"\nDone. Generated {len(cards)}/{total} voices in {elapsed:.1f}s.")
    print(f"Open this file in your browser:\n{index_file.resolve()}")

if __name__ == "__main__":
    main()
