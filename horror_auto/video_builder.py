"""
Assembles the final 30-second horror short using FFmpeg.

Layout (vertical 1080x1920):
  0–2 s   : horror title card (black bg, red title text)
  2–28 s  : background video + voiceover + captions
  28–30 s : end card "Follow for more horror"
"""
import subprocess
import shutil
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import config

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"


# ── helpers ──────────────────────────────────────────────────

def _make_title_card(title: str, out_path: Path) -> None:
    """Create a 2-second black card with red horror title as a PNG."""
    W, H = config.VIDEO_WIDTH, config.VIDEO_HEIGHT
    img  = Image.new("RGB", (W, H), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Try to load a font, fallback to default
    font_path = config.FONTS_DIR / "horror.ttf"
    try:
        font_title = ImageFont.truetype(str(font_path), size=80)
        font_sub   = ImageFont.truetype(str(font_path), size=40)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub   = font_title

    # Wrap title text
    words    = title.split()
    lines    = []
    line     = []
    max_chars = 20
    for w in words:
        if sum(len(x) for x in line) + len(w) > max_chars:
            lines.append(" ".join(line))
            line = [w]
        else:
            line.append(w)
    if line:
        lines.append(" ".join(line))

    # Draw red title centered
    y = H // 3
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font_title)
        tw   = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, y), ln, fill=(180, 0, 0), font=font_title)
        y += 100

    # Draw channel name at bottom
    sub_text = config.CHANNEL_NAME
    bbox = draw.textbbox((0, 0), sub_text, font=font_sub)
    sw   = bbox[2] - bbox[0]
    draw.text(((W - sw) // 2, H - 150), sub_text, fill=(200, 200, 200), font=font_sub)

    img.save(str(out_path))


def _make_end_card(out_path: Path) -> None:
    """Create a 2-second black end card with follow CTA."""
    W, H = config.VIDEO_WIDTH, config.VIDEO_HEIGHT
    img  = Image.new("RGB", (W, H), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_path = config.FONTS_DIR / "horror.ttf"
    try:
        font = ImageFont.truetype(str(font_path), size=65)
    except Exception:
        font = ImageFont.load_default()

    lines = ["Follow for more", "horror stories..."]
    y     = H // 2 - 80
    for ln in lines:
        bbox = draw.textbbox((0, 0), ln, font=font)
        tw   = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, y), ln, fill=(180, 0, 0), font=font)
        y += 100

    img.save(str(out_path))


def _image_to_video(img_path: Path, duration: float, out_path: Path) -> None:
    """Convert a still PNG to a short video clip."""
    cmd = [
        FFMPEG, "-y",
        "-loop", "1",
        "-i", str(img_path),
        "-t", str(duration),
        "-vf", f"scale={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT}",
        "-r", str(config.VIDEO_FPS),
        "-pix_fmt", "yuv420p",
        str(out_path),
    ]
    subprocess.run(cmd, check=True, capture_output=True)


def _get_audio_duration(path: Path) -> float:
    """Return duration of an audio file in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(result.stdout.strip())


def _srt_shift(srt_path: Path, offset_ms: int, out_path: Path) -> None:
    """
    Shift all SRT timestamps by offset_ms milliseconds.
    Used to align captions with the title card.
    """
    import re

    def shift_time(match):
        def to_ms(h, m, s, ms):
            return int(h)*3_600_000 + int(m)*60_000 + int(s)*1_000 + int(ms)
        def from_ms(ms):
            ms = max(0, ms)
            h, ms = divmod(ms, 3_600_000)
            m, ms = divmod(ms, 60_000)
            s, ms = divmod(ms, 1_000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        start = to_ms(*match.group(1,2,3,4))
        end   = to_ms(*match.group(5,6,7,8))
        return f"{from_ms(start+offset_ms)} --> {from_ms(end+offset_ms)}"

    pattern = re.compile(
        r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)"
    )
    text = srt_path.read_text(encoding="utf-8")
    out_path.write_text(pattern.sub(shift_time, text), encoding="utf-8")


# ── main builder ─────────────────────────────────────────────

def build_video(
    story_id:   str,
    title:      str,
    audio_path: Path,
    sub_path:   Path,
    bg_video:   Path,
) -> Path:
    """
    Produces the final MP4 short. Returns path to finished video.
    """
    tmp = config.VIDEO_OUT_DIR / f"tmp_{story_id}"
    tmp.mkdir(exist_ok=True)

    title_img  = tmp / "title.png"
    end_img    = tmp / "end.png"
    title_clip = tmp / "title.mp4"
    end_clip   = tmp / "end.mp4"
    shifted_sub= tmp / "shifted.srt"
    concat_txt = tmp / "concat.txt"
    final_raw  = tmp / "raw.mp4"
    final_out  = config.VIDEO_OUT_DIR / f"{story_id}.mp4"

    TITLE_DUR = 2.0
    END_DUR   = 2.0

    voice_dur  = _get_audio_duration(audio_path)
    target_body = config.TARGET_DURATION - TITLE_DUR - END_DUR   # 26 sec
    body_dur    = max(voice_dur + 0.5, target_body)

    print("[builder] Creating title card...")
    _make_title_card(title, title_img)
    _image_to_video(title_img, TITLE_DUR, title_clip)

    print("[builder] Creating end card...")
    _make_end_card(end_img)
    _image_to_video(end_img, END_DUR, end_clip)

    # ── Prepare background video (loop/trim to body_dur) ──
    print("[builder] Preparing background video...")
    bg_trimmed = tmp / "bg_trimmed.mp4"

    # Get actual background video duration to decide whether to loop
    bg_dur = _get_audio_duration(bg_video)
    loop_flag = ["-stream_loop", "-1"] if bg_dur < body_dur else []

    cmd = [
        FFMPEG, "-y",
        *loop_flag,
        "-i", str(bg_video),
        "-t", str(body_dur),
        "-vf", (
            f"scale={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT}"
            f":force_original_aspect_ratio=fill,"
            f"crop={config.VIDEO_WIDTH}:{config.VIDEO_HEIGHT}"
        ),
        "-r", str(config.VIDEO_FPS),
        "-an",
        "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-crf", "23",
        str(bg_trimmed),
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        # Retry without scale/crop (video may already be correct size)
        cmd2 = [
            FFMPEG, "-y",
            *loop_flag,
            "-i", str(bg_video),
            "-t", str(body_dur),
            "-r", str(config.VIDEO_FPS),
            "-an",
            "-pix_fmt", "yuv420p",
            "-c:v", "libx264", "-crf", "23",
            str(bg_trimmed),
        ]
        subprocess.run(cmd2, capture_output=True, check=True)

    # ── Mix voiceover + background music ──────────────────
    print("[builder] Mixing audio...")
    mixed_audio = tmp / "mixed.mp3"
    music_files = list((config.MUSIC_DIR).glob("*.mp3")) + list((config.MUSIC_DIR).glob("*.wav"))

    if music_files:
        music = random.choice(music_files)
        cmd = [
            FFMPEG, "-y",
            "-i", str(audio_path),
            "-stream_loop", "-1", "-i", str(music),
            "-filter_complex",
            f"[0:a]volume=1.0[voice];[1:a]volume=0.20,atrim=0:{body_dur}[bg];[voice][bg]amix=inputs=2:duration=first[out]",
            "-map", "[out]",
            "-t", str(body_dur),
            str(mixed_audio),
        ]
    else:
        # No background music — just use voiceover
        mixed_audio = audio_path

    if music_files:
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode != 0:
            print("[builder] Music mix failed, using voice only.")
            mixed_audio = audio_path

    # ── Shift subtitles to account for title card ─────────
    print("[builder] Shifting subtitle timings...")
    _srt_shift(sub_path, int(TITLE_DUR * 1000), shifted_sub)

    # ── Combine bg video + voiceover → body clip ──────────
    print("[builder] Combining video + audio...")
    body_clip = tmp / "body.mp4"
    cmd = [
        FFMPEG, "-y",
        "-i", str(bg_trimmed),
        "-i", str(mixed_audio),
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        str(body_clip),
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        print("[builder] Combine error:", r.stderr[-300:])
        raise RuntimeError("Failed to combine video+audio")

    # ── Concatenate title + body + end ────────────────────
    print("[builder] Concatenating clips...")
    # Use forward slashes inside concat file — FFmpeg requires it
    concat_txt.write_text(
        f"file '{str(title_clip).replace(chr(92), '/')}'\n"
        f"file '{str(body_clip).replace(chr(92), '/')}'\n"
        f"file '{str(end_clip).replace(chr(92), '/')}'\n",
        encoding="utf-8",
    )
    cmd = [
        FFMPEG, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_txt),
        "-c", "copy",
        str(final_raw),
    ]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        print("[builder] Concat error:", r.stderr[-300:])
        raise RuntimeError("Failed to concatenate clips")

    # ── Burn in subtitles ────────────────────────────────
    print("[builder] Burning in captions...")
    # Force-style: white bold text, black outline, bottom-center
    sub_style = (
        "FontName=Arial,"
        f"FontSize={config.CAPTION_FONT_SIZE},"
        "PrimaryColour=&H00FFFFFF,"      # white
        "OutlineColour=&H00000000,"      # black outline
        f"Outline={config.CAPTION_OUTLINE_W},"
        "Bold=1,"
        "Alignment=2,"                   # bottom-center
        "MarginV=80"
    )
    # FFmpeg subtitle filter on Windows: forward slashes + single-backslash before colon
    # C:\Users\foo\bar.srt  ->  C\:/Users/foo/bar.srt
    sub_escaped = str(shifted_sub).replace("\\", "/").replace(":", "\\:")
    cmd = [
        FFMPEG, "-y",
        "-i", str(final_raw),
        "-vf", f"subtitles='{sub_escaped}':force_style='{sub_style}'",
        "-c:a", "copy",
        str(final_out),
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        # Subtitle burn-in failed — copy without captions rather than crash
        print("[builder] Subtitle burn-in failed, saving without captions.")
        import shutil as sh2
        sh2.copy2(str(final_raw), str(final_out))

    # Clean up temp files
    import shutil as sh
    sh.rmtree(tmp, ignore_errors=True)

    print(f"[builder] Final video -> {final_out}")
    return final_out
