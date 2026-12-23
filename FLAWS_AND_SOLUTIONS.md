      # System Flaws & Concrete Solutions

> Technical audit of every real weak point in the **Save Soil Reels** pipeline (`2026-12-19`) along with practical, zero-cost fixes.

---

## Priority Fix Matrix

| Priority | Flaw                                                                    | Impact                                      | Effort      | Status |
| -------- | ----------------------------------------------------------------------- | ------------------------------------------- | ----------- | ------ |
| **P0**   | #1 Silent 60-day Instagram token expiry (`2027-02-12`)                  | Daily posting stops completely              | 15 min      | `[x]` Non-expiring `SaveSoilAutoPoster` System User token + expiry check |
| **P0**   | #3 Blind chronological MP4 matching in `Downloads/`                     | Wrong video published with wrong caption    | 20 min      | `[x]` Single-day `--from-latest-download` + `AGENT.md` Rule 4 |
| **P0**   | #6 Binary `.xlsx` + `736 KB` `.md` merge conflicts & repo bloat         | Git push failures / slow repo               | 15 min      | `[x]` `.xlsx`/`.md` gitignored, untracked, CI uses `git pull --rebase` |
| **P1**   | #8 Missing `ffmpeg`/`ffprobe` + `-movflags +faststart` in cloud & local | Meta `400 ProcessingFailedError` rejections | 15 min      | `[x]` `ffmpeg` in CI + `-movflags +faststart -pix_fmt yuv420p -c:a aac` |
| **P1**   | #7 `staged-reels` GitHub Release has no cleanup (1,000-asset cap)       | Release hits asset limit over time          | 10 min      | `[x]` Auto-pruned in CI & `sync_staged_release.py` |
| **P1**   | #9 Zero visual/audio QA on generated videos                             | Gibberish text or bad renders go live       | 1 min/batch | `[x]` `volumedetect` audio check + 3-frame `preview.jpg` strip |
| **P2**   | #2 Local Antigravity `schedule` timers die on server restart            | Unattended local generation stops           | 30 min      | `[ ]` Manual Windows Task Scheduler if PC-unattended needed |
| **P2**   | #4 Fragile Gemini browser UI automation                                 | Breaks on UI/login/DevTools changes         | Ongoing     | `[~]` 50-day buffer staged; browser UI remains inherently brittle |
| **P2**   | #5 GitHub Actions `cron` drifts 15–60+ min late                         | Posts land ~7:00–8:00 AM IST               | 10 min      | `[x]` Switched to `cron-job.org` -> `workflow_dispatch` (7:15 AM IST) |
| **P2**   | #10 Keyword-only RAG + `\ufffd` encoding artifacts + shallow lint       | Near-duplicate ideas / noisy excerpts       | 30 min      | `[~]` `\ufffd` + NFKC cleaned & indexed; semantic embeddings optional |
| **P2**   | #11 Unused YT/X captions & legacy `part1.py`–`part4.py`                 | Confusion / stale-data risk                 | 10 min      | `[x]` Archived to `archive/`; `--all-platforms` opt-in |
| **P1**   | #12 Reused Gemini chat extending videos (`20s`/`30s` amalgamations)     | Multiple days merged into one reel          | 10 min      | `[x]` `> 12.5s` QA guard + 1-video-per-chat rule in `AGENT.md` |

---

## 1. Guaranteed Failures Waiting to Happen

### Flaw 1: Silent 60-Day Instagram Token Death (`2027-02-12`)

- **Problem:** `IG_ACCESS_TOKEN` is a 60-day user token. Neither [daily_instagram_post.yml](.github/workflows/daily_instagram_post.yml) nor [publish_instagram.py](scripts/publish_instagram.py) refreshes it or alerts you before expiry. On **Feb 12, 2027**, daily posting will fail with an auth error.
- **Solution:**
  1. **Best fix (Non-expiring token):** In Meta Business Suite -> _System Users_, create a System User with `instagram_content_publish` + `pages_read_engagement` permissions and generate a **never-expiring System User Token** for `IG_ACCESS_TOKEN` in GitHub Secrets & `.env`.
  2. **Safety net:** Add an expiry-check step in `publish_instagram.py` (`GET /debug_token`) or a `TOKEN_EXPIRES_AT` check that fails loudly / opens a GitHub Issue (`gh issue create`) 10 days before expiry.

