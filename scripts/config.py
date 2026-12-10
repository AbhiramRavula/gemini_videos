"""Shared configuration, .env loader, and status-sync helpers for Save Soil Reel automation."""

import ast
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


def load_all_items() -> list[dict]:
    from part1 import DAYS_1_60
    from part2 import DAYS_61_125
    from part3 import DAYS_126_END
    from part4 import DAYS_201_220

    return DAYS_1_60 + DAYS_61_125 + DAYS_126_END + DAYS_201_220


def update_entry_status(day: int, new_status: str, rebuild_exports: bool = True) -> bool:
    """Update the 'status' field for an integer day across part1.py..part4.py and rebuild tables."""
    part_files = ["part4.py", "part3.py", "part2.py", "part1.py"]
    updated = False
    day_pattern = re.compile(rf'^        "day":\s*{day},\s*$')
    status_pattern = re.compile(r'^(        "status":\s*)"[^"]*"(,\s*)$')

    for fn in part_files:
        path = os.path.join(BASE_DIR, fn)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()

        in_target_dict = False
        replaced_here = False
        new_lines = []
        for line in lines:
            if re.match(r"^    \{\s*$", line):
                in_target_dict = False
            elif day_pattern.match(line):
                in_target_dict = True
            elif in_target_dict and status_pattern.match(line):
                line = status_pattern.sub(rf'\g<1>"{new_status}"\g<2>', line)
                replaced_here = True
                in_target_dict = False
            elif in_target_dict and re.match(r"^    \},\s*$", line):
                new_lines.append(f'        "status": "{new_status}",\n')
                replaced_here = True
                in_target_dict = False
            new_lines.append(line)

        if replaced_here:
            candidate = "".join(new_lines)
            ast.parse(candidate)
            with open(path, "w", encoding="utf-8") as f:
                f.write(candidate)
            updated = True
            break

    if updated and rebuild_exports:
        subprocess.run([sys.executable, os.path.join(BASE_DIR, "build_excel.py")], check=True)
    return updated
