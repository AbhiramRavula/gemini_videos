# Save Soil Reel Content Plan & Generator

A structured short-form video (Instagram Reels / Shorts) content library and Excel workbook generator for the **Save Soil** movement.

This project transforms an 84-message Gemini ideation transcript into structured Python datasets and builds a formatted, filterable 3-sheet `.xlsx` production workbook using only the Python standard library.

---

## Project Overview

- **Core Mission:** Create viral, educational, and authentic reels centered on the **Save Soil** movement—connecting soil health (specifically the **3–6% Soil Organic Matter / Soil Organic Carbon** target) to climate change, food security, water retention, river revitalization, desertification, and agricultural policy.
- **Current Content Inventory:** **217 total reel entries** across **19 phases/batches**:
  - **215 numbered days:** Days `1–155` and Days `161–220` (*Days `156–160` were skipped in the original Gemini export; Days `1–155` & `161–200` are marked `Posted` as reference baseline; Days `201–220` are `Script Ready` 9:16 animated cartoon reels sourced from `Source_documents/`*).
  - **2 bonus viral packages:** `Bonus 1` (*Soil Is a Bank Account*) and `Bonus 2` (*The 1,000-Year Terra Preta & Biochar Secret*), including 9:16 multi-scene prompts and voiceover scripts.
- **Zero External Dependencies:** `build_excel.py` generates and validates OpenXML (`.xlsx`) files directly using Python's built-in `zipfile` and `xml.etree.ElementTree` modules.

---

## Repository Structure

| File | Purpose |
| --- | --- |
| [`Save Soil Reel Content Plan - Copy.md`](Save%20Soil%20Reel%20Content%20Plan%20-%20Copy.md) | Original 84-message exported Gemini brainstorming transcript (1,956 lines) containing raw prompts, captions, strategy notes, and system prompts. |
| [`part1.py`](part1.py) | Structured Python list `DAYS_1_60` (**60 entries**: Days 1–60 — AI video foundations, 2026 urgency hooks, non-AI POV/sensory experiments, and start of satirical newspaper comics). |
| [`part2.py`](part2.py) | Structured Python list `DAYS_61_125` (**65 entries**: Days 61–125 — satirical & uplifting newspaper comics, global traditional practices, river/water sponge series, and India-specific agriculture & policy). |
| [`part3.py`](part3.py) | Structured Python list `DAYS_126_END` (**72 entries**: Days 126–155, Days 161–200, plus `Bonus 1` and `Bonus 2`). |
| [`part4.py`](part4.py) | Structured Python list `DAYS_201_220` (**20 entries**: Days 201–220 — 9:16 animated editorial cartoon reels sourced from `Source_documents/` Asia & Global Policy Drafts, with IG/YT Shorts/X copy). |
| [`scripts/`](scripts/generate_reels.py) | Automation pipeline: `extract_pdf_facts.py` (PDF digest), `generate_reels.py` (Veo 9:16 + `ffmpeg` caption overlay + staging), and `publish_instagram.py` (bundle validator + Instagram Graph API publisher). |
| [`build_excel.py`](build_excel.py) | Consolidates `part1.py`, `part2.py`, and `part3.py`, sorts entries, extracts text overlays and hashtags, and builds + XML-validates `Save_Soil_Reel_Content_Plan.xlsx`, `Save_Soil_Reel_Content_Plan.csv`, and `Save_Soil_Reel_Content_Plan.md`. |
| [`Save_Soil_Reel_Content_Plan.xlsx`](Save_Soil_Reel_Content_Plan.xlsx) | Compiled 3-sheet Excel workbook ready for production tracking and filtering. |
| [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) | UTF-8-SIG CSV export of the full 15-column `Content Calendar` table (for spreadsheet viewers, CSV IDE extensions, and agents). |
| [`Save_Soil_Reel_Content_Plan.md`](Save_Soil_Reel_Content_Plan.md) | Human- and agent-readable Markdown mirror of all 3 workbook sheets (overview tables, guidelines, quick-reference calendar table, and full prompts/captions). |
| [`AGENT.md`](AGENT.md) | Agent onboarding guide, data schema, editing rules, known source quirks, and mandatory progress-saving instructions. |
| [`PROGRESS.md`](PROGRESS.md) | Persistent project status, phase inventory, open backlog, and session-by-session progress log. |

---

## Excel Workbook Sheets (`Save_Soil_Reel_Content_Plan.xlsx`)

1. **`Content Calendar`** — Frozen header row and AutoFilter across 15 columns (with `Day`, `Prompt`, and `Caption` first):
   `Day`, `Prompt`, `Caption`, `Theme / Concept`, `Phase / Batch`, `Sarcastic Comic Hook / Uplifting Twist`, `Visual Style / Format`, `Tone / Angle`, `Core Save Soil Pillar`, `Region / Context`, `On-Screen Text Overlay`, `Key Stat / Fact`, `Hashtags`, `Production Status`, `Notes`.
2. **`Overview & Gaps`** — Reel counts by phase/batch, breakdown by Core Save Soil Pillar, and a source document audit detailing missing/out-of-order/overlapping days.
3. **`System Prompt & Tips`** — Reusable brand-voice system prompt, AI video consistency tips, "Non-AI" authenticity rules, virality guidelines, and policy counter-arguments.

---

## Quick Start

### Prerequisites
- Python 3.x (tested with Python 3.12 bytecode present in `__pycache__/`; uses standard library only).

### Rebuild the Exports (`.xlsx`, `.csv`, `.md`)
After editing `part1.py`, `part2.py`, or `part3.py`, regenerate `Save_Soil_Reel_Content_Plan.xlsx`, `Save_Soil_Reel_Content_Plan.csv`, and `Save_Soil_Reel_Content_Plan.md` by running:

```bash
python build_excel.py
```

The script validates every XML file inside the generated `.xlsx` archive, exports the synchronized CSV and Markdown views, and prints the total exported row count. (If the `.xlsx` file is currently open in Excel, the script warns and still refreshes `.csv` and `.md`.)

### Generate & Stage 9:16 Cartoon Reels (`Veo` + `ffmpeg`)
1. Copy [`.env.example`](.env.example) to `.env` and add your `GEMINI_API_KEY` (and optional Meta Graph API credentials).
2. Test locally without spending API quota:
   ```bash
   python scripts/generate_reels.py --days 201 --dry-run
   python scripts/publish_instagram.py --day 201 --dry-run
   ```
3. Generate real 9:16 reels and stage `outputs/ready_to_post/day_<N>/`:
   ```bash
   python scripts/generate_reels.py --days 201-205
   python scripts/publish_instagram.py --day 201
   ```

---

## Tracking Progress

Project milestones, known gaps (such as filling Days `156–160` or tracking reel production status), and session updates are persisted in [`PROGRESS.md`](PROGRESS.md). If you are an AI agent working in this repository, read [`AGENT.md`](AGENT.md) and [`PROGRESS.md`](PROGRESS.md) first and update [`PROGRESS.md`](PROGRESS.md) before ending your session.
