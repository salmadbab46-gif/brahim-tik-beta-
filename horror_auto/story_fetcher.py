"""
Fetches horror stories from Reddit.
Trims to ~77 words so the narration fits in ~30 seconds.
Tracks already-used post IDs to avoid repeats.
"""
import re
import praw
import random
import config


def _load_posted() -> set:
    """Return set of Reddit post IDs already turned into videos."""
    if config.POSTED_LOG.exists():
        return set(config.POSTED_LOG.read_text().splitlines())
    return set()


def _mark_posted(post_id: str) -> None:
    with open(config.POSTED_LOG, "a") as f:
        f.write(post_id + "\n")


def _trim_to_words(text: str, max_words: int) -> str:
    """
    Return at most max_words words from text, ending on a complete sentence
    when possible.
    """
    words = text.split()
    if len(words) <= max_words:
        return text

    chunk = " ".join(words[:max_words])
    # Try to end on a sentence boundary
    last_period = max(chunk.rfind("."), chunk.rfind("!"), chunk.rfind("?"))
    if last_period > len(chunk) // 2:
        return chunk[: last_period + 1].strip()
    return chunk.strip() + "…"


def _clean(text: str) -> str:
    """Remove markdown, URLs, and extra whitespace."""
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"\[.*?\]\(.*?\)", "", text)   # markdown links
    text = re.sub(r"[*_>#`~]", "", text)
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


def fetch_story() -> dict | None:
    """
    Returns a dict with:
        id        – Reddit post ID
        title     – post title (used as video title)
        script    – trimmed narration text (~77 words)
        subreddit – source subreddit
    Returns None if no fresh story found.
    """
    posted = _load_posted()

    reddit = praw.Reddit(
        client_id=config.REDDIT_CLIENT_ID,
        client_secret=config.REDDIT_CLIENT_SECRET,
        user_agent=config.REDDIT_USER_AGENT,
    )

    # Shuffle subreddits for variety
    subreddits = config.REDDIT_SUBREDDITS.copy()
    random.shuffle(subreddits)

    for sub_name in subreddits:
        sub = reddit.subreddit(sub_name)
        try:
            posts = list(sub.hot(limit=config.REDDIT_LIMIT))
        except Exception as e:
            print(f"[story_fetcher] Could not fetch r/{sub_name}: {e}")
            continue

        random.shuffle(posts)

        for post in posts:
            if post.id in posted:
                continue
            if post.is_self is False:
                continue          # skip link posts
            if not post.selftext or len(post.selftext) < 100:
                continue          # skip stubs

            body = _clean(post.selftext)
            if len(body.split()) < 30:
                continue          # too short even after cleaning

            script = _trim_to_words(body, config.MAX_WORDS)

            _mark_posted(post.id)
            print(f"[story_fetcher] Found story: '{post.title[:60]}' from r/{sub_name}")
            return {
                "id":        post.id,
                "title":     post.title,
                "script":    script,
                "subreddit": sub_name,
            }

    print("[story_fetcher] No fresh story found this run.")
    return None
