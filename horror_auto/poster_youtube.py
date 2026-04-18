"""
Uploads the finished short to YouTube Shorts via YouTube Data API v3.
"""
import os
import json
from pathlib import Path
import google.oauth2.credentials
import google_auth_oauthlib.flow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
import config

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _get_service():
    token_file = Path(config.YOUTUBE_TOKEN_FILE)

    if token_file.exists():
        creds = google.oauth2.credentials.Credentials.from_authorized_user_file(
            str(token_file), SCOPES
        )
    else:
        flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
            config.YOUTUBE_SECRETS_FILE, SCOPES
        )
        creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json())

    return build("youtube", "v3", credentials=creds)


def upload_to_youtube(video_path: Path, title: str, description: str = "") -> str | None:
    """
    Uploads video as an unlisted YouTube Short.
    Returns the YouTube video URL, or None on failure.
    """
    if not Path(config.YOUTUBE_SECRETS_FILE).exists():
        print("[youtube] client_secrets.json not found — skipping YouTube upload.")
        return None

    print("[youtube] Uploading to YouTube Shorts...")

    tags = config.CHANNEL_TAGS.split() + ["#Shorts", "horror", "scary", "creepypasta"]

    body = {
        "snippet": {
            "title":       f"{title[:80]} #Shorts",
            "description": f"{description}\n\n{config.CHANNEL_TAGS}\n#Shorts",
            "tags":        tags,
            "categoryId":  "22",   # People & Blogs (common for story channels)
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        str(video_path),
        mimetype="video/mp4",
        resumable=True,
        chunksize=1024 * 1024,
    )

    try:
        service  = _get_service()
        request  = service.videos().insert(part="snippet,status", body=body, media_body=media)
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                print(f"[youtube] Upload {int(status.progress() * 100)}%...")

        vid_id = response["id"]
        url    = f"https://www.youtube.com/shorts/{vid_id}"
        print(f"[youtube] Uploaded: {url}")
        return url

    except Exception as e:
        print(f"[youtube] Upload failed: {e}")
        return None
