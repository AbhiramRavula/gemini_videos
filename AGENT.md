# AGENT.md — Project Guide & Operating Instructions for AI Agents

> **Read this file and [`PROGRESS.md`](PROGRESS.md) at the start of every session.**
> Whenever you make changes, generate new content, or advance reel production, **save your progress in the repository files** (especially [`PROGRESS.md`](PROGRESS.md)) before finishing.

---

## 1. What This Project Is

This repository is a **Save Soil Reel Content Plan & Excel Pipeline**. It organizes short-form video concepts, AI video / newspaper comic prompts, on-screen text overlays, key statistics, and Instagram captions aimed at raising awareness for the **Save Soil** movement.

### Core Pipeline
```text
Save Soil Reel Content Plan - Copy.md   (Raw 84-message Gemini brainstorming export)
        │
        ├──► part1.py  (DAYS_1_60:    60 entries — Days 1–60)
        ├──► part2.py  (DAYS_61_125:  65 entries — Days 61–125)
        ├──► part3.py  (DAYS_126_END: 72 entries — Days 126–155, 161–200, Bonus 1–2)
        └──► part4.py  (DAYS_201_220: 20 entries — Days 201–220 9:16 animated policy cartoons)
                │
                ▼
          build_excel.py  (Python stdlib OpenXML, CSV & Markdown generator + XML validator)
                │
                ├──► Save_Soil_Reel_Content_Plan.xlsx  (3 sheets: Content Calendar, Overview & Gaps, System Prompt & Tips)
                ├──► Save_Soil_Reel_Content_Plan.csv   (15-column Content Calendar table, UTF-8-SIG)
                ├──► Save_Soil_Reel_Content_Plan.md    (Readable Markdown mirror of all 3 sheets + full prompt cards)
                └──► scripts/generate_reels.py -> outputs/ready_to_post/ -> scripts/publish_instagram.py
```

---

## 2. File Inventory

- [`Save Soil Reel Content Plan - Copy.md`](Save%20Soil%20Reel%20Content%20Plan%20-%20Copy.md): Source transcript (1,956 lines, exported Nov 30, 2026). Treat as historical source reference unless explicitly asked to append to it.
- [`part1.py`](part1.py): Exports `DAYS_1_60` (60 dicts).
- [`part2.py`](part2.py): Exports `DAYS_61_125` (65 dicts).
- [`part3.py`](part3.py): Exports `DAYS_126_END` (72 dicts; Days `161–200` marked `"Posted"`).
- [`part4.py`](part4.py): Exports `DAYS_201_220` (20 dicts; 9:16 animated editorial cartoons sourced from `Source_documents/`, marked `"Script Ready"`).
- [`scripts/`](scripts/generate_reels.py): Automation scripts (`extract_pdf_facts.py`, `config.py`, `generate_reels.py`, `publish_instagram.py`) for PDF indexing, Veo 9:16 generation + `ffmpeg` overlay burn-in, and Instagram Graph API publishing.
- [`build_excel.py`](build_excel.py): Reads all four data modules, validates uniqueness of `day`, sorts numeric days (`1..220`) followed by non-integer bonus entries, extracts `On-Screen Text Overlay` and `Hashtags`, builds 3 worksheets, writes `Save_Soil_Reel_Content_Plan.xlsx`, parses every internal XML file to verify integrity, and exports synchronized `Save_Soil_Reel_Content_Plan.csv` and `Save_Soil_Reel_Content_Plan.md` mirrors.
- [`Save_Soil_Reel_Content_Plan.xlsx`](Save_Soil_Reel_Content_Plan.xlsx): Generated 3-sheet Excel deliverable (`107,498` bytes).
- [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv): Generated UTF-8-SIG CSV mirror of the `Content Calendar` sheet (`254,968` bytes) with `Day`, `Prompt`, `Caption` as Columns 1–3.
- [`Save_Soil_Reel_Content_Plan.md`](Save_Soil_Reel_Content_Plan.md): Generated Markdown mirror of all 3 sheets with a full 15-column Content Calendar table (`Day`, `Prompt`, `Caption` first) and copy-paste per-day cards (`574,588` bytes). Read this file (or `.csv` / `part*.py`) instead of trying to read `.xlsx` directly.
- [`README.md`](README.md): Human-readable project overview and quick-start guide.
- [`PROGRESS.md`](PROGRESS.md): Persistent progress tracker, backlog, and session log.

---

## 3. Data Schema (`part1.py`, `part2.py`, `part3.py`)

