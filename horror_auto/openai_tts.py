"""
Generates a creepy horror voiceover using OpenAI TTS.
Voice: 'onyx' — deep cinematic male.
Then applies horror audio effects with FFmpeg:
  - reverb / room echo
  - bass boost
  - slight pitch drop
  - gentle compression for loudness
"""
import os
import shutil
import subprocess
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv
import config

load_dotenv()
client  = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
FFMPEG  = shutil.which("ffmpeg") or "ffmpeg"


# ── audio duration helper ─────────────────────────────────────

def _get_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1",
         str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 28.0


# ── subtitle builder ──────────────────────────────────────────

def _build_srt(script: str, total_duration: float, out_path: Path) -> None:
    """Simple evenly-spaced SRT: 5 words per caption block."""
    words  = script.split()
    chunk  = 5
    groups = [words[i:i+chunk] for i in range(0, len(words), chunk)]
    n      = len(groups)
    dur    = total_duration / n

    def fmt(sec: float) -> str:
        sec = max(0.0, sec)
        h   = int(sec // 3600)
        m   = int((sec % 3600) // 60)
        s   = int(sec % 60)
        ms  = int((sec - int(sec)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    lines = []
    for i, group in enumerate(groups):
        start = i * dur
        end   = start + dur - 0.05
        lines += [str(i+1), f"{fmt(start)} --> {fmt(end)}", " ".join(group), ""]

    out_path.write_text("\n".join(lines), encoding="utf-8")


# ── horror audio processing ───────────────────────────────────

def _apply_horror_fx(raw_mp3: Path, out_mp3: Path) -> None:
    """
    Apply horror audio chain with FFmpeg:
      1. aecho  — cave-like reverb / echo
      2. bass   — boost low frequencies for a menacing tone
      3. atempo — very slight slow-down (0.95x) for dread
      4. loudnorm — consistent loudness
    """
    cmd = [
        FFMPEG, "-y",
        "-i", str(raw_mp3),
        "-af", (
            "aecho=0.8:0.7:60|80:0.35|0.2,"   # double-tap echo (cave reverb)
            "bass=g=5:f=100:w=200,"             # +5dB bass around 100Hz
            "atempo=0.95,"                      # 5% slower = more ominous
            "loudnorm=I=-16:TP=-1.5:LRA=11"    # broadcast loudness normalise
        ),
        "-ar", "44100",
        str(out_mp3),
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        # FX failed — just copy raw voice
        import shutil as sh
        sh.copy2(str(raw_mp3), str(out_mp3))


# ── public API ────────────────────────────────────────────────

def generate_voiceover(story_id: str, script: str) -> tuple[Path, Path]:
    """
    Returns (audio_path, subtitle_path).
    audio_path is the horror-FX processed MP3.
    """
    raw_path   = config.AUDIO_OUT_DIR / f"{story_id}_raw.mp3"
    audio_path = config.AUDIO_OUT_DIR / f"{story_id}.mp3"
    sub_path   = config.SUB_OUT_DIR   / f"{story_id}.srt"

    # 1. Generate with OpenAI TTS
    print("[tts] Generating voiceover with OpenAI TTS (onyx)...")
    response = client.audio.speech.create(
        model="tts-1-hd",      # HD model = higher quality
        voice="onyx",          # deep cinematic male voice
        input=script,
        speed=0.90,            # slightly slow for horror feel
    )
    response.stream_to_file(str(raw_path))
    print(f"[tts] Raw voice saved ({raw_path.stat().st_size//1024} KB)")

    # 2. Apply horror audio effects
    print("[tts] Applying horror audio effects (reverb, bass, slowdown)...")
    _apply_horror_fx(raw_path, audio_path)
    raw_path.unlink(missing_ok=True)   # clean up raw file

    # 3. Build subtitles
    duration = _get_duration(audio_path)
    _build_srt(script, duration, sub_path)

    print(f"[tts] Final audio -> {audio_path.name}  ({duration:.1f}s)")
    print(f"[tts] Subtitles   -> {sub_path.name}")
    return audio_path, sub_path
