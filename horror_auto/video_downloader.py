"""
Downloads a royalty-free horror background video from Pexels.
Caches downloaded files so we don't re-download the same clip.
"""
import random
import requests
from pathlib import Path
import config

CACHE_DIR = config.ASSETS_DIR / "bg_videos"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _search_pexels(query: str) -> list[dict]:
    """Return list of video result dicts from Pexels."""
    headers = {"Authorization": config.PEXELS_API_KEY}
    params  = {
        "query":    query,
        "per_page": 15,
        "orientation": "portrait",   # vertical for Shorts / TikTok
    }
    resp = requests.get(
        "https://api.pexels.com/videos/search",
        headers=headers,
        params=params,
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json().get("videos", [])


def _best_file(video: dict) -> str | None:
    """Pick the video file closest to 1080p from a Pexels video dict."""
    files = video.get("video_files", [])
    # Prefer HD portrait files
    portrait = [f for f in files if f.get("width", 0) < f.get("height", 1)]
    if portrait:
        files = portrait
    files.sort(key=lambda f: abs(f.get("height", 0) - 1920))
    return files[0]["link"] if files else None


def _download(url: str, dest: Path) -> None:
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)


def get_background_video() -> Path:
    """
    Downloads (or returns cached) a random horror background video.
    Falls back to next search term if one fails.
    """
    terms = config.HORROR_SEARCH_TERMS.copy()
    random.shuffle(terms)

    for term in terms:
        try:
            results = _search_pexels(term)
        except Exception as e:
            print(f"[downloader] Pexels search failed for '{term}': {e}")
            continue

        if not results:
            continue

        video = random.choice(results)
        vid_id = video["id"]
        cached = CACHE_DIR / f"{vid_id}.mp4"

        if cached.exists():
            print(f"[downloader] Using cached bg video: {cached.name}")
            return cached

        url = _best_file(video)
        if not url:
            continue

        print(f"[downloader] Downloading bg video ({term})...")
        try:
            _download(url, cached)
            print(f"[downloader] Saved → {cached}")
            return cached
        except Exception as e:
            print(f"[downloader] Download failed: {e}")
            if cached.exists():
                cached.unlink()
            continue

    raise RuntimeError("[downloader] Could not download any background video.")