Each entry in `DAYS_1_60`, `DAYS_61_125`, and `DAYS_126_END` is a Python `dict` with the following keys:

| Key | Required | Description |
| --- | --- | --- |
| `day` | Yes | `int` (e.g., `1`–`190`) or `str` for bonus items (`"Bonus 1"`, `"Bonus 2"`). **Must be unique across all three files** (`build_excel.py` asserts uniqueness). |
| `phase` | Yes | Batch label, e.g. `"Core Foundation (Days 1–10)"`. Used to group rows in the `Overview & Gaps` sheet. |
| `theme` | Yes | Short title / concept name. |
| `hook` | Yes | Comic hook, uplifting twist, or scroll-stopping angle. |
| `style` | Yes | Visual style / format (e.g., `"Retro Newspaper Comic Strip"`, `"Raw Handheld POV Vlog"`). |
| `tone` | Yes | Emotional/narrative tone (e.g., `"Sarcastic / Systemic"`, `"Positive / Inspiring"`). |
| `pillar` | Yes | Core Save Soil pillar (e.g., `"Water Retention & Rivers"`, `"3–6% SOM / SOC Target"`, `"Agricultural Policy & Economics"`). |
| `region` | Yes | Target geography/context (e.g., `"Global"`, `"India"`, `"India (Rural)"`). |
| `prompt` | Yes | Full video or illustration generation prompt. Usually ends with `Text overlay: "..."` (which `extract_text_overlay()` parses automatically). |
| `caption` | Yes | Instagram caption including hashtags (`extract_hashtags()` pulls `#Tags` into the Hashtags column). |
| `stat` | Optional | Key statistic/fact shown in Column K (defaults to `"—"`). |
| `notes` | Optional | Production notes or voiceover scripts (defaults to `"—"`). |
| `status` | Optional | Production status string shown in Column N (defaults to `"Not Started"`). |
| `text_overlay_override` | Optional | Overrides regex parsing in `extract_text_overlay()` (used by `Bonus 1` and `Bonus 2` multi-scene packages). |

---

## 4. Creative & Brand Guidelines (When Generating New Reels)

If asked to write new prompts, fill missing days, or extend the calendar past Day 190, follow the project's established voice (also stored in Sheet 3 of the workbook and in [`Save Soil Reel Content Plan - Copy.md`](Save%20Soil%20Reel%20Content%20Plan%20-%20Copy.md)):

1. **Core Narrative:**
   - Soil is a living ecosystem, not inert "dirt."
   - Anchor solutions around the **3–6% Soil Organic Matter (SOM) / Soil Organic Carbon (SOC)** target to prevent soil extinction.
   - Connect soil health to climate/carbon sinks, food nutrition, water retention (`1% SOM ≈ 20,000 gallons/acre`), river revitalization, and citizen/policy action (~60% of habitable/agricultural land).
2. **Do Not Repeat Ideas:**
   - Before drafting new entries, inspect existing `theme`, `hook`, and `stat` values in `part1.py`, `part2.py`, and `part3.py` so concepts stay fresh.
3. **Match the Requested Format:**
   - **AI Video / 9:16 Reels:** Include framing, lighting, kinetic text overlays, audio/SFX cues, and voiceover scripts if multi-scene.
   - **Non-AI Human POV:** Emphasize raw handheld footage, natural lighting, real mic sounds (crunching dry soil vs. damp living earth, pouring water), and imperfect authentic delivery.
   - **Newspaper Comic / Editorial Cartoon:** Bold ink linework, clear visual gag/contrast, sharp punchline, and concise `Text overlay: "..."`.

---

## 5. Known Quirks & Source Audit Notes

Keep these existing facts in mind before refactoring or editing:

1. **Missing Days `156–160`:** The source markdown jumped directly from Day 155 (*The Urban Compost Alchemy*) to Day 161 (*The Bureaucratic Soil Red Tape*). Currently there are 215 numbered days (`1–155` and `161–220`) + 2 bonus packages = **217 entries**. Days `1–155` and `161–200` are marked `"Posted"` as reference baseline; Days `201–220` are `"Script Ready"`.
2. **Out-of-Order Source Batch (`141–150`):** Days `146–150` appeared before `141–145` in the source markdown; `build_excel.py` sorts all integer days numerically.
3. **Intentional Overlapping Concepts:** `141/146` (350% ROI), `142/149` (0.041 Pg C Forest Memory), and `143/150` (56% River Runoff) exist as parallel variations in the source and are intentionally retained.
4. **`Production Status` Field:** [`build_excel.py`](build_excel.py) reads `item.get("status", "Not Started")` for Column N (`Production Status`) across `.xlsx`, `.csv`, and `.md`. Set `"status"` on entries in `part1.py`–`part3.py` so status persists across rebuilds.
5. **Overview Strings & Source Filename:** [`build_excel.py`](build_excel.py) lines 323, 393, and 446 contain summary strings reflecting the current 187-entry inventory and refer to `Save Soil Reel Content Plan.md` (whereas the file in the repo is named `Save Soil Reel Content Plan - Copy.md`). If you add new days (e.g., filling 156–160 or adding 191+), update `phase_descriptions` and the summary/audit rows in `build_excel.py` accordingly.
6. **No External Packages:** `build_excel.py` uses Python's standard library only. Do not introduce `openpyxl`/`pandas` unless the user asks for it.

---

## 6. Standard Workflow for Editing Content

1. Read [`PROGRESS.md`](PROGRESS.md) to see current status and recent work.
2. Edit or add dictionary entries in [`part1.py`](part1.py), [`part2.py`](part2.py), or [`part3.py`](part3.py) (or add a new module and import it in [`build_excel.py`](build_excel.py)).
3. Run the generator & validator:
   ```bash
   python build_excel.py
   ```
4. Verify the output prints the expected total entry count and zero XML validation errors.
5. **Save your progress** in [`PROGRESS.md`](PROGRESS.md) (and update [`README.md`](README.md) / `AGENT.md` if counts, phases, or files changed).

---

## 7. Mandatory Progress-Saving Rule

**Never leave completed work undocumented.** After every meaningful task (adding days, fixing bugs, generating media/prompts, changing `build_excel.py`, or completing a review):

1. Update [`PROGRESS.md`](PROGRESS.md):
   - Update the **Current Baseline & Inventory** counts if entries or files changed.
   - Move completed items out of **Backlog / Open Tasks** and mark their status.
   - Append a dated entry under **Session Log** describing:
     - What was changed (exact file paths and day ranges).
     - Commands run and verification results (e.g., `python build_excel.py` output).
     - Any remaining issues or recommended next steps for the next agent.
2. **Mandatory Status Sync in Tables (Content Creation & Posting):** Whenever any action is performed regarding **content creation** (e.g., drafting scripts, generating videos/reels) or **posting/publishing** (e.g., uploading/posting to Instagram), **always update the entry in `Save_Soil_Reel_Content_Plan.csv` (the single source of truth) and run `python build_excel.py`** so that `Save_Soil_Reel_Content_Plan.xlsx` and `Save_Soil_Reel_Content_Plan.md` stay synchronized, in addition to recording it in [`PROGRESS.md`](PROGRESS.md).
3. **No Text Overlay Editing Required:** AI-generated videos do **not** need to be edited to add or burn in a text overlay for now; simply posting the raw AI-generated video is sufficient (use `--no-overlay` if running [`scripts/generate_reels.py`](scripts/generate_reels.py)).
4. **Continuous Video Generation, Cleanup, Cloud Sync & Quota-Reset Auto-Resume:** Before starting a local generation batch, run `git pull origin main` to fetch any `"Posted (IG)"` updates committed by GitHub Actions. Keep generating and downloading 3-video batches in Gemini Chat (`Portrait 9:16`) until the Gemini video quota limit is reached (drafting a fresh 10-day batch via `scripts/rag_content_planner.py draft-brief` + `check-unique` whenever fewer than `6` `Script Ready` entries remain). **Download and process one video at a time** immediately after each render completes using `python scripts/generate_reels.py --days <N> --from-latest-download` (never batch-match 3 downloads by timestamp), and skim `outputs/ready_to_post/day_<N>/preview.jpg` for visual/audio QA:
   - Delete the temporary Gemini chat(s) from the Gemini sidebar (`⋮` -> `Delete`) to keep the user's chat history clean.
   - Run `python scripts/sync_staged_release.py` to upload the new MP4s (and prune already-posted ones) on the `staged-reels` GitHub Release, then commit and push `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, and `PROGRESS.md` to `origin main` (`.xlsx` and `.md` are gitignored; `build_excel.py` regenerates them locally on demand) so the daily 7:00 AM IST GitHub Action stays up to date.
   When a quota-reset banner appears (e.g., *"Videos will be available again on <Date> at <Time>"*), immediately set a one-shot `schedule` timer for 1 minute after the reset time so generation resumes automatically.
