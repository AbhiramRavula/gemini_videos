"""Automated 9:16 Save Soil Cartoon Reel Generator (Google GenAI Veo + ffmpeg safe-zone overlay)."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from build_excel import extract_hashtags, extract_text_overlay
from scripts.config import (
    FINGERPRINTS_PATH,
    RAW_VIDEO_DIR,
    READY_DIR,
    RESULT_VIDEOS_DIR,
    get_settings,
    load_all_items,
    parse_day_selection,
    update_entry_status,
)

DEFAULT_NEGATIVE_PROMPT = (
    "blurry text, garbled letters, illegible words, watermarks, logos, "
    "static frozen image, low resolution, cropped portrait, horizontal letterboxing"
)


def strip_text_overlay_directive(prompt: str) -> str:
    """Remove trailing Text overlay directive so Veo doesn't render garbled text inside frames."""
    cleaned = re.sub(r'\s*Text overlay\s*:\s*"[^"]*"\s*$', "", prompt, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*Text overlay\s*:\s*.+$", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def parse_platform_copies(item: dict) -> dict[str, str]:
    notes = item.get("notes", "") or ""
    yt_match = re.search(r"YT Title:\s*([^|]+)", notes)
    x_match = re.search(r"X Post:\s*(.+)$", notes)

    yt_title = yt_match.group(1).strip() if yt_match else f"{item['theme']} #Shorts"
    x_post = x_match.group(1).strip() if x_match else item["caption"][:275]

    return {
        "instagram": item["caption"],
        "youtube_shorts": f"{yt_title}\n\n{item['caption']}",
        "x": x_post,
    }


def _find_fontfile() -> str:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return ""


def _escape_ffmpeg_filter_path(path: str) -> str:
    # Escape backslashes/drive colon for ffmpeg filter option values on Windows
    fwd = os.path.abspath(path).replace("\\", "/")
    return fwd.replace(":", "\\:")


def create_synthetic_test_clip(raw_path: str, duration: int = 4) -> None:
    """Generate a synthetic 1080x1920 9:16 animated clip with audio via ffmpeg for offline dry-run checks."""
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"testsrc2=size=1080x1920:rate=30:duration={duration}",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency=440:duration={duration}",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-shortest",
        raw_path,
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Synthetic test clip failed ({res.returncode}):\n{res.stderr}")


def list_ai_studio_models(api_key: str) -> list[dict]:
    """Return all models visible to this Google AI Studio API key."""
    import requests

    models: list[dict] = []
    page_token = ""
    while True:
        params = {"pageSize": 100}
        if page_token:
            params["pageToken"] = page_token
        res = requests.get(
            "https://generativelanguage.googleapis.com/v1beta/models",
            headers={"x-goog-api-key": api_key},
            params=params,
            timeout=30,
        )
        if not res.ok:
            raise RuntimeError(f"ListModels failed ({res.status_code}): {res.text}")
        data = res.json()
        models.extend(data.get("models", []))
        page_token = data.get("nextPageToken", "")
        if not page_token:
            break
    return models


def _pick_available_veo_model(api_key: str) -> tuple[str | None, list[str]]:
    all_models = list_ai_studio_models(api_key)
    video_models = [
        m.get("name", "").removeprefix("models/")
        for m in all_models
        if "predictLongRunning" in m.get("supportedGenerationMethods", [])
        or "veo" in m.get("name", "").lower()
    ]
    preferred_order = [
        "veo-3.1-generate-preview",
        "veo-3.1-fast-generate-preview",
        "veo-3.0-generate-preview",
        "veo-3.0-fast-generate-001",
        "veo-3.0-generate-001",
        "veo-2.0-generate-001",
    ]
    for candidate in preferred_order:
        if candidate in video_models:
            return candidate, video_models
    return (video_models[0] if video_models else None), video_models


def _generate_veo_via_ai_studio_rest(prompt_for_veo: str, raw_path: str, settings: dict) -> None:
    """Call Gemini Developer API Veo REST endpoint using a Google AI Studio API key."""
    import requests

    api_key = settings["gemini_api_key"]
    model = settings["veo_model"]
    headers = {"x-goog-api-key": api_key, "Content-Type": "application/json"}
    payload = {
        "instances": [{"prompt": prompt_for_veo}],
        "parameters": {
            "sampleCount": 1,
            "aspectRatio": settings["aspect_ratio"],
            "resolution": settings["resolution"],
            "durationSeconds": settings["duration_seconds"],
            "negativePrompt": DEFAULT_NEGATIVE_PROMPT,
        },
    }

    def _submit(target_model: str):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:predictLongRunning"
        print(
            f"  [Veo AI Studio] Submitting generation ({target_model}, "
            f"{settings['aspect_ratio']}, {settings['resolution']})..."
        )
        return requests.post(url, headers=headers, json=payload, timeout=60)

    res = _submit(model)
    if res.status_code == 404:
        print(f"  [Veo AI Studio] Model '{model}' returned 404; discovering available video models...")
        fallback, available = _pick_available_veo_model(api_key)
        if fallback and fallback != model:
            print(f"  [Veo AI Studio] Found available video model '{fallback}' (all video models: {available}). Retrying...")
            model = fallback
            # Veo 2.0 does not support 1080p or durationSeconds=8 in some tiers; keep clean defaults if needed
            if model.startswith("veo-2.0"):
                payload["parameters"].pop("resolution", None)
            res = _submit(model)
        else:
            raise RuntimeError(
                f"Configured model '{model}' not found, and no Veo/predictLongRunning models were returned by ListModels "
                f"for this API key (available video models: {available}).\n"
                "Check that your API key belongs to a billing-enabled Google Cloud project with Gemini API / Veo enabled."
            )

    if not res.ok:
        raise RuntimeError(f"Veo AI Studio API error ({res.status_code}): {res.text}")

    op_name = res.json()["name"]
    poll_url = f"https://generativelanguage.googleapis.com/v1beta/{op_name}"
    while True:
        time.sleep(settings["poll_seconds"])
        poll = requests.get(poll_url, headers={"x-goog-api-key": api_key}, timeout=60)
        if not poll.ok:
            raise RuntimeError(f"Veo polling error ({poll.status_code}): {poll.text}")
        op = poll.json()
        if op.get("done"):
            break
        print("  [Veo AI Studio] Waiting for render completion...")

    if op.get("error"):
        raise RuntimeError(f"Veo AI Studio generation failed: {op['error']}")

    samples = (
        op.get("response", {})
        .get("generateVideoResponse", {})
        .get("generatedSamples", [])
    )
    if not samples or not samples[0].get("video", {}).get("uri"):
        raise RuntimeError(f"Veo AI Studio returned no video URI: {op}")

    video_uri = samples[0]["video"]["uri"]
    dl = requests.get(video_uri, headers={"x-goog-api-key": api_key}, timeout=180, allow_redirects=True)
    dl.raise_for_status()
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "wb") as f:
        f.write(dl.content)
    print(f"  [Veo AI Studio] Saved raw video -> {raw_path}")


