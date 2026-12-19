"""Sync staged 'Video Generated' MP4s to the GitHub 'staged-reels' release for GitHub Actions."""

import json
import os
import shutil
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.config import RESULT_VIDEOS_DIR, load_all_items

RELEASE_TAG = "staged-reels"


def main() -> None:
    if not shutil.which("gh"):
        raise RuntimeError("GitHub CLI ('gh') not found on PATH.")

    # Ensure release exists
    check = subprocess.run(["gh", "release", "view", RELEASE_TAG, "--json", "assets"], capture_output=True, text=True)
    if check.returncode != 0:
        subprocess.run(
            [
                "gh",
                "release",
                "create",
                RELEASE_TAG,
                "--title",
                "Staged Save Soil Reels (9:16)",
                "--notes",
                "Auto-synced 9:16 MP4 assets for daily GitHub Actions Instagram publishing.",
            ],
            check=True,
        )
        existing_assets = set()
    else:
        data = json.loads(check.stdout or "{}")
        existing_assets = {a["name"] for a in data.get("assets", [])}

    to_upload = []
    for item in load_all_items():
        if isinstance(item["day"], int) and item.get("status") == "Video Generated":
            fname = f"day_{item['day']}.mp4"
            fpath = os.path.join(RESULT_VIDEOS_DIR, fname)
            if os.path.exists(fpath) and fname not in existing_assets:
                to_upload.append(fpath)

    if not to_upload:
        print(f"[Sync] All staged 'Video Generated' MP4s are already on release '{RELEASE_TAG}'.")
        return

    print(f"[Sync] Uploading {len(to_upload)} reel(s) to GitHub release '{RELEASE_TAG}'...")
    # Upload in batches of 15 to avoid long command lines
    for i in range(0, len(to_upload), 15):
        batch = to_upload[i : i + 15]
        subprocess.run(["gh", "release", "upload", RELEASE_TAG, *batch, "--clobber"], check=True)
    print(f"[Sync] Uploaded {len(to_upload)} reel(s) cleanly.")


if __name__ == "__main__":
    main()
