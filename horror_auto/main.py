"""
main.py — Run one full pipeline cycle:
  1. Fetch a fresh horror story from Reddit
  2. Generate AI voiceover + subtitles
  3. Download horror background video
  4. Build the 30-second MP4
  5. Post to YouTube Shorts + TikTok

Run directly:  python main.py
Run on schedule: python scheduler.py
"""
import sys
from pathlib import Path

import config
from story_fetcher   import fetch_story
from tts_generator   import generate_voiceover
from video_downloader import get_background_video
from video_builder   import build_video
from poster_youtube  import upload_to_youtube
from poster_tiktok   import upload_to_tiktok


def run_pipeline() -> bool:
    """
    Executes one full content creation + posting cycle.
    Returns True if a video was produced and posted, False otherwise.
    """
    print("\n" + "="*55)
    print("  HORROR AUTO — starting pipeline run")
    print("="*55)

    # ── 1. Fetch story ────────────────────────────────────
    story = fetch_story()
    if not story:
        print("[main] No story available. Stopping.")
        return False

    story_id = story["id"]
    title    = story["title"]
    script   = story["script"]

    print(f"\n[main] Story: '{title[:60]}'")
    print(f"[main] Script preview: {script[:100]}...\n")

    # ── 2. Generate voiceover ─────────────────────────────
    try:
        audio_path, sub_path = generate_voiceover(story_id, script)
    except Exception as e:
        print(f"[main] TTS failed: {e}")
        return False

    # ── 3. Get background video ───────────────────────────
    try:
        bg_video = get_background_video()
    except Exception as e:
        print(f"[main] Background video failed: {e}")
        return False

    # ── 4. Build final video ──────────────────────────────
    try:
        final_video = build_video(
            story_id=story_id,
            title=title,
            audio_path=audio_path,
            sub_path=sub_path,
            bg_video=bg_video,
        )
    except Exception as e:
        print(f"[main] Video build failed: {e}")
        return False

    if not final_video.exists():
        print("[main] Video file missing after build — aborting.")
        return False

    # ── 5. Post ───────────────────────────────────────────
    description = (
        f"From r/{story['subreddit']}\n\n"
        f"{script[:300]}...\n\n"
        f"{config.CHANNEL_TAGS}"
    )

    yt_url = upload_to_youtube(final_video, title, description)
    tt_id  = upload_to_tiktok(final_video, title)

    print("\n" + "="*55)
    print("  PIPELINE COMPLETE")
    if yt_url:
        print(f"  YouTube : {yt_url}")
    if tt_id:
        print(f"  TikTok  : published (ID {tt_id})")
    if not yt_url and not tt_id:
        print("  (no platforms configured — video saved locally)")
    print(f"  Local   : {final_video}")
    print("="*55 + "\n")
    return True


if __name__ == "__main__":
    success = run_pipeline()
    sys.exit(0 if success else 1)
