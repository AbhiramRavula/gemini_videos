# Save Soil Reel Content Plan & Automation Pipeline

An end-to-end content planning, local RAG ideation, 9:16 video processing, and automated Instagram Reels publishing system for the **Save Soil** movement.

The project centers on a **single source of truth** ([`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv)) that is both human-readable in spreadsheet tools and directly editable by Python scripts and AI agents, while automatically keeping [`Save_Soil_Reel_Content_Plan.xlsx`](Save_Soil_Reel_Content_Plan.xlsx) and [`Save_Soil_Reel_Content_Plan.md`](Save_Soil_Reel_Content_Plan.md) synchronized.

---

## 1. End-to-End Architecture Flowchart

```text
+-----------------------------------------------------------------------------+
| 1. SOURCE KNOWLEDGE & LOCAL RAG                                             |
|    Source_documents/*.pdf  --->  scripts/rag_content_planner.py             |
|    (Global & Asia Drafts)        (BM25 index, suggest-untapped, check-unique)|
+-----------------------------------------------------------------------------+
                                        |
                                        | Add validated unique rows
                                        v
+-----------------------------------------------------------------------------+
| 2. SINGLE SOURCE OF TRUTH & MIRRORS                                         |
|    Save_Soil_Reel_Content_Plan.csv  (227 entries: Days 1-155, 161-230, B1-2)|
|         |                                                                   |
|         +---> build_excel.py (stdlib OpenXML + MD builder)                  |
|                 |---> Save_Soil_Reel_Content_Plan.xlsx  (3-sheet workbook)  |
|                 +---> Save_Soil_Reel_Content_Plan.md    (Tables & cards)    |
+-----------------------------------------------------------------------------+
                                        |
                                        | Read Prompt & Caption
                                        v
+-----------------------------------------------------------------------------+
| 3. 9:16 VIDEO GENERATION, QUALITY GATE & STAGING                            |
|    Gemini Chat (Portrait 9:16) or Veo API                                   |
|         |                                                                   |
|         v  Raw MP4                                                          |
|    scripts/generate_reels.py (--from-raw / --days)                          |
|         |---> check_video_quality() (luma + motion_mad)                     |
|         |---> Duplicate check (SHA-256 + 4-frame dHash)                     |
|         |---> ffmpeg 1080x1920 H.264/AAC (no overlay by default)            |
|         |---> result_videos/day_N.mp4 + outputs/ready_to_post/day_N/        |
|         +---> Sync status "Video Generated" -> CSV + .xlsx + .md            |
+-----------------------------------------------------------------------------+
                                        |
                                        | Validated 1080x1920 bundle
                                        v
+-----------------------------------------------------------------------------+
| 4. AUTOMATED INSTAGRAM PUBLISHING                                           |
|    scripts/publish_instagram.py --day N --tag consciousplanet               |
|         |---> Meta Graph API v21.0 (Resumable Upload -> rupload.facebook.com)|
|         |---> Poll container until FINISHED -> media_publish                |
|         |---> Save media_id -> outputs/published_log.json                   |
|         +---> Sync status "Posted (IG)" -> CSV + .xlsx + .md                |
+-----------------------------------------------------------------------------+
```

---

## 2. How Each Stage Works

### Stage 1: Single Source of Truth (`Save_Soil_Reel_Content_Plan.csv`)
All scripts read and update [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) through [`scripts/config.py`](scripts/config.py):
- `load_all_items()` parses the CSV (`UTF-8-SIG`) into normalized dictionaries.
- `update_entry_status(day, new_status, rebuild_exports=True)` atomically updates the `Production Status` column in the CSV and runs `build_excel.py` to refresh `.xlsx` and `.md` without overwriting manual CSV edits.
- [`build_excel.py`](build_excel.py) uses only Python's standard library (`zipfile`, `xml.etree.ElementTree`, `csv`) to build and XML-validate the 3-sheet `.xlsx` workbook alongside the `.md` mirror.

### Stage 2: Local RAG Content Planner (`scripts/rag_content_planner.py`)
```text
Source_documents/*.pdf
   │  (index: 180-word overlapping chunks)
   ▼
scripts/rag_index.json (803 BM25 chunks)
   ├──► suggest-untapped  ──► Low-overlap passages & new % stats
   └──► query "<topic>"   ──► Top PDF matches + related existing days
                                      │
                                      ▼
                            Draft new 10-day batch
                                      │
                                      ▼
                      check-unique (Jaccard < 0.38)
                        ├── FAIL ──► Revise flagged entries
                        └── PASS ──► Append to Save_Soil_Reel_Content_Plan.csv
                                     & run python build_excel.py
```

- **Indexing:** Chunks both policy PDFs in `Source_documents/` into `scripts/rag_index.json` (gitignored) with BM25 term frequencies.
- **Discovery:** `suggest-untapped` compares PDF passages against all existing entries in `Save_Soil_Reel_Content_Plan.csv` to surface under-covered regions, statistics, and policy frameworks.
- **Deduplication:** `check-unique` validates candidate JSON batches against existing days, exact theme names, and token-level Jaccard similarity before adding new rows.

### Stage 3: Video Generation, Quality Gate & Staging (`scripts/generate_reels.py`)
```text
Raw 9:16 Video (Gemini Chat download via --from-raw, or Veo API)
   │
   ▼
Archive raw clip ──► outputs/raw/day_N.mp4
   │
   ▼
check_video_quality() (ffmpeg luma & frame-diff motion_mad)
   │
   ▼
Duplicate Check (SHA-256 + 4-frame dHash vs result_videos/video_fingerprints.json)
   │  [PASS]
   ▼
ffmpeg -> 1080x1920 H.264/AAC (no burned-in overlay by default)
   │
   ├──► result_videos/day_N.mp4
   ├──► outputs/ready_to_post/day_N/ (final_reel.mp4 + IG/YT/X captions + metadata.json)
   └──► update_entry_status(N, "Video Generated") -> CSV + .xlsx + .md
```

- **No-Overlay Default:** Videos are transcoded cleanly to `1080x1920` H.264/AAC without burning in an `ffmpeg` text box (`--with-overlay` is opt-in).
- **Platform Bundles:** Each `outputs/ready_to_post/day_<N>/` directory contains `final_reel.mp4`, `caption_instagram.txt`, `caption_youtube_shorts.txt`, `caption_x.txt`, and `metadata.json`.

### Stage 4: Automated Instagram Publishing (`scripts/publish_instagram.py`)
```text
outputs/ready_to_post/day_N/ (final_reel.mp4 + caption_instagram.txt)
   │
   ▼
Validate 1080x1920 H.264 & check outputs/published_log.json
   │
   ▼
POST /{ig_user_id}/media  (media_type=REELS, upload_type=resumable)
   │
   ▼
POST rupload.facebook.com (direct binary upload from local disk)
   │
   ▼
Poll GET /{creation_id} until status_code == FINISHED
   │
   ▼
POST /{ig_user_id}/media_publish
   │
   ├──► Save media_id -> outputs/published_log.json
   └──► update_entry_status(N, "Posted (IG)") -> CSV + .xlsx + .md
```

- **Zero-Tunnel Upload:** Uses Meta's Resumable Upload (`upload_type=resumable` -> `rupload.facebook.com`) directly from local disk—no public URL or ngrok tunnel required.
- **Tagging:** Passing `--tag consciousplanet` attaches `user_tags` on the Reel and appends `@consciousplanet` to the caption if not already present.

---

## 3. Content Inventory & Workbook Sheets

- **Current Inventory:** **227 total entries** across **20 phases/batches**:
  - **225 numbered days:** Days `1–155` and Days `161–230` (*Days `156–160` are a documented gap from the original export*).
  - **2 bonus viral packages:** `Bonus 1` (*Soil Is a Bank Account*) and `Bonus 2` (*The 1,000-Year Terra Preta & Biochar Secret*).
- **`Save_Soil_Reel_Content_Plan.xlsx` Sheets:**
  1. **`Content Calendar`** — Frozen header + AutoFilter across 15 columns (`Day`, `Prompt`, `Caption` first).
  2. **`Overview & Gaps`** — Phase/batch counts, Core Save Soil Pillar breakdown, and source audit notes.
  3. **`System Prompt & Tips`** — Brand voice, AI consistency tips, Non-AI authenticity rules, and strategic counter-arguments.

---

## 4. Repository Structure

| File / Directory | Purpose |
| --- | --- |
| [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) | **Single source of truth** (15-column UTF-8-SIG table for humans, scripts, and AI agents). |
| [`Save_Soil_Reel_Content_Plan.xlsx`](Save_Soil_Reel_Content_Plan.xlsx) | Compiled 3-sheet Excel workbook synced from the CSV. |
| [`Save_Soil_Reel_Content_Plan.md`](Save_Soil_Reel_Content_Plan.md) | Markdown mirror with overview tables and copy-paste per-day cards synced from the CSV. |
| [`build_excel.py`](build_excel.py) | Reads `Save_Soil_Reel_Content_Plan.csv` and builds/validates `.xlsx` and `.md` (stdlib only). |
| [`scripts/config.py`](scripts/config.py) | `.env` loader, `load_all_items()`, and atomic CSV `update_entry_status()` helper. |
| [`scripts/rag_content_planner.py`](scripts/rag_content_planner.py) | Local BM25 RAG indexer, untapped-fact finder, and Jaccard uniqueness validator. |
| [`scripts/extract_pdf_facts.py`](scripts/extract_pdf_facts.py) | Generates `scripts/pdf_digest.json` from targeted pages of both policy PDFs. |
| [`scripts/generate_reels.py`](scripts/generate_reels.py) | Quality/duplicate gate, `ffmpeg` `1080x1920` transcoder, and `ready_to_post` bundler. |
| [`scripts/publish_instagram.py`](scripts/publish_instagram.py) | Bundle validator and zero-tunnel Meta Graph API Reels publisher. |
| [`Source_documents/`](Source_documents/) | Save Soil Global & Asia Policy Draft PDFs. |
| [`AGENT.md`](AGENT.md) / [`PROGRESS.md`](PROGRESS.md) | Agent operating rules and persistent session-by-session progress log. |
| `part1.py`–`part4.py` | Legacy Python data modules (superseded by `Save_Soil_Reel_Content_Plan.csv`). |

---

## 5. Quick Start

### Prerequisites
- Python 3.12+, `ffmpeg` / `ffprobe` on `PATH`, and `requests` / `PyPDF2` (or `pypdf`) for automation scripts.
- Copy [`.env.example`](.env.example) to `.env` and set `IG_USER_ID`, `IG_ACCESS_TOKEN`, and `IG_GRAPH_API_VERSION=v21.0` (plus optional `GEMINI_API_KEY`).

### Common Commands
```bash
# 1. Rebuild .xlsx and .md mirrors from Save_Soil_Reel_Content_Plan.csv
python build_excel.py

# 2. Index Source_documents/*.pdf and discover untapped reel topics
python scripts/rag_content_planner.py index
python scripts/rag_content_planner.py suggest-untapped --count 10
python scripts/rag_content_planner.py query "water retention" --top 5

# 3. Process a raw 9:16 video downloaded from Gemini Chat
python scripts/generate_reels.py --days 210 --from-raw path/to/video.mp4

# 4. Validate and publish today's reel to Instagram
python scripts/publish_instagram.py --day 203 --tag consciousplanet --dry-run
python scripts/publish_instagram.py --day 203 --tag consciousplanet
```
