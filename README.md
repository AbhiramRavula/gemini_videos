# Save Soil Reel Content Plan & Automation Pipeline

An end-to-end content planning, local RAG ideation, 9:16 video processing, GitHub Release staging, and automated GitHub Actions Instagram Reels publishing system for the **Save Soil** movement.

The project centers on a **single source of truth** ([`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv)) tracked in Git, while [`Save_Soil_Reel_Content_Plan.xlsx`](Save_Soil_Reel_Content_Plan.xlsx) and [`Save_Soil_Reel_Content_Plan.md`](Save_Soil_Reel_Content_Plan.md) are `.gitignore`d derived views rebuilt locally on demand via [`build_excel.py`](build_excel.py).

---

## 1. End-to-End Architecture Flowchart

```text
+-----------------------------------------------------------------------------+
| 1. SOURCE KNOWLEDGE & ANTI-SLOP LOCAL RAG                                   |
|    Source_documents/ (8 PDFs + Practices.csv)                               |
|         ---> scripts/rag_content_planner.py                                 |
|              (3,590 BM25 chunks, draft-brief, lint-batch, check-unique)     |
+-----------------------------------------------------------------------------+
                                        |
                                        | Add validated unique rows
                                        v
+-----------------------------------------------------------------------------+
| 2. SINGLE SOURCE OF TRUTH & LOCAL EXPORTS                                   |
|    Save_Soil_Reel_Content_Plan.csv  (267 entries: Days 1-155, 161-270, B1-2)|
|         |                                                                   |
|         +---> python build_excel.py (local on demand; .gitignore'd outputs) |
|                 |---> Save_Soil_Reel_Content_Plan.xlsx  (3-sheet workbook)  |
|                 +---> Save_Soil_Reel_Content_Plan.md    (Tables & cards)    |
+-----------------------------------------------------------------------------+
                                        |
                                        | Read Prompt & Caption
                                        v
+-----------------------------------------------------------------------------+
| 3. 9:16 VIDEO GENERATION, QA GATE & GITHUB RELEASE STAGING                  |
|    assets/raju_kaka_character_sheet.jpg + Gemini Chat (Portrait 9:16)         |
|         |                                                                   |
|         v  Download 1 MP4 at a time                                         |
|    scripts/generate_reels.py --days N --from-latest-download                |
|         |---> check_video_quality() (2.5-12.5s, luma, motion_mad, volumedetect) |
|         |---> Duplicate check (SHA-256 + 4-frame dHash)                     |
|         |---> ffmpeg 1080x1920 H.264/AAC + top-hook overlay + preview.jpg   |
|         |---> Update CSV status -> "Video Generated"                        |
|         v                                                                   |
|    scripts/sync_staged_release.py                                           |
|         |---> Upload new MP4s to GitHub Release 'staged-reels'              |
|         +---> Prune already-posted MP4s from 'staged-reels'                 |
+-----------------------------------------------------------------------------+
                                        |
                                        | Daily 7:15 AM IST (cron-job.org) or
                                        | 1-tap workflow_dispatch from phone
                                        v
+-----------------------------------------------------------------------------+
| 4. AUTOMATED GITHUB ACTIONS INSTAGRAM PUBLISHING                            |
|    .github/workflows/daily_instagram_post.yml                               |
|         |---> Install ffmpeg + download day_N.mp4 from 'staged-reels'       |
|         |---> scripts/publish_instagram.py --day N --tag consciousplanet    |
|         |       |---> check_token_expiry() (permanent System User token)    |
|         |       |---> Resumable upload -> rupload.facebook.com              |
|         |       |       (auto _reencode_meta_safe() with ffmpeg on 400)     |
|         |       +---> Poll FINISHED -> media_publish -> published_log.json  |
|         |---> Prune posted day_N.mp4 from 'staged-reels'                    |
|         +---> git pull --rebase & push CSV + published_log.json to main     |
+-----------------------------------------------------------------------------+
```

---

## 2. How Each Stage Works

### Stage 1: Single Source of Truth (`Save_Soil_Reel_Content_Plan.csv`)
All scripts read and update [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) through [`scripts/config.py`](scripts/config.py):
- `load_all_items()` parses the CSV (`UTF-8-SIG`) into normalized dictionaries.
- `update_entry_status(day, new_status, rebuild_exports=True)` atomically updates the `Production Status` column in the CSV (and refreshes local `.xlsx`/`.md` when `rebuild_exports=True`).
- [`build_excel.py`](build_excel.py) uses only Python's standard library (`zipfile`, `xml.etree.ElementTree`, `csv`) to build and XML-validate the 3-sheet `.xlsx` workbook alongside the `.md` mirror. Both `.xlsx` and `.md` are `.gitignore`d to prevent Git merge conflicts with automated GitHub Actions commits.

### Stage 2: Anti-Slop Local RAG Content Planner (`scripts/rag_content_planner.py`)
- **Indexing (`index`):** Cleans NFKC / `\ufffd` encoding artifacts and chunks **8 Save Soil policy PDFs**, **1,196 farmer case studies** (`Practices.csv`), and **13 visual infographic/map cards** ([`Source_documents/infographic_facts.json`](Source_documents/infographic_facts.json)) into `scripts/rag_index.json` (**3,603** BM25 chunks; supports `--source-type infographic`).
- **Serialized Protagonist & Reference Anchoring:** Future batches (`Days 285+`) follow **Raju Kaka**, a recurring Indian smallholder farmer protagonist, anchored via [`assets/raju_kaka_character_sheet.jpg`](assets/raju_kaka_character_sheet.jpg) + a frozen descriptor block in every `New chat` and structured into 5-episode mini-seasons with spoken `Dialogue:` and share-worthy CTAs.
- **Top-Hook Overlay Default:** `ffmpeg` burns the concise `On-Screen Text Overlay` (<= 9 words) into the top IG safe zone by default (`--no-overlay` to opt out) so muted scrollers get the hook in 0–2s.
- **Anti-Slop & Uniqueness Gate (`lint-batch`, `check-unique`):** Rejects AI-slop clichés, repeated cartoon tropes, missing 3-beat arcs (`[0-2s]`, `[2-6s]`, `[6-8s]`, `SFX:`, `Text overlay:`), ungrounded stats, `\ufffd` artifacts, and token Jaccard overlap `>= 0.38`.

### Stage 3: Video Generation, QA Gate & Release Sync
- **One-at-a-Time & Fresh Chat Per Video (`--from-latest-download`):** Always start a **brand-new `New chat`** for every single video (reusing a Gemini chat causes `Create video` to extend/concatenate previous clips into `20s`/`30s`), and process that 1 download immediately (`len(target_days) == 1` enforced).
- **Quality & Audio Gate:** Checks resolution, duration (`2.5s <= duration <= 12.5s`—rejects extended `20s`/`30s` clips), brightness (`luma`), pixel motion (`motion_mad`), audio stream presence + `volumedetect` (`mean_volume > -65 dB`), and SHA-256 + 4-frame dHash uniqueness against `result_videos/video_fingerprints.json`.
- **Visual Skim Strip:** Generates a 3-frame contact sheet (`outputs/ready_to_post/day_<N>/preview.jpg`) alongside `final_reel.mp4` (`1080x1920` H.264/AAC `+faststart`) and `caption_instagram.txt` (`--all-platforms` adds YouTube Shorts / X captions).
- **Cloud Staging (`scripts/sync_staged_release.py`):** Uploads new `Video Generated` MP4s to the `staged-reels` GitHub Release and prunes already-`Posted*` assets to stay well below GitHub's 1,000-asset release cap.

### Stage 4: Automated GitHub Actions Instagram Publishing
- **Schedule & 1-Tap Phone Trigger:** [`.github/workflows/daily_instagram_post.yml`](.github/workflows/daily_instagram_post.yml) runs via `workflow_dispatch`—triggered daily at **7:15 AM IST** sharp by `cron-job.org` (zero GitHub cron queue delay) or anytime in seconds from GitHub Mobile / browser.
- **Permanent Auth & Auto-Recovery:** `check_token_expiry()` verifies the non-expiring Meta System User Token (`SaveSoilAutoPoster`) via `/debug_token`. If Meta's `rupload.facebook.com` rejects an upload with `400`, `_reencode_meta_safe()` automatically re-encodes with `ffmpeg` (`1080x1920`, `libx264` High@4.1, `yuv420p`, `30 fps`, `aac 44.1 kHz`, `+faststart`) and retries.
- **Clean Sync:** Prunes the published `day_<N>.mp4` from `staged-reels` and commits only `Save_Soil_Reel_Content_Plan.csv` + `outputs/published_log.json` via `git pull --rebase`.

---

## 3. Content Inventory & Workbook Sheets

- **Current Inventory:** **267 total entries** across **24 phases/batches**:
  - **265 numbered days:** Days `1–155` and Days `161–270` (*Days `156–160` are a documented gap from the original export*).
  - **2 bonus viral packages:** `Bonus 1` (*Soil Is a Bank Account*) and `Bonus 2` (*The 1,000-Year Terra Preta & Biochar Secret*).
- **Local `Save_Soil_Reel_Content_Plan.xlsx` Sheets (via `python build_excel.py`):**
  1. **`Content Calendar`** — Frozen header + AutoFilter across 15 columns (`Day`, `Prompt`, `Caption` first).
  2. **`Overview & Gaps`** — Phase/batch counts, Core Save Soil Pillar breakdown, and source audit notes.
  3. **`System Prompt & Tips`** — Brand voice, AI consistency tips, Non-AI authenticity rules, and strategic counter-arguments.

---

## 4. Repository Structure

| File / Directory | Purpose |
| --- | --- |
| [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) | **Single source of truth** (15-column UTF-8-SIG table tracked in Git). |
| [`build_excel.py`](build_excel.py) | Generates `.gitignore`d local `Save_Soil_Reel_Content_Plan.xlsx` and `.md` views from CSV (stdlib only). |
| [`scripts/config.py`](scripts/config.py) | `.env` loader, `load_all_items()`, and atomic CSV `update_entry_status()` helper. |
| [`scripts/rag_content_planner.py`](scripts/rag_content_planner.py) | Local BM25 RAG indexer (`3,590` chunks), `draft-brief`, `lint-batch`, and `check-unique`. |
| [`scripts/extract_pdf_facts.py`](scripts/extract_pdf_facts.py) | Generates `scripts/pdf_digest.json` from targeted pages of the policy PDFs. |
| [`scripts/generate_reels.py`](scripts/generate_reels.py) | Quality/audio/duplicate gate, `ffmpeg` `1080x1920` transcoder, and `preview.jpg` bundler. |
| [`scripts/sync_staged_release.py`](scripts/sync_staged_release.py) | Uploads staged MP4s to GitHub Release `staged-reels` and prunes posted assets. |
| [`scripts/publish_instagram.py`](scripts/publish_instagram.py) | Token expiry checker, zero-tunnel Meta Graph API Reels publisher, and `400` auto-reencoder. |
| [`.github/workflows/daily_instagram_post.yml`](.github/workflows/daily_instagram_post.yml) | Daily **8:45 AM IST** (`03:15 UTC`) & manual `workflow_dispatch` Instagram publisher. |
| [`Source_documents/`](Source_documents/) | 8 Save Soil policy PDFs + `for farmers Save-Soil/Practices.csv`. |
| [`AGENT.md`](AGENT.md) / [`PROGRESS.md`](PROGRESS.md) / [`FLAWS_AND_SOLUTIONS.md`](FLAWS_AND_SOLUTIONS.md) | Agent operating rules, session log, and audited flaw/solution tracker. |
| `archive/` | Archived legacy `part1.py`–`part4.py` and `Save Soil Reel Content Plan - Copy.md`. |

---

## 5. Quick Start

### Prerequisites
- Python 3.12+, `ffmpeg` / `ffprobe`, and GitHub CLI (`gh`) on `PATH`, plus `requests` and `pypdf` (`PyPDF2`).
- Copy [`.env.example`](.env.example) to `.env` and set `IG_USER_ID`, `IG_ACCESS_TOKEN` (permanent System User token), `IG_TOKEN_EXPIRES_AT=never`, and `IG_GRAPH_API_VERSION=v21.0`.

### Common Commands
```bash
# 1. Refresh local .xlsx and .md views from Save_Soil_Reel_Content_Plan.csv
python build_excel.py

# 2. Index Source_documents/ and draft a new unique 10-day batch
python scripts/rag_content_planner.py index
python scripts/rag_content_planner.py draft-brief --count 10
python scripts/rag_content_planner.py check-unique path/to/batch.json

# 3. Process & stage a newly downloaded 9:16 video (one at a time)
python scripts/generate_reels.py --days 264 --from-latest-download
python scripts/sync_staged_release.py

# 4. Validate and publish today's reel to Instagram
python scripts/publish_instagram.py --next --tag consciousplanet --dry-run
python scripts/publish_instagram.py --next --tag consciousplanet

# 5. Recovery if a video was accidentally extended (> 12.5s) in a reused chat
ffmpeg -y -ss 10 -i outputs/raw/day_N.mp4 -t 10 -c copy outputs/raw/day_N_trim.mp4
python scripts/generate_reels.py --days N --from-raw outputs/raw/day_N_trim.mp4
gh release upload staged-reels result_videos/day_N.mp4 --clobber
```
