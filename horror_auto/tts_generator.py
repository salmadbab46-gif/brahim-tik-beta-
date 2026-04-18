"""
Converts story text to a creepy voiceover using edge-tts (free, no API key).
Also generates word-level subtitle timing.
"""
import asyncio
import json
from pathlib import Path
import edge_tts
import config


async def _generate(text: str, audio_path: Path, sub_path: Path) -> None:
    communicate = edge_tts.Communicate(
        text,
        voice=config.TTS_VOICE,
        rate=config.TTS_RATE,
        pitch=config.TTS_PITCH,
    )
    submaker = edge_tts.SubMaker()

    with open(audio_path, "wb") as audio_file:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_file.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                submaker.create_sub(
                    (chunk["offset"], chunk["duration"]),
                    chunk["text"],
                )

    # Save as SRT subtitle file
    srt_content = submaker.generate_subs()
    sub_path.write_text(srt_content, encoding="utf-8")


def generate_voiceover(story_id: str, text: str) -> tuple[Path, Path]:
    """
    Returns (audio_path, subtitle_path) for the given story.
    Both files are saved to the output directories.
    """
    audio_path = config.AUDIO_OUT_DIR / f"{story_id}.mp3"
    sub_path   = config.SUB_OUT_DIR   / f"{story_id}.srt"

    print(f"[tts] Generating voiceover for {story_id}...")
    asyncio.run(_generate(text, audio_path, sub_path))
    print(f"[tts] Saved audio → {audio_path}")
    print(f"[tts] Saved subtitles → {sub_path}")
    return audio_path, sub_path
