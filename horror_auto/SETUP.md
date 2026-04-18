# Horror Auto — Setup Guide

## Step 1: Install Prerequisites

### Python (3.10+)
Download from https://python.org — check "Add to PATH" during install.

### FFmpeg (required for video building)
1. Download from https://ffmpeg.org/download.html → Windows builds → gyan.dev
2. Extract the zip (e.g. to `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to your Windows PATH:
   - Search "Environment Variables" in Start Menu
   - Edit "Path" → Add `C:\ffmpeg\bin`
4. Test: open Command Prompt, type `ffmpeg -version`

---

## Step 2: Install Python Packages

Open Command Prompt in the `horror_auto` folder and run:

```
pip install -r requirements.txt
```

---

## Step 3: Get API Keys

### Reddit API (free)
1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" → choose **script**
3. Name: HorrorBot, Redirect URI: http://localhost:8080
4. Copy the **client ID** (below app name) and **client secret**

### Pexels API (free, 200 req/hr)
1. Go to https://www.pexels.com/api/
2. Sign up → "Your API Key"

### YouTube API
1. Go to https://console.cloud.google.com
2. Create a new project
3. Enable "YouTube Data API v3"
4. Credentials → Create → OAuth 2.0 Client ID → Desktop App
5. Download JSON → rename it to `client_secrets.json`
6. Put it in the `horror_auto` folder
7. First run will open a browser to log in once — token saved after that

### TikTok API (optional — can skip for now)
1. Go to https://developers.tiktok.com
2. Create an app and request "Content Posting API" access
3. This requires approval (takes a few days)
4. Once approved, get your access token via OAuth
5. Add to `.env` file

---

## Step 4: Create .env File

Copy `.env.example` to `.env` and fill in your keys:

```
REDDIT_CLIENT_ID=abc123
REDDIT_CLIENT_SECRET=xyz789
REDDIT_USER_AGENT=HorrorBot/1.0 by YourRedditUsername
PEXELS_API_KEY=your_pexels_key
CHANNEL_NAME=Horror Stories Daily
CHANNEL_TAGS=#HorrorStories #Scary #Creepypasta #Nosleep #HorrorShorts
```

---

## Step 5: Add Horror Background Music (Optional but recommended)

1. Download free horror/ambient music from:
   - https://pixabay.com/music/search/horror/
   - https://freemusicarchive.org (filter by CC license)
   - https://incompetech.com (Kevin MacLeod — free with attribution)
2. Save MP3 files to: `horror_auto/assets/music/`
3. The system will randomly pick one each video

---

## Step 6: (Optional) Add Horror Font

1. Download a free horror font, e.g. "Creepster" from Google Fonts
2. Rename to `horror.ttf`
3. Put in `horror_auto/assets/fonts/`

---

## Step 7: Test Run

```
python main.py
```

This runs one full cycle:
- Fetches a story
- Generates voiceover
- Downloads background video
- Builds the video
- Posts to YouTube (and TikTok if configured)

Check `output/videos/` for the finished MP4.

---

## Step 8: Run on Schedule (Auto-pilot)

```
python scheduler.py
```

Posts every 6 hours automatically. Keep this terminal open.
To change frequency, edit `POST_INTERVAL_HOURS` in `config.py`.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Make sure FFmpeg is in your PATH (Step 1) |
| `No module named 'praw'` | Run `pip install -r requirements.txt` |
| YouTube auth browser doesn't open | Run in a non-headless environment (your local PC, not a server) |
| Pexels returns empty | Check your API key in `.env` |
| Story already used | Stories tracked in `posted.txt` — delete it to reset |
