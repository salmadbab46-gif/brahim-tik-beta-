"""
test_video.py — One-shot test: generates and builds a single horror short.

Run:  python test_video.py

What it does:
  1. GPT-4o-mini generates an original horror story
  2. OpenAI TTS (onyx voice) narrates it
  3. yt-dlp downloads a horror atmosphere video from YouTube
  4. FFmpeg assembles the 30-second vertical short with burned captions
  5. Opens the finished video for you to preview
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Sanity checks before anything else ───────────────────────
def check_env():
    key = os.getenv("OPENAI_API_KEY", "")
    if not key or key.startswith("your_"):
        print("ERROR: OPENAI_API_KEY not set in .env")
        sys.exit(1)
    if not shutil.which("ffmpeg"):
        print("ERROR: ffmpeg not found in PATH.")
        print("Install it from https://www.gyan.dev/ffmpeg/builds/")
        print("Then add C:\\ffmpeg\\bin to your Windows PATH.")
        sys.exit(1)
    print("[check] OpenAI key: OK")
    print("[check] FFmpeg: OK")

check_env()

# ── Imports after env check ───────────────────────────────────
import config
from gpt_story      import generate_story
from openai_tts     import generate_voiceover
from youtube_fetcher import get_youtube_video
from video_builder  import build_video

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


def main():
    print("\n" + "="*55)
    print("  HORROR AUTO — TEST RUN")
    print("="*55 + "\n")

    # 1. Generate story
    story    = generate_story()
    story_id = "test_001"
    title    = story["title"]
    script   = story["script"]

    print(f"\nTitle  : {title}")
    print(f"Script : {script}\n")

    # 2. Generate voiceover
    audio_path, sub_path = generate_voiceover(story_id, script)

    # 3. Get YouTube background video
    bg_video = get_youtube_video()

    # 4. Build the video
    final_video = build_video(
        story_id=story_id,
        title=title,
        audio_path=audio_path,
        sub_path=sub_path,
        bg_video=bg_video,
    )

    print("\n" + "="*55)
    print("  VIDEO READY!")
    print(f"  {final_video}")
    print("="*55 + "\n")

    # 5. Open the video automatically
    if sys.platform == "win32":
        os.startfile(str(final_video))
    else:
        subprocess.run(["open", str(final_video)])


if __name__ == "__main__":
    main()
