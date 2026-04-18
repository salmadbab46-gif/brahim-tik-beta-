"""
Uploads the finished short to TikTok via the Content Posting API.

NOTE: TikTok's Content Posting API requires:
  1. A TikTok developer account (developers.tiktok.com)
  2. An approved app with "video.publish" scope
  3. A user access token from OAuth flow

If you don't have these yet, run main.py — TikTok upload will be skipped
and YouTube will still work. See SETUP.md for how to get TikTok API access.
"""
import requests
from pathlib import Path
import config


def upload_to_tiktok(video_path: Path, title: str) -> str | None:
    """
    Uploads video to TikTok. Returns video ID on success, None on skip/failure.
    Uses TikTok Content Posting API v2 (Direct Post).
    """
    if not config.TIKTOK_ACCESS_TOKEN or config.TIKTOK_ACCESS_TOKEN == "your_tiktok_access_token":
        print("[tiktok] No access token configured — skipping TikTok upload.")
        return None

    print("[tiktok] Uploading to TikTok...")

    # Step 1: Initialize upload
    init_url  = "https://open.tiktokapis.com/v2/post/publish/video/init/"
    file_size = video_path.stat().st_size
    headers   = {
        "Authorization": f"Bearer {config.TIKTOK_ACCESS_TOKEN}",
        "Content-Type":  "application/json; charset=UTF-8",
    }

    caption = f"{title[:150]} {config.CHANNEL_TAGS}"[:2200]

    payload = {
        "post_info": {
            "title":            caption,
            "privacy_level":    "PUBLIC_TO_EVERYONE",
            "disable_duet":     False,
            "disable_comment":  False,
            "disable_stitch":   False,
            "video_cover_timestamp_ms": 1000,
        },
        "source_info": {
            "source":           "FILE_UPLOAD",
            "video_size":       file_size,
            "chunk_size":       file_size,     # single chunk
            "total_chunk_count": 1,
        },
    }

    try:
        resp = requests.post(init_url, json=payload, headers=headers, timeout=30)
        resp.raise_for_status()
        data       = resp.json()["data"]
        upload_url = data["upload_url"]
        publish_id = data["publish_id"]
    except Exception as e:
        print(f"[tiktok] Init failed: {e}")
        return None

    # Step 2: Upload the file bytes
    try:
        with open(video_path, "rb") as f:
            video_bytes = f.read()

        upload_headers = {
            "Content-Type":  "video/mp4",
            "Content-Range": f"bytes 0-{file_size-1}/{file_size}",
            "Content-Length": str(file_size),
        }
        up_resp = requests.put(upload_url, data=video_bytes, headers=upload_headers, timeout=120)
        up_resp.raise_for_status()
    except Exception as e:
        print(f"[tiktok] Upload failed: {e}")
        return None

    print(f"[tiktok] Uploaded. Publish ID: {publish_id}")
    return publish_id
