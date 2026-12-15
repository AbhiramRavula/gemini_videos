"""Shared configuration, .env loader, and status-sync helpers for Save Soil Reel automation."""

import csv
import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
RAW_VIDEO_DIR = os.path.join(OUTPUTS_DIR, "raw")
READY_DIR = os.path.join(OUTPUTS_DIR, "ready_to_post")
RESULT_VIDEOS_DIR = os.path.join(BASE_DIR, "result_videos")
FINGERPRINTS_PATH = os.path.join(RESULT_VIDEOS_DIR, "video_fingerprints.json")
PUBLISHED_LOG_PATH = os.path.join(OUTPUTS_DIR, "published_log.json")
CONTENT_CSV_PATH = os.path.join(BASE_DIR, "Save_Soil_Reel_Content_Plan.csv")

CSV_HEADERS = [
    "Day",
    "Prompt",
    "Caption",
    "Theme / Concept",
    "Phase / Batch",
    "Sarcastic Comic Hook / Uplifting Twist",
    "Visual Style / Format",
    "Tone / Angle",
    "Core Save Soil Pillar",
    "Region / Context",
    "On-Screen Text Overlay",
    "Key Stat / Fact",
    "Hashtags",
    "Production Status",
    "Notes",
]


def load_dotenv(env_path: str | None = None) -> dict[str, str]:
    """Load key=value pairs from .env without requiring python-dotenv."""
    path = env_path or os.path.join(BASE_DIR, ".env")
    loaded: dict[str, str] = {}
    if not os.path.exists(path):
        return loaded
    with open(path, encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            loaded[key] = val
            if key and key not in os.environ:
                os.environ[key] = val
    return loaded


def get_settings() -> dict:
    load_dotenv()
    use_enterprise_raw = os.environ.get(
        "GOOGLE_GENAI_USE_ENTERPRISE",
        os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "true"),
    ).strip().lower()
    return {
        "gemini_api_key": os.environ.get("GEMINI_API_KEY", "").strip(),
        "use_enterprise": use_enterprise_raw in {"1", "true", "yes"},
        "gcp_project": os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip(),
        "gcp_location": os.environ.get("GOOGLE_CLOUD_LOCATION", "").strip(),
        "google_app_creds": os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip(),
        "veo_model": os.environ.get("VEO_MODEL", "veo-3.0-generate-001").strip(),
        "aspect_ratio": os.environ.get("VEO_ASPECT_RATIO", "9:16").strip(),
        "resolution": os.environ.get("VEO_RESOLUTION", "1080p").strip(),
        "duration_seconds": int(os.environ.get("VEO_DURATION_SECONDS", "8")),
        "generate_audio": os.environ.get("VEO_GENERATE_AUDIO", "true").strip().lower() in {"1", "true", "yes"},
        "poll_seconds": int(os.environ.get("VEO_POLL_SECONDS", "10")),
        "ig_user_id": os.environ.get("IG_USER_ID", "").strip(),
        "ig_access_token": os.environ.get("IG_ACCESS_TOKEN", "").strip(),
        "ig_media_base_url": os.environ.get("IG_MEDIA_BASE_URL", "").strip().rstrip("/"),
        "ig_graph_api_version": os.environ.get("IG_GRAPH_API_VERSION", "v21.0").strip(),
    }


def parse_day_selection(expr: str) -> list[int]:
    """Parse expressions like '201', '201-205', or '201,203,205-207' into sorted unique ints."""
    days: set[int] = set()
    for part in expr.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            start_s, end_s = token.split("-", 1)
            start, end = int(start_s.strip()), int(end_s.strip())
            if end < start:
                raise ValueError(f"Invalid range '{token}'")
            days.update(range(start, end + 1))
        else:
            days.add(int(token))
    return sorted(days)


def _parse_day_value(raw_day: str) -> int | str:
    s = (raw_day or "").strip()
    return int(s) if s.isdigit() else s


def load_all_items() -> list[dict]:
    """Load all calendar entries from Save_Soil_Reel_Content_Plan.csv (single source of truth)."""
    if not os.path.exists(CONTENT_CSV_PATH):
        raise FileNotFoundError(f"Content plan CSV not found: {CONTENT_CSV_PATH}")

    items: list[dict] = []
    with open(CONTENT_CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_day = (row.get("Day") or "").strip()
            if not raw_day:
                continue
            overlay = (row.get("On-Screen Text Overlay") or "").strip()
            item = {
                "day": _parse_day_value(raw_day),
                "prompt": row.get("Prompt") or "",
                "caption": row.get("Caption") or "",
                "theme": row.get("Theme / Concept") or "",
                "phase": row.get("Phase / Batch") or "",
                "hook": row.get("Sarcastic Comic Hook / Uplifting Twist") or "",
                "style": row.get("Visual Style / Format") or "",
                "tone": row.get("Tone / Angle") or "",
                "pillar": row.get("Core Save Soil Pillar") or "",
                "region": row.get("Region / Context") or "",
                "stat": row.get("Key Stat / Fact") or "—",
                "hashtags": row.get("Hashtags") or "—",
                "status": (row.get("Production Status") or "Not Started").strip(),
                "notes": row.get("Notes") or "—",
            }
            if overlay and overlay != "—":
                item["text_overlay_override"] = overlay
            items.append(item)
    return items


def update_entry_status(day: int, new_status: str, rebuild_exports: bool = True) -> bool:
    """Update 'Production Status' for an integer day in Save_Soil_Reel_Content_Plan.csv and rebuild .xlsx/.md."""
    if not os.path.exists(CONTENT_CSV_PATH):
        raise FileNotFoundError(f"Content plan CSV not found: {CONTENT_CSV_PATH}")

    with open(CONTENT_CSV_PATH, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or CSV_HEADERS
        rows = list(reader)

    updated = False
    target = str(day)
    for row in rows:
        if (row.get("Day") or "").strip() == target:
            row["Production Status"] = new_status
            updated = True
            break

    if updated:
        tmp_csv = CONTENT_CSV_PATH + ".tmp"
        with open(tmp_csv, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(tmp_csv, CONTENT_CSV_PATH)

    if updated and rebuild_exports:
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "build_excel.py")], check=True)
    return updated
