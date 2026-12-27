"""Validate staged 9:16 reel bundles and publish to Instagram via Meta Graph API."""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
import requests

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.config import PUBLISHED_LOG_PATH, READY_DIR, RESULT_VIDEOS_DIR, get_settings, load_all_items, update_entry_status


def probe_video(video_path: str) -> dict:
    if not shutil.which("ffprobe"):
        return {"width": None, "height": None, "codec": None}
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,codec_name,duration",
        "-of",
        "json",
        video_path,
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    streams = json.loads(res.stdout).get("streams", [])
    return streams[0] if streams else {}


def load_published_log() -> dict:
    if not os.path.exists(PUBLISHED_LOG_PATH):
        return {}
    with open(PUBLISHED_LOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_published_log(log: dict) -> None:
    os.makedirs(os.path.dirname(PUBLISHED_LOG_PATH), exist_ok=True)
    with open(PUBLISHED_LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)


def check_token_expiry(settings: dict, dry_run: bool = False) -> None:
    """Warn <=14 days before IG_ACCESS_TOKEN expires (or fail if already expired)."""
    token = settings.get("ig_access_token", "")
    api_ver = settings.get("ig_graph_api_version", "v21.0")
    expires_dt: datetime.datetime | None = None

    if token:
        try:
            resp = requests.get(
                f"https://graph.facebook.com/{api_ver}/debug_token",
                params={"input_token": token, "access_token": token},
                timeout=10,
            )
            if resp.ok:
                exp_ts = resp.json().get("data", {}).get("expires_at")
                if exp_ts == 0:
                    print("  [Auth] IG_ACCESS_TOKEN does not expire (System User / permanent token).")
                    return
                if isinstance(exp_ts, (int, float)) and exp_ts > 0:
                    expires_dt = datetime.datetime.fromtimestamp(exp_ts, tz=datetime.timezone.utc)
        except Exception:
            pass

    if expires_dt is None:
        raw_exp = os.getenv("IG_TOKEN_EXPIRES_AT", "2027-02-12").strip()
        if not raw_exp or raw_exp.lower() in {"never", "none", "0"}:
            return
        try:
            expires_dt = datetime.datetime.strptime(raw_exp, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            return

    now = datetime.datetime.now(datetime.timezone.utc)
    days_left = (expires_dt - now).days
    exp_str = expires_dt.strftime("%Y-%m-%d")
    if days_left < 0:
        msg = (
            f"IG_ACCESS_TOKEN expired on {exp_str} ({-days_left} days ago). "
            "Replace it with a non-expiring Meta System User Token in .env and GitHub Secrets."
        )
        if dry_run:
            print(f"  [ERROR] {msg}")
        else:
            raise RuntimeError(msg)
    elif days_left <= 14:
        print(
            f"  [WARN] IG_ACCESS_TOKEN expires in {days_left} day(s) on {exp_str}! "
            "Rotate to a non-expiring Meta System User Token soon."
        )
    else:
        print(f"  [Auth] IG_ACCESS_TOKEN valid ({days_left} days left, expires {exp_str}).")


def _reencode_meta_safe(video_path: str) -> str:
    """Re-encode MP4 with strict Meta Reels H.264/AAC/faststart settings into a temp file."""
    tmp_path = f"{video_path}.meta_safe.mp4"
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1",
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.1",
        "-pix_fmt", "yuv420p", "-r", "30", "-crf", "21",
        "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "128k",
        "-movflags", "+faststart",
        tmp_path,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    return tmp_path


def publish_to_instagram_graph(
    day: int,
    caption: str,
    video_path: str,
    settings: dict,
    tag_usernames: list[str] | None = None,
) -> dict:
    ig_user_id = settings["ig_user_id"]
    token = settings["ig_access_token"]
    base_url = settings["ig_media_base_url"]
    api_ver = settings["ig_graph_api_version"]

    if not (ig_user_id and token):
        raise RuntimeError(
            "Instagram Graph API credentials incomplete. Set IG_USER_ID and IG_ACCESS_TOKEN in .env, "
            "or upload manually from outputs/ready_to_post/day_<N>/."
        )

    create_url = f"https://graph.facebook.com/{api_ver}/{ig_user_id}/media"
    payload = {
        "media_type": "REELS",
        "caption": caption,
        "share_to_feed": "true",
        "access_token": token,
    }
    if tag_usernames:
        payload["user_tags"] = json.dumps(
            [{"username": u.lstrip("@")} for u in tag_usernames]
        )

    if base_url:
        video_url = f"{base_url}/day_{day}/final_reel.mp4"
        payload["video_url"] = video_url
        resp = requests.post(create_url, data=payload, timeout=30)
        if not resp.ok:
            raise RuntimeError(f"Instagram container creation failed ({resp.status_code}): {resp.text}")
        creation_id = resp.json()["id"]
    else:
        # Zero-tunnel Resumable Upload directly from local disk to Meta rupload (auto-reencode & retry on 400/5xx)
        payload["upload_type"] = "resumable"
        last_err: Exception | None = None
        creation_id = ""
        upload_path = video_path
        tmp_reencoded: str | None = None
        try:
            for attempt in range(1, 4):
                resp = requests.post(create_url, data=payload, timeout=30)
                if not resp.ok:
                    raise RuntimeError(f"Instagram resumable container init failed ({resp.status_code}): {resp.text}")
                container_data = resp.json()
                creation_id = container_data["id"]
                upload_uri = container_data.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{api_ver}/{creation_id}"
                file_size = os.path.getsize(upload_path)
                with open(upload_path, "rb") as vf:
                    up_resp = requests.post(
                        upload_uri,
                        headers={
                            "Authorization": f"OAuth {token}",
                            "offset": "0",
                            "file_size": str(file_size),
                            "Content-Type": "application/octet-stream",
                        },
                        data=vf,
                        timeout=300,
                    )
                if up_resp.ok:
                    last_err = None
                    break
                last_err = RuntimeError(f"Instagram resumable upload failed ({up_resp.status_code}): {up_resp.text}")
                if attempt < 3:
                    if up_resp.status_code == 400 and shutil.which("ffmpeg") and tmp_reencoded is None:
                        print("  [Retry] Attempt 1 rejected (400); re-encoding Meta-safe H.264/AAC MP4 with ffmpeg...")
                        tmp_reencoded = _reencode_meta_safe(video_path)
                        upload_path = tmp_reencoded
                        time.sleep(10)
                    else:
                        wait_s = 10 * attempt
                        print(f"  [Retry] Attempt {attempt} failed ({up_resp.status_code}); retrying in {wait_s}s...")
                        time.sleep(wait_s)
        finally:
            if tmp_reencoded and os.path.exists(tmp_reencoded):
                os.remove(tmp_reencoded)
        if last_err is not None:
            raise last_err
        video_url = f"resumable://{os.path.basename(video_path)}"

    # Poll until Meta finishes ingesting the video
    status_url = f"https://graph.facebook.com/{api_ver}/{creation_id}"
    for _ in range(30):
        st = requests.get(
            status_url,
            params={"fields": "status_code,status", "access_token": token},
            timeout=20,
        )
        st.raise_for_status()
        data = st.json()
        code = data.get("status_code")
        if code == "FINISHED":
            break
        if code == "ERROR":
            raise RuntimeError(f"Instagram media container failed: {data}")
        time.sleep(5)
    else:
        raise TimeoutError(f"Timed out waiting for IG media container {creation_id}")

    pub_url = f"https://graph.facebook.com/{api_ver}/{ig_user_id}/media_publish"
    pub_resp = requests.post(
        pub_url,
        data={"creation_id": creation_id, "access_token": token},
        timeout=30,
    )
    if not pub_resp.ok:
        raise RuntimeError(f"Instagram media_publish failed ({pub_resp.status_code}): {pub_resp.text}")
    media_id = pub_resp.json()["id"]
    permalink = None
    try:
        m_resp = requests.get(
            f"https://graph.facebook.com/{api_ver}/{media_id}",
            params={"fields": "permalink,timestamp", "access_token": token},
            timeout=15,
        )
        if m_resp.ok:
            permalink = m_resp.json().get("permalink")
    except Exception:
        pass
    return {"creation_id": creation_id, "media_id": media_id, "permalink": permalink, "video_url": video_url}


def resolve_next_day(pub_log: dict) -> int:
    candidates = [
        item["day"]
        for item in load_all_items()
        if isinstance(item["day"], int)
        and item.get("status") == "Video Generated"
        and str(item["day"]) not in pub_log
    ]
    if not candidates:
        raise RuntimeError("No unposted 'Video Generated' days found in Save_Soil_Reel_Content_Plan.csv.")
    return min(candidates)


def fetch_reel_analytics(pub_log: dict, settings: dict) -> list[dict]:
    """Fetch Instagram Graph API insights for all published reels in published_log.json."""
    token = settings.get("ig_access_token", "")
    api_ver = settings.get("ig_graph_api_version", "v21.0")
    if not token:
        raise RuntimeError("Missing IG_ACCESS_TOKEN in .env / environment.")

    themes = {str(x["day"]): x.get("theme", "") for x in load_all_items()}
    rows: list[dict] = []

    for day_key, entry in sorted(pub_log.items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0):
        media_id = entry.get("media_id")
        if not media_id:
            continue

        metrics: dict[str, int | float | None] = {}
        # Fetch insights (v21+ uses 'views'; fall back without it if an older/restricted metric errors)
        for metric_str in (
            "views,reach,shares,saved,ig_reels_avg_watch_time",
            "reach,shares,saved,ig_reels_avg_watch_time",
        ):
            r = requests.get(
                f"https://graph.facebook.com/{api_ver}/{media_id}/insights",
                params={"metric": metric_str, "access_token": token},
                timeout=20,
            )
            if r.ok:
                for item in r.json().get("data", []):
                    vals = item.get("values") or []
                    if vals:
                        metrics[item["name"]] = vals[0].get("value")
                break

        # Fetch like_count / comments_count / permalink directly from media node
        m_res = requests.get(
            f"https://graph.facebook.com/{api_ver}/{media_id}",
            params={"fields": "like_count,comments_count,permalink", "access_token": token},
            timeout=20,
        )
        media_info = m_res.json() if m_res.ok else {}

        avg_ms = metrics.get("ig_reels_avg_watch_time")
        avg_sec = round(float(avg_ms) / 1000.0, 2) if isinstance(avg_ms, (int, float)) else None

        rows.append({
            "day": int(day_key) if str(day_key).isdigit() else day_key,
            "media_id": media_id,
            "theme": themes.get(str(day_key), ""),
            "views": metrics.get("views"),
            "reach": metrics.get("reach"),
            "shares": metrics.get("shares"),
            "saved": metrics.get("saved"),
            "avg_watch_s": avg_sec,
            "likes": media_info.get("like_count"),
            "comments": media_info.get("comments_count"),
            "permalink": media_info.get("permalink") or entry.get("permalink"),
        })

    rows.sort(key=lambda x: (x.get("views") or 0, x.get("reach") or 0, x.get("likes") or 0), reverse=True)
    report_path = os.path.join(BASE_DIR, "outputs", "analytics_report.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    print(f"\n=== Instagram Reels Analytics ({len(rows)} published reels) ===")
    print(f"{'Day':>4} | {'Views':>7} | {'Reach':>7} | {'Shares':>6} | {'Saves':>5} | {'Watch':>6} | {'Likes':>5} | Theme")
    print("-" * 88)
    for r in rows:
        watch_str = f"{r['avg_watch_s']}s" if r["avg_watch_s"] is not None else "—"
        print(
            f"{str(r['day']):>4} | {str(r['views'] if r['views'] is not None else '—'):>7} | "
            f"{str(r['reach'] if r['reach'] is not None else '—'):>7} | "
            f"{str(r['shares'] if r['shares'] is not None else '—'):>6} | "
            f"{str(r['saved'] if r['saved'] is not None else '—'):>5} | "
            f"{watch_str:>6} | {str(r['likes'] if r['likes'] is not None else '—'):>5} | "
            f"{r['theme'][:42]}"
        )
    if rows and all(r.get("views") is None and r.get("reach") is None for r in rows):
        print(
            "\nNote: Views/Reach/Shares/Saves/Watch returned empty because IG_ACCESS_TOKEN lacks "
            "`instagram_manage_insights` permission (Likes/Comments/Permalinks still work)."
        )
    print(f"Saved full report -> {report_path}")
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate & publish a staged 9:16 Save Soil Reel to Instagram.")
    parser.add_argument("--day", type=int, help="Day number to validate/publish (e.g., 201).")
    parser.add_argument("--next", action="store_true", help="Auto-select the next unposted 'Video Generated' day from CSV.")
    parser.add_argument("--tag", nargs="*", default=[], help="Instagram username(s) to tag on the reel (e.g., --tag consciousplanet).")
    parser.add_argument("--dry-run", action="store_true", help="Validate staged bundle and show API payload without posting.")
    parser.add_argument("--mark-manual-posted", action="store_true", help="Mark a manually uploaded reel as 'Posted (IG)' in tables.")
    parser.add_argument("--analytics", action="store_true", help="Fetch & rank Instagram Reels insights for all entries in published_log.json.")
    args = parser.parse_args()

    pub_log = load_published_log()
    if args.analytics:
        fetch_reel_analytics(pub_log, get_settings())
        return
    if args.next:
        target_day = resolve_next_day(pub_log)
    elif args.day is not None:
        target_day = args.day
    else:
        parser.error("Provide --day <N> or --next.")
    args.day = target_day

    bundle_dir = os.path.join(READY_DIR, f"day_{args.day}")
    video_path = os.path.join(bundle_dir, "final_reel.mp4")
    if not os.path.exists(video_path):
        video_path = os.path.join(RESULT_VIDEOS_DIR, f"day_{args.day}.mp4")

    caption_path = os.path.join(bundle_dir, "caption_instagram.txt")
    if os.path.exists(caption_path):
        with open(caption_path, encoding="utf-8") as f:
            caption = f.read().strip()
    else:
        match = next((x for x in load_all_items() if x["day"] == args.day), None)
        if not match or not match.get("caption"):
            raise FileNotFoundError(f"Caption not found for Day {args.day} in {caption_path} or CSV.")
        caption = match["caption"].strip()

    if not os.path.exists(video_path):
        raise FileNotFoundError(
            f"Video not found for Day {args.day} in {bundle_dir} or {RESULT_VIDEOS_DIR}."
        )

    info = probe_video(video_path)

    tag_usernames = [u.strip().lstrip("@") for u in args.tag if u.strip()]
    for uname in tag_usernames:
        if f"@{uname.lower()}" not in caption.lower():
            caption = f"{caption}\n\n@{uname}"

    print(f"=== Validated Staged Bundle: Day {args.day} ===")
    print(f"  Video: {video_path} ({os.path.getsize(video_path)} bytes)")
    if info:
        print(f"  Stream: {info.get('width')}x{info.get('height')} | codec={info.get('codec_name')} | duration={info.get('duration')}s")
        if info.get("width") and info.get("height") and (info["width"], info["height"]) != (1080, 1920):
            raise ValueError(f"Expected 1080x1920 9:16 reel, got {info['width']}x{info['height']}")
    print(f"  Caption length: {len(caption)} chars")
    if str(args.day) in pub_log and not args.dry_run:
        print(f"  [Skipped] Day {args.day} is already recorded in {PUBLISHED_LOG_PATH}.")
        return

    settings = get_settings()
    check_token_expiry(settings, dry_run=args.dry_run)
    if args.dry_run:
        base_url = settings["ig_media_base_url"]
        print("  [Dry-Run] Graph API Payload Preview:")
        if base_url:
            print(f"    mode=video_url, media_type=REELS, video_url={base_url}/day_{args.day}/final_reel.mp4")
        else:
            print(f"    mode=resumable, media_type=REELS, local_file={video_path}")
        if tag_usernames:
            print(f"    user_tags={json.dumps([{'username': u} for u in tag_usernames])}")
        print(f"    caption_preview={caption[:100]}...")
        return

    if args.mark_manual_posted:
        pub_log[str(args.day)] = {
            "mode": "manual",
            "posted_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        save_published_log(pub_log)
        update_entry_status(args.day, "Posted (IG)", rebuild_exports=True)
        print(f"  [Sync] Marked Day {args.day} as 'Posted (IG)'.")
        return

    result = publish_to_instagram_graph(args.day, caption, video_path, settings, tag_usernames=tag_usernames)
    pub_log[str(args.day)] = {
        "mode": "instagram_graph_api",
        "posted_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        **result,
    }
    save_published_log(pub_log)
    update_entry_status(args.day, "Posted (IG)", rebuild_exports=True)
    print(f"  [Published] Instagram Media ID: {result['media_id']} | Status synced to 'Posted (IG)'.")


if __name__ == "__main__":
    main()