def generate_veo_video(prompt_for_veo: str, raw_path: str, settings: dict) -> None:
    """Call Google Veo (Vertex AI via google-genai, or AI Studio REST for AIza... keys)."""
    api_key = settings["gemini_api_key"]
    project = settings["gcp_project"]
    location = settings["gcp_location"]

    # Path 1: Full Google Cloud / Vertex AI Project + Location (required by Vertex PredictLongRunning)
    if project and location:
        from google import genai
        from google.genai import types

        client = genai.Client(vertexai=True, project=project, location=location)
        config = types.GenerateVideosConfig(
            aspect_ratio=settings["aspect_ratio"],
            resolution=settings["resolution"],
            duration_seconds=settings["duration_seconds"],
            generate_audio=settings["generate_audio"],
            negative_prompt=DEFAULT_NEGATIVE_PROMPT,
        )

        print(
            f"  [Veo Vertex] Submitting generation ({settings['veo_model']}, "
            f"{settings['aspect_ratio']}, {settings['resolution']}, project={project}, location={location})..."
        )
        operation = client.models.generate_videos(
            model=settings["veo_model"],
            source=types.GenerateVideosSource(prompt=prompt_for_veo),
            config=config,
        )

        while not operation.done:
            time.sleep(settings["poll_seconds"])
            operation = client.operations.get(operation)
            print("  [Veo Vertex] Waiting for render completion...")

        if operation.error:
            raise RuntimeError(f"Veo generation failed: {operation.error}")

        resp = operation.result or operation.response
        if not resp or not resp.generated_videos:
            reasons = getattr(resp, "rai_media_filtered_reasons", None)
            raise RuntimeError(f"Veo returned no videos (RAI filtered reasons: {reasons})")

        video_obj = resp.generated_videos[0].video
        os.makedirs(os.path.dirname(raw_path), exist_ok=True)
        if video_obj and getattr(video_obj, "video_bytes", None):
            with open(raw_path, "wb") as f:
                f.write(video_obj.video_bytes)
        elif video_obj and getattr(video_obj, "uri", None) and video_obj.uri.startswith("https://"):
            import requests

            dl = requests.get(video_obj.uri, timeout=180)
            dl.raise_for_status()
            with open(raw_path, "wb") as f:
                f.write(dl.content)
        else:
            uri_info = getattr(video_obj, "uri", None)
            raise RuntimeError(
                f"Veo completed without inline video_bytes (uri={uri_info}). "
                "Ensure output_gcs_uri is unset so bytes return inline."
            )
        print(f"  [Veo Vertex] Saved raw video -> {raw_path}")
        return

    # Path 2: Google AI Studio / Gemini Developer API key (AIza... or newer AQ.... keys)
    if api_key and api_key not in {"your_gemini_api_key_here", "your_aiza_api_key_here"}:
        _generate_veo_via_ai_studio_rest(prompt_for_veo, raw_path, settings)
        return

    raise RuntimeError(
        "Missing valid credentials. Set GEMINI_API_KEY (from Google AI Studio) "
        "or GOOGLE_CLOUD_PROJECT + GOOGLE_CLOUD_LOCATION + GOOGLE_APPLICATION_CREDENTIALS in .env."
    )