### Flaw 2: Local `schedule` Timers Die on Every Server Restart

- **Problem:** Antigravity `schedule` tasks (`task-680`, `task-610`) are conversation-scoped, not OS services. Any IDE or server restart silently kills them.
- **Solution:**
  1. **Keep posting in GitHub Actions** (already done—independent of your PC).
  2. **For local video generation:** Trigger generation manually in batches when you sit at your PC (you already have a 45-day buffer), **or** register a persistent **Windows Task Scheduler** job (`schtasks`) that wakes your PC / launches a script, instead of relying on session-scoped timers.

### Flaw 3: Blind Chronological File-Matching (`Downloads\gemini_generated_video_*.mp4`)

- **Problem:** Mapping downloaded MP4s to `Day N, N+1, N+2` purely by `LastWriteTime` in `C:\Users\abhir\Downloads` is a **silent data-corruption risk**. If a generation fails and is retried out of order, or you download any other Gemini video manually, **the wrong video gets paired with the wrong Day's caption**.
- **Solution:**
  1. **Isolate downloads per day** or download **1 video -> run `generate_reels.py --days <N> --from-raw <newest>` immediately** before starting the next prompt (instead of downloading 3 at once and matching by timestamp).
  2. **Verify before staging:** Add a quick interactive or frame-preview check (extract 3 keyframes to `outputs/ready_to_post/day_<N>/preview.jpg`) and display the Day theme alongside the video before running `sync_staged_release.py`.

### Flaw 4: Fragile Gemini Browser Automation

- **Problem:** Driving `gemini.google.com` via Chrome DevTools depends on Google's UI labels (`"Create video"`, `"More tools"`, `"Download video"`), an active Chrome login, and no `DevToolsActivePort` / consent-dialog blocks.
- **Solution:**
  1. **Build a 45–60 day buffer** (currently 45 days staged) so a temporary UI break never interrupts daily Instagram posts.
  2. **Keep Chrome open on a dedicated automation profile** signed into Gemini to minimize `DevToolsActivePort` disconnects.
  3. **Optional fallback:** Keep a programmatic comic-panel generator (`FLUX.1-schnell` + `Edge-TTS` + `ffmpeg` pan/zoom) documented as a backup if Gemini ever changes its UI drastically.

---

## 2. GitHub Actions & Cloud Sync Flaws

### Flaw 5: GitHub Actions `cron: "30 3 * * *"` Is Not Punctual

- **Problem:** GitHub's free `schedule` cron routinely drifts **15–60+ minutes late** (or occasionally skips during peak UTC load). Posts land _around_ 9:00–10:00 AM IST rather than 9:00 AM sharp.
- **Solution:**
  1. **If exact 9:00 AM IST matters:** Use a free external cron pinger (**cron-job.org** or a **Cloudflare Worker** cron trigger, both \$0) to call GitHub's `workflow_dispatch` API (`POST /repos/AbhiramRavula/gemini_videos/actions/workflows/daily_instagram_post.yml/dispatches`) at **03:29 UTC**—`workflow_dispatch` runs immediately with near-zero queue delay.
  2. **Alternatively:** Set GitHub's cron 15–20 minutes earlier (`10 3 * * *`) if approximate morning posting is fine.

### Flaw 6: Binary `.xlsx` & `736 KB` `.md` Merge Conflicts on `main`

