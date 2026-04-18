"""
Central configuration — loads from .env and sets all constants.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ────────────────────────────────────────────────────
BASE_DIR        = Path(__file__).parent
ASSETS_DIR      = BASE_DIR / "assets"
MUSIC_DIR       = ASSETS_DIR / "music"
FONTS_DIR       = ASSETS_DIR / "fonts"
OUTPUT_DIR      = BASE_DIR / "output"
VIDEO_OUT_DIR   = OUTPUT_DIR / "videos"
AUDIO_OUT_DIR   = OUTPUT_DIR / "audio"
SUB_OUT_DIR     = OUTPUT_DIR / "subtitles"
POSTED_LOG      = BASE_DIR / "posted.txt"   # tracks story IDs already used

# ── Video settings ───────────────────────────────────────────
VIDEO_WIDTH     = 1080
VIDEO_HEIGHT    = 1920
VIDEO_FPS       = 30
TARGET_DURATION = 30          # seconds
WORDS_PER_MIN   = 155         # narration speed for word-count trimming
MAX_WORDS       = int(TARGET_DURATION / 60 * WORDS_PER_MIN)  # ~77 words

# ── TTS voice (edge-tts) ─────────────────────────────────────
# Deep, slow, creepy male voice
TTS_VOICE       = "en-US-GuyNeural"
TTS_RATE        = "-10%"      # slower = more ominous
TTS_PITCH       = "-5Hz"      # slightly lower pitch

# ── Caption style ────────────────────────────────────────────
CAPTION_FONT_SIZE  = 60
CAPTION_BOLD       = True
CAPTION_COLOR      = "white"
CAPTION_OUTLINE    = "black"
CAPTION_OUTLINE_W  = 3
CAPTION_POSITION   = "bottom"    # burned-in near bottom

# ── Background video search keywords (Pexels) ───────────────
HORROR_SEARCH_TERMS = [
    "dark forest fog",
    "abandoned house night",
    "horror atmosphere",
    "dark hallway",
    "graveyard night",
    "fog night dark",
    "eerie dark woods",
    "haunted building",
]

# ── Reddit sources ───────────────────────────────────────────
REDDIT_SUBREDDITS  = ["nosleep", "creepypasta", "shortscarystories", "TrueScaryStories"]
REDDIT_SORT        = "hot"     # hot / top / new
REDDIT_LIMIT       = 25        # posts to fetch per run

# ── API credentials ──────────────────────────────────────────
OPENAI_API_KEY       = os.getenv("OPENAI_API_KEY")

REDDIT_CLIENT_ID     = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT    = os.getenv("REDDIT_USER_AGENT", "HorrorBot/1.0")

PEXELS_API_KEY       = os.getenv("PEXELS_API_KEY")

YOUTUBE_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
YOUTUBE_TOKEN_FILE   = "youtube_token.json"

TIKTOK_CLIENT_KEY    = os.getenv("TIKTOK_CLIENT_KEY", "")
TIKTOK_ACCESS_TOKEN  = os.getenv("TIKTOK_ACCESS_TOKEN", "")

# ── Branding ─────────────────────────────────────────────────
CHANNEL_NAME  = os.getenv("CHANNEL_NAME", "Horror Stories Daily")
CHANNEL_TAGS  = os.getenv("CHANNEL_TAGS", "#HorrorStories #Scary #Creepypasta #Nosleep #HorrorShorts")

# ── Scheduler ────────────────────────────────────────────────
# Posts once every N hours. Adjust to control posting frequency.
POST_INTERVAL_HOURS = 6
