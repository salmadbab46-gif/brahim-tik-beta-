"""
Generates a 70-80 word original horror story using GPT.
No Reddit needed — stories are 100% AI-generated and copyright-free.
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are a master horror story writer specializing in
short, punchy horror stories for social media. You write in the style of
r/nosleep and creepypasta — deeply unsettling, atmospheric, with shocking
twists. Your stories are always original and never copied."""

def generate_story() -> dict:
    """
    Returns a dict with:
        title   – short catchy title (max 60 chars)
        script  – the horror story body (70-80 words, for ~30 sec narration)
    """
    print("[gpt_story] Generating horror story with GPT...")

    # Generate title
    title_resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": (
                "Write a short, terrifying horror story title (max 8 words). "
                "Make it cryptic and chilling. Output ONLY the title, nothing else."
            )},
        ],
        max_tokens=30,
        temperature=1.0,
    )
    title = title_resp.choices[0].message.content.strip().strip('"')

    # Generate story body
    story_resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": (
                f"Write a horror story titled '{title}'.\n\n"
                "Rules:\n"
                "- Exactly 70-80 words (count carefully)\n"
                "- Written in first person\n"
                "- Atmospheric, deeply unsettling\n"
                "- Must have a shocking or ambiguous twist in the last sentence\n"
                "- No titles, no labels — just the story text\n"
                "- Written to be narrated aloud (no asterisks, no markdown)"
            )},
        ],
        max_tokens=200,
        temperature=1.0,
    )
    script = story_resp.choices[0].message.content.strip()

    word_count = len(script.split())
    print(f"[gpt_story] Title: '{title}'")
    print(f"[gpt_story] Story ({word_count} words): {script[:80]}...")
    return {"title": title, "script": script}