- **Problem:** Both GitHub Actions and local sessions push `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, and `.md` to `main`. Concurrent edits cause unresolvable binary conflicts on `.xlsx` and giant `.md` diffs, bloating Git history on every 1-line status update.
- **Solution:**
  1. **Track ONLY `Save_Soil_Reel_Content_Plan.csv` and `outputs/published_log.json` in Git.**
  2. Add `Save_Soil_Reel_Content_Plan.xlsx` and `Save_Soil_Reel_Content_Plan.md` to `.gitignore` (and run `python build_excel.py` locally only when you want to open Excel/Markdown, or upload `.xlsx` as a GitHub Actions artifact).
  3. In GitHub Actions, run `git pull --rebase` right before `git push` so remote commits never collide.

### Flaw 7: `staged-reels` Release Has No Cleanup & a 1,000-Asset Cap

- **Problem:** [sync_staged_release.py](scripts/sync_staged_release.py) uploads `day_<N>.mp4` indefinitely and never deletes already-posted videos. GitHub caps a single Release at **1,000 assets**.
- **Solution:**
  - Add a cleanup step in [daily_instagram_post.yml](.github/workflows/daily_instagram_post.yml) (right after `publish_instagram.py` succeeds) or in `sync_staged_release.py`:
    ```bash
    gh release delete-asset staged-reels "day_${DAY}.mp4" --yes || true
    ```
  - This keeps `staged-reels` containing **only unposted reels**, well under the 1,000-asset limit forever.

### Flaw 8: No `ffmpeg` on GitHub Runner When Meta Rejects an Upload

- **Problem:** On the Ubuntu runner, `Stream: NonexNone` appeared because `ffprobe`/`ffmpeg` are not installed by default. When Meta's `rupload.facebook.com` rejected `Day 206` with `400 ProcessingFailedError`, re-encoding locally with `-movflags +faststart` fixed it—the cloud runner currently cannot do that.
- **Solution:**
  1. **Fix at the source (`scripts/generate_reels.py`):** Ensure `transcode_to_9_16` always writes `-movflags +faststart -pix_fmt yuv420p -c:a aac -b:a 128k` so every MP4 is Meta-compliant _before_ upload.
  2. **Add `ffmpeg` to GitHub Actions:** Add `sudo apt-get update && sudo apt-get install -y ffmpeg` (takes ~8s) in `.github/workflows/daily_instagram_post.yml` so `probe_video()` works and a fallback re-encode can run if Meta ever rejects an upload.

---

## 3. Content, Quality & RAG Weaknesses

### Flaw 9: Zero Visual/Audio QA on the Actual Generated Video

- **Problem:** `check_video_quality()` in [generate_reels.py](scripts/generate_reels.py) only checks resolution, duration, brightness (`luma`), and pixel motion (`motion_mad`). It cannot detect gibberish text, mangled cartoon characters, prompt hallucinations, or silent/glitched audio.
- **Solution:**
  1. **Check audio stream in `check_video_quality()`:** Use `ffprobe` to verify an audio stream exists and `mean_volume > -60 dB` (catches silent renders).
  2. **60-second human skim gate:** Add a `--review` / staging step that generates a 3-frame contact sheet (`0s`, `4s`, `8s`) or opens `result_videos/` for a quick 60-second visual skim before running `sync_staged_release.py`.

### Flaw 10: Keyword-Only RAG, Encoding Artifacts & Shallow Anti-Slop Linting

- **Problem:**
  - [rag_content_planner.py](scripts/rag_content_planner.py) uses BM25 + token Jaccard (`< 0.38`), not semantic embeddings—so two reels on the same idea phrased differently still pass.
  - `Practices.csv` contains `\ufffd` (``) encoding artifacts that leak into retrieved excerpts.
  - `lint-batch` checks clichés and `[0-2s]` markers, not comedic quality or factual accuracy.
- **Solution:**
  1. **Clean encoding on index:** In `rag_content_planner.py`, sanitize `Practices.csv` text with `ftfy` or `.replace("\ufffd", "'")` / `unicodedata.normalize("NFKC", ...)` before indexing.
  2. **Add lightweight semantic dedup:** Use **Google AI Studio Free Tier (`text-embedding-004`)** or local `sentence-transformers` (`all-MiniLM-L6-v2`) cosine similarity (`> 0.82`) alongside Jaccard to catch paraphrased duplicates.
  3. **Fact-grounding check:** Require each drafted `stat` to appear in the cited RAG excerpt before `check-unique` passes.

### Flaw 11: Unused Multi-Platform Staging & Dead Legacy Files

- **Problem:** `generate_reels.py` generates `caption_youtube_shorts.txt` and `caption_x.txt` for every reel even though neither platform is published to. Legacy `part1.py`–`part4.py` still sit in the root directory alongside `Save_Soil_Reel_Content_Plan.csv`, risking confusion for future scripts or agents.
- **Solution:**
  1. **Archive legacy files:** Move `part1.py`–`part4.py` and `Save Soil Reel Content Plan - Copy.md` into an `archive/` folder so the root directory stays clean.
  2. **Either wire up YouTube Shorts / X** (YouTube Data API v3 upload is free!) or skip generating unused `.txt` files unless `--all-platforms` is passed.

---

## Implementation Checklist

- [x] **Flaw 1 (Safety Net):** Added `check_token_expiry()` in `scripts/publish_instagram.py` (queries `/debug_token` with `IG_TOKEN_EXPIRES_AT` fallback, warns <= 14 days, fails if expired).
- [x] **Flaw 1 (Permanent Fix):** Generated never-expiring Meta System User Token (`SaveSoilAutoPoster`, `61597601950507`) in Meta Business Suite and updated `IG_ACCESS_TOKEN` + `IG_TOKEN_EXPIRES_AT=never` in `.env` and GitHub Secrets.
- [ ] **Flaw 2 (Optional — Manual):** Register a Windows Task Scheduler job (`schtasks`) if you want unattended local video generation across PC/IDE restarts.
- [x] **Flaw 3:** Added `--from-latest-download` (enforces 1 day per run) in `scripts/generate_reels.py` and updated `AGENT.md` Rule 4 to process 1 video immediately per download.
- [x] **Flaw 4 (Mitigation):** 50-day buffer (`Days 208–257`) staged on `staged-reels`.
- [x] **Flaw 5:** Removed `on.schedule` from `.github/workflows/daily_instagram_post.yml` and configured `cron-job.org` to trigger `workflow_dispatch` daily at **7:15 AM IST** (`Asia/Kolkata`).
- [x] **Flaw 6:** Added `Save_Soil_Reel_Content_Plan.xlsx` and `.md` to `.gitignore`, untracked them from Git, and updated `.github/workflows/daily_instagram_post.yml` to commit only `.csv` + `outputs/published_log.json` with `git pull --rebase`.
- [x] **Flaw 7:** Added `gh release delete-asset staged-reels "day_${DAY}.mp4"` in `.github/workflows/daily_instagram_post.yml` and auto-pruning of `Posted*` assets in `scripts/sync_staged_release.py`.
- [x] **Flaw 8:** Verified `-movflags +faststart -pix_fmt yuv420p -c:a aac` in `scripts/generate_reels.py` and added `ffmpeg` installation in `.github/workflows/daily_instagram_post.yml`.
- [x] **Flaw 9:** Added `volumedetect` audio check and 3-frame `preview.jpg` contact sheet generation in `scripts/generate_reels.py`.
- [x] **Flaw 10 (Encoding & Index):** Sanitized `\ufffd` / NFKC encoding artifacts in `scripts/rag_content_planner.py`, added `\ufffd` lint check, and rebuilt `rag_index.json` (`3,590` chunks). *(Semantic embeddings remain optional.)*
- [x] **Flaw 11:** Archived `part1.py`–`part4.py` and `Save Soil Reel Content Plan - Copy.md` into `archive/`, and gated `caption_youtube_shorts.txt` / `caption_x.txt` behind `--all-platforms`.
- [x] **Flaw 12:** Added `duration > 12.5s` rejection guard in `scripts/generate_reels.py`, mandated 1 fresh `New chat` per video in `AGENT.md` Rule 4, and documented `ffmpeg` tail-trim recovery in `README.md`.
