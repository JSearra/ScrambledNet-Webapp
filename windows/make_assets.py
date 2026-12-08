"""Generate the Windows package images and the app icon from the game logo.

Usage: python make_assets.py LOGO_PNG ASSETS_DIR ICO_PATH

ICO_PATH also gets a .png copy of the logo next to it.

The logo has a transparent background, so the same picture works on every
tile colour and as an unplated taskbar icon.
"""
import sys
from pathlib import Path

from PIL import Image

SCALES = {100: 1.0, 125: 1.25, 150: 1.5, 200: 2.0, 400: 4.0}

# name: (base width, base height, share of the height the logo fills)
SCALED = {
    "Square44x44Logo": (44, 44, 1.0),
    "StoreLogo": (50, 50, 1.0),
    "Square150x150Logo": (150, 150, 0.66),
    "Wide310x150Logo": (310, 150, 0.66),
    "SplashScreen": (620, 300, 0.5),
}

# Sizes Windows picks directly for the taskbar, Start and File Explorer.
TARGET_SIZES = (16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 256)


def canvas(logo: Image.Image, width: int, height: int, share: float) -> Image.Image:
    side = max(1, round(min(width, height) * share))
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    icon = logo.resize((side, side), Image.LANCZOS)
    out.alpha_composite(icon, ((width - side) // 2, (height - side) // 2))
    return out


def main() -> None:
    logo_path, assets_dir, ico_path = (Path(a) for a in sys.argv[1:4])
    logo = Image.open(logo_path).convert("RGBA")
    assets_dir.mkdir(parents=True, exist_ok=True)

    for name, (w, h, share) in SCALED.items():
        for scale, factor in SCALES.items():
            img = canvas(logo, round(w * factor), round(h * factor), share)
            img.save(assets_dir / f"{name}.scale-{scale}.png")

    for size in TARGET_SIZES:
        img = canvas(logo, size, size, 1.0)
        img.save(assets_dir / f"Square44x44Logo.targetsize-{size}.png")
        img.save(assets_dir / f"Square44x44Logo.targetsize-{size}_altform-unplated.png")
        img.save(assets_dir / f"Square44x44Logo.targetsize-{size}_altform-lightunplated.png")

    ico_path.parent.mkdir(parents=True, exist_ok=True)
    logo.save(ico_path, sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    # Tauri uses the PNG for the window icon on macOS and Linux builds.
    logo.save(ico_path.with_suffix(".png"))


if __name__ == "__main__":
    main()
