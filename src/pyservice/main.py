# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "pillow>=13.0.0",
# ]
# ///

import argparse
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.parse import quote

from PIL import Image

ASSETS_DIR = Path(__file__).resolve().parents[2] / "static" / "assets"
INFO_URL = "https://api.getslowly.com/slowly"
INFO_FILEPATH = ASSETS_DIR / "slowly.json"
IMAGE_BASE_URL = "https://static.slowly.app/stamp"


def set_github_output(name: str, value: bool) -> None:
    output_file = os.getenv("GITHUB_OUTPUT")
    if not output_file:
        return
    with open(output_file, "a", encoding="utf-8") as f:
        f.write(f"{name}={str(value).lower()}\n")


def fetch_stamps_metadata() -> dict[str, Any]:
    """Fetches the main JSON payload of stamps."""
    req = urllib.request.Request(INFO_URL, headers={"User-Agent": "curl/8.18.0"})
    with urllib.request.urlopen(req) as response:
        return json.load(response)


def download_and_convert_stamp(url: str, dest_path: Path) -> None:
    """Downloads a PNG stamp, resizes it, and saves it as WebP."""
    with urllib.request.urlopen(url) as response, Image.open(response) as img:
        img.resize(
            size=(180, 180),
            resample=Image.Resampling.LANCZOS,
            reducing_gap=3.0,
        ).save(dest_path, format="webp", quality=100)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fetch and convert Slowly stamp assets."
    )
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Delete existing assets before downloading.",
        default=False,
    )
    args = parser.parse_args()

    if args.cleanup and ASSETS_DIR.exists():
        shutil.rmtree(ASSETS_DIR)
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        stamps_data = fetch_stamps_metadata()
    except (URLError, json.JSONDecodeError) as e:
        sys.exit(f"Error while fetching or parsing JSON data: {e}")

    did_anything_change = False

    for stamp_info in stamps_data.get("items", []):
        stamp_slug = stamp_info.get("slug", "").strip()
        if not stamp_slug:
            continue

        stamp_file_path = ASSETS_DIR / f"{stamp_slug}.webp"
        if stamp_file_path.exists():
            continue

        did_anything_change = True
        image_url = f"{IMAGE_BASE_URL}/{quote(stamp_slug)}.png"

        try:
            download_and_convert_stamp(image_url, stamp_file_path)
        except (URLError, OSError) as e:
            sys.exit(f"Error processing image for '{stamp_slug}': {e}")

    if did_anything_change:
        INFO_FILEPATH.write_text(
            json.dumps(stamps_data, indent=2),
            encoding="utf-8",
        )

    print(f"Script completed successfully. Changes detected: {did_anything_change}")
    set_github_output("changed", did_anything_change)


if __name__ == "__main__":
    main()
