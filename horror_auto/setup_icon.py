"""
Creates a horror-themed icon and a clickable Windows shortcut.
Run this once: python setup_icon.py
"""
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).parent
ICON_PATH = BASE / "horror_icon.ico"
LNK_PATH  = BASE / "Make Horror Video.lnk"


def make_icon():
    """Draw a blood-red horror icon and save as .ico"""
    SIZE = 256
    img  = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)

    # Dark red background circle (moon)
    draw.ellipse([10, 10, 246, 246], fill=(30, 0, 0), outline=(140, 0, 0), width=4)

    # Glowing red inner circle
    draw.ellipse([30, 30, 226, 226], fill=(20, 0, 0))

    # Skull-like eyes (two red ovals)
    draw.ellipse([72, 90, 112, 130],  fill=(180, 0, 0))
    draw.ellipse([144, 90, 184, 130], fill=(180, 0, 0))

    # Skull nose triangle
    draw.polygon([(128, 130), (112, 162), (144, 162)], fill=(100, 0, 0))

    # Skull teeth (bottom row of rectangles)
    tooth_y = 168
    for i in range(5):
        x = 82 + i * 19
        draw.rectangle([x, tooth_y, x + 12, tooth_y + 22], fill=(180, 0, 0))

    # Blood drips from top
    for x_pos, drip_len in [(90, 18), (128, 28), (166, 14)]:
        draw.line([(x_pos, 10), (x_pos, 10 + drip_len)], fill=(180, 0, 0), width=5)
        draw.ellipse([x_pos - 4, 10 + drip_len, x_pos + 4, 10 + drip_len + 9], fill=(180, 0, 0))

    # Outer red glow ring
    draw.ellipse([4, 4, 252, 252], outline=(100, 0, 0), width=2)

    # Save as multi-size .ico
    sizes = [16, 32, 48, 64, 128, 256]
    frames = [img.resize((s, s), Image.LANCZOS) for s in sizes]
    frames[0].save(
        str(ICON_PATH),
        format="ICO",
        sizes=[(s, s) for s in sizes],
        append_images=frames[1:],
    )
    print(f"[setup] Icon saved -> {ICON_PATH}")


def make_shortcut():
    """Create a Windows .lnk shortcut with the horror icon."""
    ps_script = f"""
$WshShell   = New-Object -comObject WScript.Shell
$Shortcut   = $WshShell.CreateShortcut("{LNK_PATH}")
$Shortcut.TargetPath       = "cmd.exe"
$Shortcut.Arguments        = '/k "cd /d {BASE} && python test_video.py & pause"'
$Shortcut.WorkingDirectory = "{BASE}"
$Shortcut.IconLocation     = "{ICON_PATH}"
$Shortcut.WindowStyle      = 1
$Shortcut.Description      = "Generate one horror short video"
$Shortcut.Save()
Write-Host "Shortcut created."
"""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        print(f"[setup] Shortcut created -> {LNK_PATH}")
    else:
        print(f"[setup] Shortcut error: {result.stderr.strip()}")


if __name__ == "__main__":
    print("\n=== Horror Auto Icon Setup ===\n")
    make_icon()
    make_shortcut()
    print("\nDone! You'll see 'Make Horror Video' icon in the folder.")
    print("Double-click it to generate a horror short.\n")