def postprocess_with_ffmpeg(raw_path: str, final_path: str, overlay_text: str, add_overlay: bool = True) -> None:
    """Normalize to 1080x1920 H.264/AAC MP4 and burn clean wrapped caption inside IG/Shorts safe zone."""
    os.makedirs(os.path.dirname(final_path), exist_ok=True)

    # Normalize scale/crop to exact 1080x1920 (9:16)
    vf_steps = ["scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"]

    overlay_txt_file = None
    if add_overlay and overlay_text and overlay_text != "—":
        wrapped = "\n".join(textwrap.wrap(overlay_text, width=32))
        overlay_txt_file = os.path.join(os.path.dirname(final_path), "_overlay_text.txt")
        with open(overlay_txt_file, "w", encoding="utf-8") as f:
            f.write(wrapped)

        fontfile = _find_fontfile()
        font_opt = f"fontfile='{_escape_ffmpeg_filter_path(fontfile)}':" if fontfile else ""
        txt_opt = f"textfile='{_escape_ffmpeg_filter_path(overlay_txt_file)}'"
        draw = (
            f"drawtext=expansion=none:{font_opt}{txt_opt}:"
            "fontcolor=white:fontsize=42:line_spacing=10:"
            "x=(w-text_w)/2:y=170:"
            "box=1:boxcolor=black@0.72:boxborderw=22"
        )
        vf_steps.append(draw)

    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        raw_path,
        "-vf",
        ",".join(vf_steps),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        final_path,
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg postprocess failed ({res.returncode}):\n{res.stderr}")
    if overlay_txt_file and os.path.exists(overlay_txt_file):
        os.remove(overlay_txt_file)


def _probe_stream_info(video_path: str) -> tuple[bool, float]:
    """Return (has_audio, duration_seconds) for a video file using ffprobe."""
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type",
            "-show_entries", "format=duration",
            "-of", "json", video_path,
        ],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(res.stdout)
    has_audio = any(s.get("codec_type") == "audio" for s in info.get("streams", []))
    duration = float(info.get("format", {}).get("duration") or 10.0)
    return has_audio, duration


