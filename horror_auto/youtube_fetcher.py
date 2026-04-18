"""
Video source for horror background clips.

Priority order:
  1. Pexels API  — royalty-free horror stock video (free key, reliable)
  2. yt-dlp      — YouTube download (works from CMD/PowerShell)
  3. FFmpeg      — generated dark background (always works, no internet)
"""
import sys
import os
import random
import shutil
import subprocess
from pathlib import Path
import config
CACHE_DIR = config.ASSETS_DIR / "yt_videos"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
PYTHON = sys.executable

HORROR_QUERIES = [
    "horror dark forest",
    "abandoned house scary",
    "graveyard fog night",
    "haunted hallway dark",
    "dark forest fog",
    "creepy woods night",
    "horror atmosphere dark",
]


# ── 1. Pexels (primary — reliable, royalty-free) ──────────────────────────

def _pexels_download() -> Path | None:
    import requests
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("PEXELS_API_KEY", "")
    if not api_key:
        return None

    queries = HORROR_QUERIES.copy()
    random.shuffle(queries)

    for query in queries:
        try:
            resp = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": api_key},
                params={"query": query, "per_page": 15, "orientation": "portrait"},
                timeout=15,
            )
            resp.raise_for_status()
            videos = resp.json().get("videos", [])
        except Exception as e:
            print(f"[video] Pexels search error: {e}")
            continue

        if not videos:
            continue

        # Pick a random video from results
        random.shuffle(videos)
        for vid in videos[:5]:
            vid_id   = vid["id"]
            cached   = CACHE_DIR / f"pexels_{vid_id}.mp4"

            if cached.exists() and cached.stat().st_size > 200_000:
                print(f"[video] Pexels cache hit: {cached.name}")
                return cached

            # Pick the best file (prefer HD portrait)
            files = vid.get("video_files", [])
            portrait = [f for f in files if f.get("height", 0) > f.get("width", 1)]
            pool     = portrait if portrait else files
            pool.sort(key=lambda f: f.get("height", 0), reverse=True)
            if not pool:
                continue

            dl_url = pool[0]["link"]
            print(f"[video] Downloading from Pexels: '{query}' ({pool[0].get('height')}p)...")
            try:
                with requests.get(dl_url, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    with open(cached, "wb") as f:
                        for chunk in r.iter_content(chunk_size=65536):
                            f.write(chunk)
                if cached.stat().st_size > 200_000:
                    print(f"[video] Pexels downloaded -> {cached.name}  ({cached.stat().st_size//1024} KB)")
                    return cached
            except Exception as e:
                print(f"[video] Pexels download error: {e}")
                if cached.exists():
                    cached.unlink()

    return None


# ── 2. yt-dlp (secondary — YouTube, works from CMD) ──────────────────────

def _ytdlp_download() -> Path | None:
    queries = HORROR_QUERIES.copy()
    random.shuffle(queries)

    for i, query in enumerate(queries[:4]):
        out_path = CACHE_DIR / f"yt_bg_{i:02d}.mp4"
        if out_path.exists() and out_path.stat().st_size > 200_000:
            print(f"[video] yt-dlp cache hit: {out_path.name}")
            return out_path

        out_tmpl = str(CACHE_DIR / f"yt_bg_{i:02d}.%(ext)s")
        print(f"[video] yt-dlp YouTube: '{query[:50]}'...")
        try:
            result = subprocess.run(
                [PYTHON, "-m", "yt_dlp",
                 f"ytsearch1:{query}",
                 "-f", "bestvideo[height<=720][ext=mp4]/bestvideo[height<=720]/best[ext=mp4]/best",
                 "-o", out_tmpl,
                 "--no-playlist", "--no-part",
                 "--quiet", "--no-warnings",
                 "--match-filter", "duration < 600"],
                capture_output=True, text=True,
                timeout=120,
                cwd=str(CACHE_DIR),
            )
        except (subprocess.TimeoutExpired, Exception) as e:
            print(f"[video] yt-dlp timeout/error: {e}")
            continue

        # Find downloaded file
        candidates = list(CACHE_DIR.glob(f"yt_bg_{i:02d}.*"))
        if candidates:
            best = max(candidates, key=lambda f: f.stat().st_size)
            if best.stat().st_size > 200_000:
                # Convert to mp4 name if needed
                if best.suffix != ".mp4":
                    best.rename(out_path)
                print(f"[video] yt-dlp downloaded -> {out_path.name}")
                return out_path

    return None


# ── 3. FFmpeg dark background (always works) ──────────────────────────────

def _generate_dark_bg() -> Path:
    out = CACHE_DIR / "local_dark_bg.mp4"
    if out.exists() and out.stat().st_size > 10_000:
        print("[video] Using cached FFmpeg dark background.")
        return out

    print("[video] Generating dark atmospheric background with FFmpeg...")
    cmd = [
        FFMPEG, "-y",
        "-f", "lavfi",
        "-i", "color=c=0x06000e:size=1080x1920:rate=30",
        "-vf", "vignette=PI/2.2,eq=brightness=-0.08:saturation=0.3:gamma=0.75",
        "-t", "40", "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-crf", "26", str(out),
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        cmd = [FFMPEG, "-y", "-f", "lavfi",
               "-i", "color=c=black:size=1080x1920:rate=30",
               "-t", "40", "-pix_fmt", "yuv420p",
               "-c:v", "libx264", "-crf", "26", str(out)]
        subprocess.run(cmd, capture_output=True, check=True)

    print(f"[video] Dark background generated -> {out.name}")
    return out


# ── Public API ────────────────────────────────────────────────────────────

def _check_local_videos() -> Path | None:
    """
    Use any MP4 the user dropped into assets/bg_videos/ or assets/yt_videos/.
    Rotates through them randomly.
    """
    for folder in [config.ASSETS_DIR / "bg_videos", CACHE_DIR]:
        videos = list(folder.glob("*.mp4")) + list(folder.glob("*.webm"))
        # Exclude the generated fallback
        videos = [v for v in videos if "local_dark_bg" not in v.name and v.stat().st_size > 500_000]
        if videos:
            chosen = random.choice(videos)
            print(f"[video] Using local video: {chosen.name}")
            return chosen
    return None


def get_youtube_video() -> Path:
    """
    Returns a horror background video MP4.
    Priority: local files -> Pexels -> yt-dlp -> FFmpeg dark background.
    """
    # 0. Local files the user dropped in (fastest, best quality)
    v = _check_local_videos()
    if v:
        return v

    # 1. Pexels — real HD horror footage, royalty-free (needs PEXELS_API_KEY in .env)
    v = _pexels_download()
    if v:
        return v

    # 2. yt-dlp — YouTube direct download
    v = _ytdlp_download()
    if v:
        return v

    # 3. FFmpeg generated (guaranteed, always works)
    print("[video] No real video source available.")
    print("[video] Add PEXELS_API_KEY to .env or drop MP4s into assets/bg_videos/")
    return _generate_dark_bg()