def stitch_videos_with_ffmpeg(src_paths: list[str], out_path: str) -> None:
    """Concatenate multiple 9:16 clips into a single uniform H.264/AAC MP4."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    cmd = ["ffmpeg", "-y"]
    filter_parts = []
    concat_inputs = []

    for idx, src in enumerate(src_paths):
        if not os.path.exists(src):
            raise FileNotFoundError(f"Source clip for stitching not found: {src}")
        has_audio, dur = _probe_stream_info(src)
        cmd.extend(["-i", src])
        filter_parts.append(
            f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,"
            f"crop=1080:1920,setsar=1,fps=30,format=yuv420p[v{idx}]"
        )
        if has_audio:
            filter_parts.append(
                f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{idx}]"
            )
        else:
            filter_parts.append(
                f"anullsrc=r=48000:cl=stereo:d={dur:.3f}[a{idx}]"
            )
        concat_inputs.append(f"[v{idx}][a{idx}]")

    filter_parts.append(f"{''.join(concat_inputs)}concat=n={len(src_paths)}:v=1:a=1[v][a]")
    cmd.extend([
        "-filter_complex", ";".join(filter_parts),
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        out_path,
    ])
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg stitch failed ({res.returncode}):\n{res.stderr}")


def stage_ready_bundle(
    item: dict,
    final_path: str,
    bundle_dir: str,
    overlay_text: str,
    veo_prompt: str,
    all_platforms: bool = False,
) -> None:
    os.makedirs(bundle_dir, exist_ok=True)
    copies = parse_platform_copies(item)

    with open(os.path.join(bundle_dir, "caption_instagram.txt"), "w", encoding="utf-8") as f:
        f.write(copies["instagram"])
    if all_platforms:
        with open(os.path.join(bundle_dir, "caption_youtube_shorts.txt"), "w", encoding="utf-8") as f:
            f.write(copies["youtube_shorts"])
        with open(os.path.join(bundle_dir, "caption_x.txt"), "w", encoding="utf-8") as f:
            f.write(copies["x"])

    meta = {
        "day": item["day"],
        "theme": item["theme"],
        "phase": item["phase"],
        "region": item["region"],
        "pillar": item["pillar"],
        "stat": item.get("stat", "—"),
        "overlay_text": overlay_text,
        "hashtags": extract_hashtags(item["caption"]),
        "veo_prompt_sanitized": veo_prompt,
        "video_file": os.path.abspath(final_path),
    }
    with open(os.path.join(bundle_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


def _sample_frame_luma_vectors(video_path: str, duration: float, fractions: tuple[float, ...] = (0.15, 0.4, 0.65, 0.85)) -> list[bytes]:
    """Sample 9x8 grayscale frames at relative timestamps for motion & perceptual dHash checks."""
    frames: list[bytes] = []
    for frac in fractions:
        ts = max(0.0, min(duration - 0.1, duration * frac))
        cmd = [
            "ffmpeg",
            "-ss",
            f"{ts:.2f}",
            "-i",
            video_path,
            "-frames:v",
            "1",
            "-vf",
            "scale=9:8,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
        res = subprocess.run(cmd, capture_output=True)
        if res.returncode == 0 and len(res.stdout) >= 72:
            frames.append(res.stdout[:72])
    return frames


def _dhash_64(gray_9x8: bytes) -> int:
    bits = 0
    for row in range(8):
        base = row * 9
        for col in range(8):
            if gray_9x8[base + col] > gray_9x8[base + col + 1]:
                bits |= 1 << (row * 8 + col)
    return bits


def check_video_quality(video_path: str, max_duration: float = 12.5) -> dict:
    """Verify file integrity, duration, dimensions, exposure, and non-static animation motion."""
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")
    size_bytes = os.path.getsize(video_path)
    if size_bytes < 50_000:
        raise ValueError(f"Video file too small ({size_bytes} bytes) — likely corrupt or truncated: {video_path}")

    probe_cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,duration",
        "-show_entries",
        "format=duration",
        "-of",
        "json",
        video_path,
    ]
    res = subprocess.run(probe_cmd, check=True, capture_output=True, text=True)
    info = json.loads(res.stdout)
    streams = info.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    if not v_streams:
        raise ValueError(f"No video stream found in {video_path}")

    vs = v_streams[0]
    width = int(vs.get("width") or 0)
    height = int(vs.get("height") or 0)
    duration = float(vs.get("duration") or info.get("format", {}).get("duration") or 0.0)

    if duration < 2.5:
        raise ValueError(f"Video duration too short ({duration:.2f}s < 2.5s): {video_path}")
    if duration > max_duration:
        raise ValueError(
            f"Video duration too long ({duration:.2f}s > {max_duration:.1f}s): {video_path} — "
            "likely extended/concatenated in a reused Gemini chat. Use a fresh New chat per video or trim the last 10s."
        )
    if width < 480 or height < 480:
        raise ValueError(f"Video resolution too low ({width}x{height}): {video_path}")

    frames = _sample_frame_luma_vectors(video_path, duration)
    if len(frames) < 2:
        raise ValueError(f"Could not decode multiple frames from {video_path}")

    mean_luma = sum(sum(f) / len(f) for f in frames) / len(frames)
    if mean_luma < 8.0 or mean_luma > 250.0:
        raise ValueError(f"Video appears nearly blank/solid (mean luma {mean_luma:.1f}): {video_path}")

    mad = sum(abs(a - b) for a, b in zip(frames[0], frames[-1])) / len(frames[0])
    if mad < 0.8:
        raise ValueError(f"Video appears frozen/static (frame diff MAD={mad:.2f}): {video_path}")

    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    mean_volume_db: float | None = None
    if not a_streams:
        print(f"  [WARN] No audio stream found in {video_path} — reel will be silent.")
    else:
        vol_res = subprocess.run(
            ["ffmpeg", "-i", video_path, "-af", "volumedetect", "-vn", "-f", "null", "-"],
            capture_output=True,
            text=True,
        )
        m_vol = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vol_res.stderr)
        if m_vol:
            mean_volume_db = float(m_vol.group(1))
            if mean_volume_db <= -65.0:
                print(f"  [WARN] Audio appears near-silent (mean_volume={mean_volume_db:.1f} dB) in {video_path}.")

    return {
        "width": width,
        "height": height,
        "duration": round(duration, 2),
        "size_bytes": size_bytes,
        "mean_luma": round(mean_luma, 1),
        "motion_mad": round(mad, 2),
        "mean_volume_db": mean_volume_db,
        "frames": frames,
    }


def generate_preview_strip(video_path: str, bundle_dir: str, duration: float = 8.0) -> str:
    """Create a 3-frame contact sheet (15%, 50%, 85%) in bundle_dir/preview.jpg for quick visual QA."""
    os.makedirs(bundle_dir, exist_ok=True)
    preview_path = os.path.join(bundle_dir, "preview.jpg")
    t1 = max(0.2, duration * 0.15)
    t2 = max(0.5, duration * 0.50)
    t3 = max(0.8, duration * 0.85)
    cmd = [
        "ffmpeg", "-y",
        "-ss", f"{t1:.2f}", "-i", video_path,
        "-ss", f"{t2:.2f}", "-i", video_path,
        "-ss", f"{t3:.2f}", "-i", video_path,
        "-filter_complex",
        "[0:v]scale=360:640[v0];[1:v]scale=360:640[v1];[2:v]scale=360:640[v2];[v0][v1][v2]hstack=inputs=3",
        "-frames:v", "1", "-q:v", "3", preview_path,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return preview_path


def _find_latest_gemini_download(max_age_minutes: int = 15) -> str:
    """Return the single most recently downloaded gemini_generated_video_*.mp4 from ~/Downloads."""
    downloads_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    if not os.path.isdir(downloads_dir):
        raise FileNotFoundError(f"Downloads directory not found: {downloads_dir}")
    cutoff = time.time() - max_age_minutes * 60
    candidates = [
        os.path.join(downloads_dir, f)
        for f in os.listdir(downloads_dir)
        if f.startswith("gemini_generated_video_") and f.endswith(".mp4")
    ]
    recent = [p for p in candidates if os.path.getmtime(p) >= cutoff]
    if not recent:
        raise FileNotFoundError(
            f"No recent gemini_generated_video_*.mp4 (within {max_age_minutes} min) found in {downloads_dir}."
        )
    return max(recent, key=os.path.getmtime)


def compute_video_fingerprint(video_path: str, frames: list[bytes] | None = None) -> dict:
    sha = hashlib.sha256()
    with open(video_path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha.update(chunk)
    if frames is None:
        frames = _sample_frame_luma_vectors(video_path, 4.0)
    dhashes = [f"{_dhash_64(fr):016x}" for fr in frames]
    return {"sha256": sha.hexdigest(), "dhashes": dhashes}


def check_duplicate_video(video_path: str, current_day: int, frames: list[bytes] | None = None) -> dict:
    """Compare video SHA-256 and perceptual frame dHashes against existing entries in result_videos/."""
    fp = compute_video_fingerprint(video_path, frames=frames)
    db: dict = {}
    if os.path.exists(FINGERPRINTS_PATH):
        with open(FINGERPRINTS_PATH, encoding="utf-8") as f:
            db = json.load(f)

    for day_key, prev in db.items():
        if str(day_key) == str(current_day):
            continue
        if prev.get("sha256") == fp["sha256"]:
            raise RuntimeError(f"DUPLICATE VIDEO DETECTED: Day {current_day} is byte-identical to Day {day_key}!")
        prev_hashes = prev.get("dhashes", [])
        if prev_hashes and len(prev_hashes) == len(fp["dhashes"]):
            sims = []
            for h1, h2 in zip(fp["dhashes"], prev_hashes):
                dist = (int(h1, 16) ^ int(h2, 16)).bit_count()
                sims.append(1.0 - dist / 64.0)
            avg_sim = sum(sims) / len(sims)
            if avg_sim >= 0.92:
                raise RuntimeError(
                    f"DUPLICATE VIDEO DETECTED: Day {current_day} matches Day {day_key} visually "
                    f"({avg_sim * 100:.1f}% frame similarity). Rejecting and requiring regeneration!"
                )
    return fp


def save_video_fingerprint(current_day: int, fp: dict, quality: dict, final_path: str) -> None:
    os.makedirs(RESULT_VIDEOS_DIR, exist_ok=True)
    db: dict = {}
    if os.path.exists(FINGERPRINTS_PATH):
        with open(FINGERPRINTS_PATH, encoding="utf-8") as f:
            db = json.load(f)
    db[str(current_day)] = {
        "sha256": fp["sha256"],
        "dhashes": fp["dhashes"],
        "duration": quality["duration"],
        "resolution": f"{quality['width']}x{quality['height']}",
        "motion_mad": quality["motion_mad"],
        "file": os.path.basename(final_path),
    }
    with open(FINGERPRINTS_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 9:16 Save Soil Cartoon Reels via Veo + ffmpeg.")
    parser.add_argument("--days", help="Day or range, e.g. '201', '201-205', '201,204'.")
    parser.add_argument("--from-raw", help="Path to a raw .mp4 (or directory of day_<N>.mp4) downloaded from Gemini Chat.")
    parser.add_argument("--from-latest-download", action="store_true", help="Pick the single newest gemini_generated_video_*.mp4 from ~/Downloads (requires exactly 1 day in --days).")
    parser.add_argument("--stitch", help="Stitch 2+ existing day clips (e.g. '285,286,287' or '285-287') into 1 longer reel (requires exactly 1 target day in --days).")
    parser.add_argument("--save-part", type=int, help="Save a 10s sub-scene clip (1..18) as outputs/raw/day_<N>_p<part>.mp4 and run quality check without finalizing the day.")
    parser.add_argument("--stitch-parts", action="store_true", help="Merge all outputs/raw/day_<N>_p1..pK.mp4 scenes into a single 30s-180s reel for --days <N>.")
    parser.add_argument("--all-platforms", action="store_true", help="Also write caption_youtube_shorts.txt and caption_x.txt (off by default).")
    parser.add_argument("--list-models", action="store_true", help="List available Veo / video models for your GEMINI_API_KEY.")
    parser.add_argument("--limit", type=int, default=0, help="Max number of reels to process in this run.")
    parser.add_argument("--model", help="Override Veo model ID (default from .env).")
    parser.add_argument("--with-overlay", action="store_true", help="Burn ffmpeg On-Screen Text Overlay hook onto the video (off by default).")
    parser.add_argument("--no-overlay", action="store_true", help="Deprecated alias (overlay is already off by default).")
    parser.add_argument("--skip-quality-check", action="store_true", help="Skip motion/duplicate checks.")
    parser.add_argument("--dry-run", action="store_true", help="Generate synthetic 9:16 test clip locally without calling Veo or mutating statuses.")
    parser.add_argument("--skip-status-sync", action="store_true", help="Do not update status in part*.py / rebuild Excel.")
    args = parser.parse_args()

    settings = get_settings()
    if args.list_models:
        all_models = list_ai_studio_models(settings["gemini_api_key"])
        print(f"Total models returned: {len(all_models)}")
        video_hits = []
        for m in all_models:
            name = m.get("name", "").removeprefix("models/")
            methods = m.get("supportedGenerationMethods", [])
            if "veo" in name.lower() or "predictLongRunning" in methods or "video" in name.lower():
                video_hits.append((name, methods))
        if video_hits:
            print("Video / Veo models:")
            for name, methods in video_hits:
                print(f"  - {name} | methods={methods}")
        else:
            print("No Veo / predictLongRunning models found. All returned models:")
            for m in all_models:
                name = m.get("name", "").removeprefix("models/")
                methods = m.get("supportedGenerationMethods", [])
                print(f"  - {name} | methods={methods}")
        return

    if not args.days:
        parser.error("--days is required unless --list-models is specified.")

    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required on PATH for 9:16 post-processing.")

    if args.model:
        settings["veo_model"] = args.model

    target_days = parse_day_selection(args.days)
    if args.limit > 0:
        target_days = target_days[: args.limit]
    if args.from_latest_download and len(target_days) != 1:
        parser.error("--from-latest-download requires exactly 1 day in --days to prevent timestamp mismatches.")
    if args.stitch and len(target_days) != 1:
        parser.error("--stitch requires exactly 1 target day in --days.")
    if (args.save_part or args.stitch_parts) and len(target_days) != 1:
        parser.error("--save-part and --stitch-parts require exactly 1 target day in --days.")
    if args.save_part is not None and not (1 <= args.save_part <= 18):
        parser.error("--save-part must be between 1 and 18 (up to 3 minutes).")

    items_by_day = {x["day"]: x for x in load_all_items() if isinstance(x["day"], int)}
    missing = [d for d in target_days if d not in items_by_day]
    if missing:
        raise ValueError(f"Requested day(s) not found in calendar: {missing}")

    os.makedirs(RESULT_VIDEOS_DIR, exist_ok=True)

    for day in target_days:
        item = items_by_day[day]
        overlay = extract_text_overlay(item)
        veo_prompt = strip_text_overlay_directive(item["prompt"])
        raw_path = os.path.join(RAW_VIDEO_DIR, f"day_{day}.mp4")
        bundle_dir = os.path.join(READY_DIR, f"day_{day}")
        final_path = os.path.join(bundle_dir, "final_reel.mp4")
        result_video_path = os.path.join(RESULT_VIDEOS_DIR, f"day_{day}.mp4")

        print(f"\n=== Day {day}: {item['theme']} ===")
        print(f"  Overlay: {overlay}")
        print(f"  Sanitized Veo Prompt: {veo_prompt[:140]}...")

        if args.save_part:
            part_path = os.path.join(RAW_VIDEO_DIR, f"day_{day}_p{args.save_part}.mp4")
            src_raw = _find_latest_gemini_download() if args.from_latest_download else args.from_raw
            if not src_raw or not os.path.exists(src_raw):
                raise FileNotFoundError(f"Provide --from-latest-download or valid --from-raw for --save-part {args.save_part}.")
            os.makedirs(os.path.dirname(part_path), exist_ok=True)
            shutil.copy2(src_raw, part_path)
            print(f"  [Part {args.save_part}] Saved raw clip -> {part_path}")
            if not args.skip_quality_check:
                q = check_video_quality(part_path)
                vol_str = f" | audio={q['mean_volume_db']}dB" if q.get("mean_volume_db") is not None else " | audio=none"
                print(
                    f"  [Part {args.save_part} Quality OK] {q['width']}x{q['height']} | {q['duration']}s | "
                    f"luma={q['mean_luma']} | motion_mad={q['motion_mad']}{vol_str}"
                )
            return

        if args.dry_run:
            create_synthetic_test_clip(raw_path, duration=3)
            print(f"  [Dry-Run] Created synthetic 9:16 clip -> {raw_path}")
        elif args.stitch_parts:
            part_paths = []
            for idx in range(1, 19):
                p_idx = os.path.join(RAW_VIDEO_DIR, f"day_{day}_p{idx}.mp4")
                if os.path.exists(p_idx):
                    part_paths.append(p_idx)
                elif part_paths:
                    break
            if len(part_paths) < 2:
                raise FileNotFoundError(f"Need at least 2 sequential sub-scene clips (day_{day}_p1.mp4, _p2.mp4...) to stitch.")
            stitch_videos_with_ffmpeg(part_paths, raw_path)
            print(f"  [Stitch Parts] Merged {len(part_paths)} scenes -> {raw_path}")
        elif args.from_latest_download:
            src_raw = _find_latest_gemini_download()
            os.makedirs(os.path.dirname(raw_path), exist_ok=True)
            shutil.copy2(src_raw, raw_path)
            print(f"  [Browser Raw] Matched latest download {src_raw} -> {raw_path}")
        elif args.stitch:
            src_days = parse_day_selection(args.stitch)
            if len(src_days) < 2:
                raise ValueError("--stitch requires at least 2 source days.")
            src_paths = []
            for sd in src_days:
                p_res = os.path.join(RESULT_VIDEOS_DIR, f"day_{sd}.mp4")
                p_raw = os.path.join(RAW_VIDEO_DIR, f"day_{sd}.mp4")
                if os.path.exists(p_res):
                    src_paths.append(p_res)
                elif os.path.exists(p_raw):
                    src_paths.append(p_raw)
                else:
                    raise FileNotFoundError(f"No generated or raw video found for Day {sd} to stitch.")
            stitch_videos_with_ffmpeg(src_paths, raw_path)
            print(f"  [Stitch] Merged Days {src_days} -> {raw_path}")
        elif args.from_raw:
            src_raw = args.from_raw
            if os.path.isdir(src_raw):
                src_raw = os.path.join(src_raw, f"day_{day}.mp4")
            if not os.path.exists(src_raw):
                raise FileNotFoundError(f"Raw video not found for Day {day}: {src_raw}")
            os.makedirs(os.path.dirname(raw_path), exist_ok=True)
            shutil.copy2(src_raw, raw_path)
            print(f"  [Browser Raw] Copied {src_raw} -> {raw_path}")
        else:
            generate_veo_video(veo_prompt, raw_path, settings)

        fp = None
        quality = None
        if not args.skip_quality_check:
            max_dur = 185.0 if (args.stitch or args.stitch_parts) else 12.5
            quality = check_video_quality(raw_path, max_duration=max_dur)
            vol_str = f" | audio={quality['mean_volume_db']}dB" if quality.get("mean_volume_db") is not None else " | audio=none"
            print(
                f"  [Quality OK] {quality['width']}x{quality['height']} | {quality['duration']}s | "
                f"luma={quality['mean_luma']} | motion_mad={quality['motion_mad']}{vol_str}"
            )
            fp = check_duplicate_video(raw_path, day, frames=quality["frames"])
            print(f"  [Unique OK] sha256={fp['sha256'][:12]}... (not a duplicate)")

        postprocess_with_ffmpeg(raw_path, final_path, overlay, add_overlay=args.with_overlay and not args.no_overlay)
        shutil.copy2(final_path, result_video_path)
        stage_ready_bundle(item, final_path, bundle_dir, overlay, veo_prompt, all_platforms=args.all_platforms)
        preview_path = generate_preview_strip(final_path, bundle_dir, duration=quality["duration"] if quality else 8.0)
        print(f"  [Saved] Final 9:16 reel -> {result_video_path}")
        print(f"  [Staged] Ready-to-post bundle -> {bundle_dir} (preview: {os.path.basename(preview_path)})")

        if not args.dry_run:
            if fp and quality:
                save_video_fingerprint(day, fp, quality, result_video_path)
            if not args.skip_status_sync:
                update_entry_status(day, "Video Generated", rebuild_exports=True)
                print(f"  [Sync] Marked Day {day} as 'Video Generated' in calendar tables.")


if __name__ == "__main__":
    main()
