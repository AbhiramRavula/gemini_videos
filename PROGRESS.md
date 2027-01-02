# Project Progress Tracker

This file is the persistent memory for humans and AI agents working on the **Save Soil Reel Content Plan & Generator**.
Update this file at the end of every work session so no context or progress is lost.

---

## 1. Current Baseline & Inventory

- **Last Updated:** 2027-01-02
- **Total Structured Entries:** **327** (`327` numbered days; `Save_Soil_Reel_Content_Plan.csv` is single source of truth; former `Bonus 1–2` promoted to `Days 301–302`)
  - [`part1.py`](archive/part1.py): `60` entries (Days `1–60` — `Posted`)
  - [`part2.py`](archive/part2.py): `65` entries (Days `61–125` — `Posted`)
  - [`part3.py`](archive/part3.py): `70` entries (Days `126–155`, Days `161–200` — `Posted`)
  - CSV Days `201–332`: `132` entries (Days `201–221` — `Posted (IG)`; Days `222–329` — `Video Generated` [Days 324–329 are 30s 3-scene stories]; Days `330–332` — `Script Ready` 9:16 animated editorial cartoons from `Source_documents/` & `infographic_facts.json`)
- **Compiled Outputs (Local via `build_excel.py`, `.gitignore`d):**
  - `Save_Soil_Reel_Content_Plan.xlsx` (`171,111` bytes, 3 sheets)
  - [`Save_Soil_Reel_Content_Plan.csv`](Save_Soil_Reel_Content_Plan.csv) (`444,339` bytes, 15-column `Content Calendar` CSV mirror, UTF-8-SIG; `Day`, `Prompt`, `Caption` first)
  - `Save_Soil_Reel_Content_Plan.md` (`986,590` bytes, Markdown mirror)
- **Production Status (Reels Filmed/Generated/Posted):** `216 / 327` marked `Posted` / `Posted (IG)` (`Days 1–155`, `161–221`), `108 / 327` `Video Generated` (`Days 222–329` in `result_videos/`), `3 / 327` `Script Ready` (`Days 330–332`).

---

## 2. Phase / Batch Inventory Status

| Phase / Batch                                          | Entries   | Data Source                       | Workbook Exported        | Reel Production                                     |
| ------------------------------------------------------ | --------- | --------------------------------- | ------------------------ | --------------------------------------------------- |
| Core Foundation (Days 1–10)                            | 10        | `part1.py`                        | Yes                      | Posted                                              |
| Data & Policy Deep-Dive (Days 11–15)                   | 5         | `part1.py`                        | Yes                      | Posted                                              |
| Viral Relatable Hooks (Days 16–20)                     | 5         | `part1.py`                        | Yes                      | Posted                                              |
| 2026 Milestones & Urgency (Days 21–25)                 | 5         | `part1.py`                        | Yes                      | Posted                                              |
| Real-World Solutions & Trends (Days 26–30)             | 5         | `part1.py`                        | Yes                      | Posted                                              |
| Non-AI Human POV & Experiments (Days 31–50)            | 20        | `part1.py`                        | Yes                      | Posted                                              |
| Satirical Newspaper Comic (Days 51–75)                 | 25        | `part1.py` / `part2.py`           | Yes                      | Posted                                              |
| Positive & Uplifting Comic (Days 76–95)                | 20        | `part2.py`                        | Yes                      | Posted                                              |
| Global Traditional & Policy Solutions (Days 96–110)    | 15        | `part2.py`                        | Yes                      | Posted                                              |
| River Revitalization & Water Sponge (Days 111–115)     | 5         | `part2.py`                        | Yes                      | Posted                                              |
| India-Specific Agriculture & Policy (Days 116–125)     | 10        | `part2.py`                        | Yes                      | Posted                                              |
| Funny & Informative Science Satire (Days 126–140)      | 15        | `part3.py`                        | Yes                      | Posted                                              |
| Policy-Backed Data & Economics (Days 141–150)          | 10        | `part3.py`                        | Yes                      | Posted                                              |
| Waste-to-Soil & Urban Loops (Days 151–155)             | 5         | `part3.py`                        | Yes                      | Posted                                              |
| _Days 156–160_                                         | _0 (Gap)_ | _Missing in source_               | _Documented in Overview_ | —                                                   |
| Global Policy, Carbon & Micro-Heroes (Days 161–180)    | 20        | `part3.py`                        | Yes                      | Posted                                              |
| Untapped Science & Policy Narratives (Days 181–190)    | 10        | `part3.py`                        | Yes                      | Posted                                              |
| Untapped Soil, Food & Policy Angles (Days 191–200)     | 10        | `part3.py`                        | Yes                      | Posted                                              |
| Global & Asia Policy Cartoon Reels (Days 201–220)      | 20        | `part4.py`                        | Yes                      | 20 Posted (`201–220`)                               |
| Global Policy & Regional Soil Insights (Days 221–230)  | 10        | `part4.py`                        | Yes                      | 1 Posted (`221`), 9 Generated (`222–230`)           |
| Farmer Practices & Regional Policy Wins (Days 231–240) | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`231–240`)                            |
| Creative Formats & Farmer Case Studies (Days 241–250)  | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`241–250`)                            |
| Global Practices & Anti-Slop Series (Days 251–260)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`251–260`)                            |
| Global Practices & Anti-Slop Series (Days 261–270)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`261–270`)                            |
| Global Practices & Anti-Slop Series (Days 271–280)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`271–280`)                           |
| Global Practices & Anti-Slop Series (Days 281–290)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`281–290`)                               |
| Global Practices & Anti-Slop Series (Days 291–302)     | 12        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 12 Generated (`291–302`)                                |
| Global Practices & Anti-Slop Series (Days 303–312)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`303–312`)                               |
| Global Practices & Anti-Slop Series (Days 313–322)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 10 Generated (`313–322`)                               |
| Global Practices & Anti-Slop Series (Days 323–332)     | 10        | `Save_Soil_Reel_Content_Plan.csv` | Yes                      | 7 Generated (`323`, `324–329` [30s]), 3 Ready (`330–332`) |
| Bonus Production Reels (Viral 9:16 Packages)           | 0         | `part3.py` -> CSV                 | Yes                      | Promoted to `Days 301–302` (Season 4 Parts 2–3)     |

---

## 3. Known Gaps & Backlog

- [ ] **Fill Missing Days `156–160`:** Five-day gap exists between Day 155 and Day 161 in the original source export.
- [x] **Persist `Production Status` in Source Data:** Updated `build_excel.py` to read `item.get("status", "Not Started")` so adding `"status"` to entries in `part1.py`–`part3.py` preserves production progress across rebuilds.
- [x] **Export Human- & Agent-Readable CSV and Markdown Mirrors:** Updated `build_excel.py` to generate `Save_Soil_Reel_Content_Plan.csv` and `Save_Soil_Reel_Content_Plan.md` alongside the `.xlsx`.
- [ ] **Align Source Filename Reference (Optional Cleanup):** `build_excel.py` mentions `Save Soil Reel Content Plan.md`, while the workspace file is named `Save Soil Reel Content Plan - Copy.md`.
- [x] **Automate 9:16 Video Generation & Staging Pipeline:** Built `scripts/extract_pdf_facts.py`, `scripts/config.py`, `scripts/generate_reels.py` (Veo 9:16 + `ffmpeg` overlay burn-in), and `scripts/publish_instagram.py` (bundle validator + Instagram Graph API publisher).
- [ ] **Generate Remaining Reels (`Days 207–220`):** Gemini Plus video quota resets **Dec 14 at 5:15 PM IST** (~3 videos per reset window). Run in batches of 3 per fresh Gemini chat (`207–209`, `210–212`, etc.) and process via `scripts/generate_reels.py --from-raw`.

---

## 4. Session Log

### 2027-01-02 (Session 69) — Single-Chat 30s Day 329 Story Reel
- **Summary:** Rewrote **Day 329** (*30s Special (S9 Part 5/5): Raju Kaka's 1.7x Carbon Formula*) into a continuous 3-scene screenplay, generated all 3 scenes inside ONE `New chat` (`10.03s -> 20.03s -> 30.04s` native extension), verified `result_videos/day_329.mp4` (`720x1280 | 30.0s | luma=152.5 | motion_mad=53.06 | audio=-21.2dB`, `0` duplicates), and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 330** (*Raju Kaka's 18°C Tropical Rule*) as a 3-scene **30s** story, generate all 3 scenes in one single chat after the ~6-hour quota reset window, and sync to `staged-reels`.

### 2027-01-02 (Session 68) — Day 221 Auto-Posted & Single-Chat 30s Day 328 Story Reel
- **Summary:** Pulled **Day 221**'s automated 7:15 AM IST Instagram publish (`5d3c14f`). Tested **single-chat 3-scene generation** for **Day 328** (*30s Special (S9 Part 4/5): Raju Kaka's Domino Chain Warning*) in ONE `New chat`: Gemini natively extended `10.03s -> 20.03s -> 30.04s` with continuous character & scene state. Verified `result_videos/day_328.mp4` (`720x1280 | 30.0s | luma=142.4 | motion_mad=29.11 | audio=-18.3dB`, `0` duplicates) and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 329** (*Raju Kaka's 1.7x Carbon Formula*) as a 3-scene **30s** story, generate all 3 scenes in one single chat after the ~6-hour quota reset window, and sync to `staged-reels`.

### 2027-01-01 (Session 67) — Generated & Stitched 30s Day 327 Story Reel
- **Summary:** Generated all 3 scenes of **Day 327** (*30s Special (S9 Part 3/5): Raju Kaka's 34-Soil Puzzle*) in separate fresh `New chat` sessions, stitched them into `result_videos/day_327.mp4` (`1080x1920 | 30.07s | luma=151.6 | motion_mad=53.43 | audio=-20.5dB`, `0` duplicates), and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 328** (*Raju Kaka's Domino Chain Warning*) as a 3-scene **30s** story, generate all 3 scenes after the ~6-hour quota reset window, and stitch via `--stitch-parts`.

### 2027-01-01 (Session 66) — Generated & Stitched 30s Day 326 Story Reel
- **Summary:** Rewrote **Day 326** (*30s Special (S9 Part 2/5): Raju Kaka's Desert Tomato Trick*) into a continuous 3-scene screenplay, generated all 3 scenes in separate fresh `New chat` sessions, stitched them into `result_videos/day_326.mp4` (`1080x1920 | 30.07s | luma=151.8 | motion_mad=92.38 | audio=-21.5dB`, `0` duplicates), and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 327** (*Raju Kaka's 34-Soil Puzzle*) as a 3-scene **30s** story, generate all 3 scenes after the ~6-hour quota reset window, and stitch via `--stitch-parts`.

### 2027-01-01 (Session 65) — Day 220 Auto-Posted & Generated/Stitched 30s Day 325 Story Reel
- **Summary:** Pulled **Day 220**'s automated 7:15 AM IST Instagram publish (`939a188`), rewrote **Day 325** (*30s Special (S9 Part 1/5): Raju Kaka's Climate-Fund Key*) into a continuous 3-scene screenplay, generated all 3 scenes in separate fresh `New chat` sessions, stitched them into `result_videos/day_325.mp4` (`1080x1920 | 30.07s | luma=140.8 | motion_mad=51.74 | audio=-20.2dB`, `0` duplicates), and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 326** as a 3-scene **30s** story, generate all 3 scenes after the ~6-hour quota reset window, and stitch via `--stitch-parts`.

### 2026-12-31 (Session 64) — First 3-Scene 30s Story Reel (`Day 324`)
- **Summary:** Added `--save-part <1|2|3>` and `--stitch-parts` to `scripts/generate_reels.py` (`ad910b8`), rewrote **Day 324** (*30s Special (S8 Finale): Raju Kaka's 27-Nation Red-Alert Map*) into a continuous 3-scene screenplay (`[Scene 1]` Hook → `[Scene 2]` Plow & Spray Cause → `[Scene 3]` Green Worm Recovery), generated all 3 scenes in separate fresh `New chat` sessions, stitched them into `result_videos/day_324.mp4` (`1080x1920 | 30.07s | luma=115.7 | motion_mad=88.75 | audio=-21.6dB`, `0` duplicates), and uploaded to `staged-reels`.
- **Next Steps:** Rewrite **Day 325** as a 3-scene **30s** story, generate all 3 scenes after the ~6-hour quota reset window, and stitch via `--stitch-parts`.

### 2026-12-31 (Session 63) — Day 219 Auto-Posted, Drafted Days 323–332 & Generated/Synced Days 321–323
- **Summary:** Pulled **Day 219**'s automated 7:15 AM IST Instagram publish (`860e4ee`). Drafted, linted (`Lint issues: []`), and appended **Days 323–332** (Raju Kaka Season 8 Parts 4–5 + Season 9 + Season 10 Parts 1–3 from `infographic_facts.json`, `Practices.csv`, and Regional Policy PDFs). Generated **Days 321–323** in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_321.mp4`–`day_323.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_321.mp4`..`day_323.mp4` & `outputs/ready_to_post/day_321`..`day_323` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `327` entries (`214` `Posted`/`Posted (IG)`, `104` `Video Generated` `Days 220–323`, `9` `Script Ready` `Days 324–332`).
- **Next Steps:** Generate **Days 324–326** after the ~6-hour quota reset window.

### 2026-12-30 (Session 62) — Generated & Synced Days 318–320 (Raju Kaka Seasons 7–8)
- **Summary:** Generated **Days 318–320** (Raju Kaka Season 7 Parts 4–5 + Season 8 Opener) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_318.mp4`–`day_320.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_318.mp4`..`day_320.mp4` & `outputs/ready_to_post/day_318`..`day_320` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `317` entries (`213` `Posted`/`Posted (IG)`, `102` `Video Generated` `Days 219–320`, `2` `Script Ready` `Days 321–322`).
- **Next Steps:** Draft **Days 323–332** via `rag_content_planner.py` and generate **Days 321–323** after the ~6-hour quota reset window.

### 2026-12-30 (Session 61) — Generated & Synced Days 315–317 (Raju Kaka Season 7)
- **Summary:** Generated **Days 315–317** (Raju Kaka Season 7 Parts 1–3) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_315.mp4`–`day_317.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_315.mp4`..`day_317.mp4` & `outputs/ready_to_post/day_315`..`day_317` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `317` entries (`213` `Posted`/`Posted (IG)`, `99` `Video Generated` `Days 219–317`, `5` `Script Ready` `Days 318–322`).
- **Next Steps:** Generate **Days 318–320** after the ~6-hour quota reset window.

### 2026-12-30 (Session 60) — Day 218 Auto-Posted, Drafted Days 313–322 & Generated/Synced Days 312–314
- **Summary:** Pulled **Day 218**'s automated 7:15 AM IST Instagram publish (`a5dbba2`). Drafted, linted (`Lint issues: []`), and appended **Days 313–322** (Raju Kaka Season 6 Parts 4–5 + Season 7 + Season 8 Parts 1–3 from `Practices.csv` & Regional Policy PDFs). Generated **Days 312–314** in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_312.mp4`–`day_314.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_312.mp4`..`day_314.mp4` & `outputs/ready_to_post/day_312`..`day_314` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `317` entries (`213` `Posted`/`Posted (IG)`, `96` `Video Generated` `Days 219–314`, `8` `Script Ready` `Days 315–322`).
- **Next Steps:** Generate **Days 315–317** after the ~6-hour quota reset window.

### 2026-12-29 (Session 59) — Generated & Synced Days 309–311 (Raju Kaka Seasons 5–6)
- **Summary:** Generated **Days 309–311** (Raju Kaka Season 5 Finale + Season 6 Parts 1–2) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_309.mp4`–`day_311.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_309.mp4`..`day_311.mp4` & `outputs/ready_to_post/day_309`..`day_311` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `307` entries (`212` `Posted`/`Posted (IG)`, `94` `Video Generated` `Days 218–311`, `1` `Script Ready` `Day 312`).
- **Next Steps:** Draft **Days 313–322** via `rag_content_planner.py` and generate **Days 312–314** after the ~6-hour quota reset window.

### 2026-12-29 (Session 58) — Day 217 Auto-Posted & Generated/Synced Days 306–308
- **Summary:** Pulled **Day 217**'s automated 7:15 AM IST Instagram publish (`b05d8d3`). Generated **Days 306–308** (Raju Kaka Season 5 Parts 2–4) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_306.mp4`–`day_308.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_306.mp4`..`day_308.mp4` & `outputs/ready_to_post/day_306`..`day_308` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `307` entries (`212` `Posted`/`Posted (IG)`, `91` `Video Generated` `Days 218–308`, `4` `Script Ready` `Days 309–312`).
- **Next Steps:** Generate **Days 309–311** after the ~6-hour quota reset window.

### 2026-12-28 (Session 57) — Generated & Synced Days 303–305 (Raju Kaka Seasons 4–5)
- **Summary:** Generated **Days 303–305** (Raju Kaka Season 4 Parts 4–5 + Season 5 Opener) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_303.mp4`–`day_305.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_303.mp4`..`day_305.mp4` & `outputs/ready_to_post/day_303`..`day_305` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `307` entries (`211` `Posted`/`Posted (IG)`, `89` `Video Generated` `Days 217–305`, `7` `Script Ready` `Days 306–312`).
- **Next Steps:** Generate **Days 306–308** after the ~6-hour quota reset window.

### 2026-12-28 (Session 56) — Drafted & Linted Days 303–312 (Raju Kaka Seasons 4–6)

- **Summary:** Drafted, linted (`Lint issues: []`), and appended **Days 303–312** (Raju Kaka Season 4 Parts 4–5, Season 5 Parts 1–5, Season 6 Parts 1–3 from `Practices.csv`) to `Save_Soil_Reel_Content_Plan.csv` (`307` total entries), and rebuilt `Save_Soil_Reel_Content_Plan.xlsx` & `.md`.
- **Next Steps:** Once Chrome remote debugging is active (`chrome://inspect/#remote-debugging`), generate **Days 303–305** in fresh `New chat` sessions.

### 2026-12-28 (Session 55) — Day 216 Auto-Posted & Generated/Synced Days 300–302

- **Summary:** Pulled **Day 216**'s automated 7:15 AM IST Instagram publish (`2a20a43`). Generated **Days 300–302** (Raju Kaka Season 4 Parts 1–3, including promoted Bonus 1–2) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_300.mp4`–`day_302.mp4` to `staged-reels`. All **297** planned entries are now `Posted` (`211`) or `Video Generated` (`86`).
- **Files Produced / Updated:**
  - `result_videos/day_300.mp4`..`day_302.mp4` & `outputs/ready_to_post/day_300`..`day_302` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `297` entries (`211` `Posted`/`Posted (IG)`, `86` `Video Generated` `Days 217–302`, `0` `Script Ready`).
- **Next Steps:** Draft **Days 303–312** via `rag_content_planner.py` and generate **Days 303–305** after the ~6-hour quota reset window.

### 2026-12-27 (Session 54) — Generated/Synced Days 297–299, LinkedIn Kit & IG `--analytics`

- **Summary:** Generated **Days 297–299** (Raju Kaka Season 3 Parts 3–5) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default) and synced `day_297.mp4`–`day_299.mp4` to `staged-reels`. Also added `--analytics` to `scripts/publish_instagram.py` (`Day 202`: `260` likes, `Day 207`: `106` likes), created `LINKEDIN_POST.md` (Option A + architecture diagrams + carousel blueprint), and generated `assets/ai_reels_stack_meme_infographic.jpg`.
- **Files Produced / Updated:**
  - `result_videos/day_297.mp4`..`day_299.mp4` & `outputs/ready_to_post/day_297`..`day_299` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `297` entries (`210` `Posted`/`Posted (IG)`, `84` `Video Generated` `Days 216–299`, `3` `Script Ready` `Days 300–302`).
- **Next Steps:** Generate **Days 300–302** after the ~6-hour quota reset window (and draft **Days 303+**).

### 2026-12-27 (Session 53) — Promoted `Bonus 1` & `Bonus 2` into `Days 301–302`

- **Summary:** `Bonus 1` (_Soil Is a Bank Account_) and `Bonus 2` (_The 1,000-Year Terra Preta & Biochar Secret_) were skipped by `generate_reels.py`, `sync_staged_release.py`, and `publish_instagram.py` because their `Day` values were non-integer strings and their status was `Not Started`. Converted both into numbered **Days 301–302** (Raju Kaka Season 4 Parts 2–3) with `Script Ready` status, 10s `[0-2s]/[2-6s]/[6-8s]` prompts, `Dialogue:`, `SFX:`, and `<=9`-word overlays, and rebuilt `Save_Soil_Reel_Content_Plan.xlsx` & `.md`.

### 2026-12-27 (Session 52) — Day 215 Auto-Posted & Generated/Synced Days 294–296

- **Summary:** Pulled **Day 215**'s automated 7:15 AM IST Instagram publish (`74ffccc`). Generated **Days 294–296** (Raju Kaka Season 2 Finale + Season 3 Parts 1–2) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_294.mp4`–`day_296.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_294.mp4`..`day_296.mp4` & `outputs/ready_to_post/day_294`..`day_296` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `297` entries (`210` `Posted`/`Posted (IG)`, `81` `Video Generated` `Days 216–296`, `4` `Script Ready` `Days 297–300`).
- **Next Steps:** Generate **Days 297–299** after the ~6-hour quota reset window.

### 2026-12-26 (Session 51) — Generated/Synced Days 291–293 & Added `--stitch` Mode

- **Summary:** Added `--stitch` mode (`stitch_videos_with_ffmpeg()`) to `scripts/generate_reels.py` for 30s multi-clip reels (`3a0a3e2`). Generated **Days 291–293** (Raju Kaka Season 2 Parts 2–4) in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_291.mp4`–`day_293.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_291.mp4`..`day_293.mp4` & `outputs/ready_to_post/day_291`..`day_293` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `297` entries (`209` `Posted`/`Posted (IG)`, `79` `Video Generated` `Days 215–293`, `7` `Script Ready` `Days 294–300`).
- **Next Steps:** Generate **Days 294–296** after the ~6-hour quota reset window.

### 2026-12-26 (Session 50) — Drafted Days 291–300 & Generated/Synced Days 288–290

- **Summary:** Pulled **Day 214**'s automated 7:15 AM IST Instagram publish (`ed32de1`), drafted & linted **Days 291–300** (`10/10` passed `check-unique` + `lint-batch`, including Season 2 Parts 2–5, Season 3 Visual Soil Atlas from `infographic_facts.json`, and Season 4 Part 1), generated **Days 288–290** in separate fresh `New chat` sessions (`Portrait 9:16`, frozen `PROTAGONIST_DESCRIPTOR`, overlay-free default), deleted each temporary chat immediately, and synced `day_288.mp4`–`day_290.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_288.mp4`..`day_290.mp4` & `outputs/ready_to_post/day_288`..`day_290` — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `297` entries (`209` `Posted`/`Posted (IG)`, `76` `Video Generated` `Days 215–290`, `10` `Script Ready` `Days 291–300`).
- **Next Steps:** Generate **Days 291–293** after the ~6-hour quota reset window.

### 2026-12-25 (Session 49) — Multimodal Infographic RAG & Generated Raju Kaka Season 1 Parts 1–3 (`Days 285–287`)

- **Summary:** Extracted 13 unique visual infographic/map cards into `Source_documents/infographic_facts.json` and wired `source_type="infographic"` into `scripts/rag_content_planner.py` (`3,603` total chunks). Generated and verified **Days 285–287** (**Raju Kaka Season 1, Parts 1–3**) in separate fresh `New chat` sessions (`10.0s` each, frozen `PROTAGONIST_DESCRIPTOR`, native `Dialogue:`, default top-hook overlay), and uploaded `day_285.mp4`–`day_287.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `Source_documents/infographic_facts.json`, `scripts/rag_content_planner.py`, `AGENT.md`, `README.md`.
  - `result_videos/day_285.mp4`..`day_287.mp4` & `outputs/ready_to_post/day_285`..`day_287` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `287` entries (`74` `Video Generated` `Days 214–287`, `3` `Script Ready` `Days 288–290`).
- **Next Steps:** Draft **Days 291–300** (including `--source-type infographic` facts + **Raju Kaka Season 2**) and generate **Days 288–290** at the next quota reset (~**9:47 PM IST** today).

### 2026-12-25 (Session 48) — Serialized "Raju Kaka" Protagonist & Algorithm Upgrades (`Days 285–290`)

- **Summary:** Audited `Days 201–290` + Instagram Reels algorithm + Veo 3 character-consistency workflow, cancelled `task-1673`, generated **Raju Kaka**'s Master Character Sheet (`assets/raju_kaka_character_sheet.jpg`), upgraded `scripts/rag_content_planner.py` for 5-episode serialized arcs (`PROTAGONIST_DESCRIPTOR`, `EPISODE_ARCS`, `Dialogue:`, `<=9`-word hook overlay, CTA lint), enabled `ffmpeg` top-hook overlay by default in `scripts/generate_reels.py`, and rewrote **Days 285–290** into **Season 1 ("Raju Kaka's 1-Acre Soil Revival", Parts 1–5)** + **Season 2 Part 1**.
- **Verification:** `python scripts/rag_content_planner.py lint-batch` (`6/6` passed) and `python scripts/generate_reels.py --days 285 --dry-run` (`1080x1920`, top-hook overlay burned cleanly).
- **Next Steps:** Generate **Days 285–287** (attaching `assets/raju_kaka_character_sheet.jpg` in each fresh `New chat`) whenever ready.

### 2026-12-25 (Session 47) — Day 213 Auto-Posted & Generated/Synced Days 282–284

- **Summary:** Pulled **Day 213**'s Instagram publish (`2e63a4b`), generated and verified **Days 282–284** (`10.0s` each in separate fresh `New chat` sessions, `Create video` -> `Portrait 9:16`), deleted each temporary chat immediately, and uploaded `day_282.mp4`–`day_284.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_282.mp4`..`day_284.mp4` & `outputs/ready_to_post/day_282`..`day_284` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `287` entries (`71` `Video Generated` `Days 214–284`, `6` `Script Ready` `Days 285–290`).
- **Next Steps:** Resume with **Days 285–287** at the next quota reset (~**3:38 PM IST** today).

### 2026-12-24 (Session 46) — Generated & Synced Days 279–281

- **Summary:** Generated and verified **Days 279–281** (`10.0s` each in separate fresh `New chat` sessions, `Create video` -> `Portrait 9:16`), deleted each temporary chat immediately, and uploaded `day_279.mp4`–`day_281.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_279.mp4`..`day_281.mp4` & `outputs/ready_to_post/day_279`..`day_281` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `287` entries (`69` `Video Generated` `Days 213–281`, `9` `Script Ready` `Days 282–290`).
- **Next Steps:** Resume with **Days 282–284** at the next quota reset.

### 2026-12-24 (Session 45) — Day 212 Auto-Posted (7:15 AM IST), Drafted Days 281–290 & Generated Days 277–278

- **Summary:** Pulled **Day 212**'s `7:15 AM IST` `cron-job.org` Instagram publish (`b3f86af`), drafted **Days 281–290** via `rag_content_planner.py`, generated and verified **Days 277–278** (`10.0s` each in separate fresh `New chat` sessions), uploaded `day_277.mp4`–`day_278.mp4` to `staged-reels`, and armed a 2-hour retry timer after **Day 279** stalled >4 min.
- **Files Produced / Updated:**
  - `result_videos/day_277.mp4`..`day_278.mp4` & `outputs/ready_to_post/day_277`..`day_278` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`motion_mad`: `77.75`, `44.11`; `audio`: `-16.5dB`, `-36.6dB`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `287` entries (`66` `Video Generated` `Days 213–278`, `12` `Script Ready` `Days 279–290`).
- **Next Steps:** Retry **Days 279–281** at the 2-hour timer (`task-1590`, ~**8:12 PM IST**).

### 2026-12-23 (Session 44) — Generated & Synced Days 274–276

- **Summary:** Recovered **Day 274** and generated **Days 275–276** in separate fresh `New chat` sessions (`10.0s` each, `Create video` -> `Portrait 9:16`), deleted each temporary chat immediately, and uploaded `day_274.mp4`–`day_276.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_274.mp4`..`day_276.mp4` & `outputs/ready_to_post/day_274`..`day_276` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`10.0s` each, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `277` entries (`65` `Video Generated` `Days 212–276`, `4` `Script Ready` `Days 277–280`).
- **Next Steps:** Draft **Days 281–290** via `rag_content_planner.py` (`< 6` `Script Ready` remain) and generate **Days 277–279** at the next quota reset.

### 2026-12-23 (Session 43) — Generated & Synced Day 273

- **Summary:** Generated and verified **Day 273** (`10.0s`, `motion_mad=42.12`, `audio=-24.8dB`) in a fresh `New chat` and uploaded `day_273.mp4` to `staged-reels`. **Day 274** (`https://gemini.google.com/app/f23b2bfef6a94427`) was interrupted when Chrome disconnected.
- **Files Produced / Updated:**
  - `result_videos/day_273.mp4` & `outputs/ready_to_post/day_273` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reel (`0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `277` entries (`62` `Video Generated` `Days 212–273`, `7` `Script Ready` `Days 274–280`).
- **Next Steps:** Reconnect Chrome, check `https://gemini.google.com/app/f23b2bfef6a94427` for **Day 274**, and continue with **Day 275**.

### 2026-12-23 (Session 42) — Day 211 Auto-Posted (7:15 AM IST), Generated Days 270–272 & Fixed Chat-Extension Guard

- **Summary:** Pulled **Day 211**'s `7:15 AM IST` `cron-job.org` Instagram publish (`ef6d4c3`), generated **Days 270–272**, caught and trimmed chat-extended clips (**Days 269, 271, 272** trimmed to final `10.0s` and replaced on `staged-reels` via `--clobber`), added a `duration > 12.5s` rejection guard in `scripts/generate_reels.py`, and updated `AGENT.md` / `README.md` / `FLAWS_AND_SOLUTIONS.md` to require 1 fresh `New chat` per video.
- **Files Produced / Updated:**
  - `result_videos/day_270.mp4`..`day_272.mp4` & `outputs/ready_to_post/day_270`..`day_272` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `277` entries (`61` `Video Generated` `Days 212–272`, `8` `Script Ready` `Days 273–280`).
- **Next Steps:** Resume with **Days 273–275** at the next quota reset (~**3:20 PM IST** today).

### 2026-12-22 (Session 41) — Drafted Days 271–280 & Generated/Synced Days 267–269

- **Summary:** Drafted **Days 271–280** via `scripts/rag_content_planner.py draft-brief` + `check-unique` + `lint-batch` (`10/10` passed), generated and verified **Days 267–269** (`--from-latest-download`, `Create video` -> `Portrait 9:16`), deleted the temporary Gemini chat, synced `day_267.mp4`–`day_269.mp4` to `staged-reels`, and armed a one-shot timer for **8:16 PM IST** today (quota resets **Dec 22 at 8:15 PM IST**).
- **Files Produced / Updated:**
  - `result_videos/day_267.mp4`..`day_269.mp4` & `outputs/ready_to_post/day_267`..`day_269` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`motion_mad`: `23.75`, `42.11`, `Day 269` verified; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `277` entries (`59` `Video Generated` `Days 211–269`, `11` `Script Ready` `Days 270–280`).
- **Next Steps:** Resume with **Days 270–272** at **8:16 PM IST** today.

### 2026-12-22 (Session 40) — Generated & Synced Days 264–266

- **Summary:** Generated and verified **Days 264–266** (`--from-latest-download`, `Create video` -> `Portrait 9:16`), deleted the temporary Gemini chat, and uploaded `day_264.mp4`–`day_266.mp4` to `staged-reels`.
- **Files Produced / Updated:**
  - `result_videos/day_264.mp4`..`day_266.mp4` & `outputs/ready_to_post/day_264`..`day_266` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`motion_mad`: `114.28`, `59.92`, `49.88`; `audio`: `-22.4dB`, `-25.6dB`, `-25.2dB`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `267` entries (`57` `Video Generated` `Days 210–266`, `4` `Script Ready` `Days 267–270`).
- **Next Steps:** Draft **Days 271–280** via `rag_content_planner.py` (`< 6` `Script Ready` remain) and generate **Days 267–269** at the next quota window.

### 2026-12-21 (Session 39) — Generated & Synced Days 262–263

- **Summary:** Generated and verified **Days 262–263** (`--from-latest-download`, `Create video` -> `Portrait 9:16`), hit Gemini's video quota right before **Day 264** (resets **Dec 21 at 7:15 PM IST**), deleted the temporary Gemini chat, synced `day_262.mp4`–`day_263.mp4` to `staged-reels`, and armed a one-shot timer for **7:16 PM IST** today.
- **Files Produced / Updated:**
  - `result_videos/day_262.mp4`..`day_263.mp4` & `outputs/ready_to_post/day_262`..`day_263` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`motion_mad`: `31.24`, `81.31`; `audio`: `-33.1dB`, `-32.1dB`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `267` entries (`54` `Video Generated` `Days 210–263`, `7` `Script Ready` `Days 264–270`).
- **Next Steps:** Resume with **Days 264–266** at **7:16 PM IST** today (`task-1138`).

### 2026-12-21 (Session 38) — Published Day 209 (Auto-Reencode Fix) & Generated Day 261

- **Summary:** Diagnosed today's failed GitHub Actions run (`50752191970`: Meta `rupload` `400 ProcessingFailedError` on `day_209.mp4`), added automatic `_reencode_meta_safe()` fallback in `scripts/publish_instagram.py`, and re-ran CI (`50766631896`) to publish **Day 209** to Instagram. Generated & verified **Day 261** (`720x1280`, `motion_mad=72.76`, `audio=-31.9dB`); **Day 262** hit Gemini's transient high-traffic capacity limit and was scheduled to retry in 30 minutes.
- **Files Produced / Updated:**
  - `scripts/publish_instagram.py` — Added `_reencode_meta_safe()` on `400` retry.
  - `result_videos/day_261.mp4` & `outputs/ready_to_post/day_261` (with `preview.jpg`) — Verified & synced to `staged-reels`.
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `267` entries (`52` `Video Generated` `Days 210–261`, `9` `Script Ready` `Days 262–270`).
- **Next Steps:** Retry **Days 262–264** at the 30-minute timer.

### 2026-12-20 (Session 37) — Drafted Days 261–270 & Generated/Synced Days 258–260

- **Summary:** Drafted **Days 261–270** via `scripts/rag_content_planner.py draft-brief` + `check-unique` + `lint-batch` (`10/10` passed), generated and processed **Days 258–260** one-by-one (`--from-latest-download`, `Create video` -> `Portrait 9:16`), deleted the temporary Gemini chat, synced `day_258.mp4`–`day_260.mp4` to `staged-reels`, and hit Gemini's video quota right before Day 261.
- **Files Produced / Updated:**
  - `result_videos/day_258.mp4`..`day_260.mp4` & `outputs/ready_to_post/day_258`..`day_260` (with `preview.jpg`) — Verified `720x1280` H.264/AAC final reels (`motion_mad`: `37.65`, `76.82`, `41.6`; `audio`: `-28.7dB`, `-27.5dB`, `-32.5dB`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `result_videos/video_fingerprints.json`, `PROGRESS.md` — Synced `267` total entries (`53` `Video Generated`, `10` `Script Ready`).
- **Next Steps:** Resume with **Days 261–263** at the next quota reset (or `9:15 AM IST` via `task-699`).

### 2026-12-20 (Session 36) — Hardened Pipeline Against Audited Flaws

- **Summary:** Implemented all code-actionable fixes from `FLAWS_AND_SOLUTIONS.md` and updated its implementation checklist:
  - **Flaw 1:** Added `check_token_expiry()` in `scripts/publish_instagram.py` (`/debug_token` + `IG_TOKEN_EXPIRES_AT` fallback `2027-02-12`, 14-day warning, error if expired), created never-expiring Meta System User `SaveSoilAutoPoster` (`61597601950507`), and updated `IG_ACCESS_TOKEN` + `IG_TOKEN_EXPIRES_AT=never` in `.env` and GitHub Secrets.
  - **Flaw 3 & 9 & 11:** Updated `scripts/generate_reels.py` with `--from-latest-download` (enforces 1 day per run), `volumedetect` audio QA, 3-frame `preview.jpg` contact sheet, and `--all-platforms` opt-in for unused YT/X captions; updated `AGENT.md` Rule 4.
  - **Flaw 6, 7 & 8:** Gitignored & untracked `Save_Soil_Reel_Content_Plan.xlsx` and `.md`; added `ffmpeg` install, `staged-reels` asset pruning, and `git pull --rebase` in `.github/workflows/daily_instagram_post.yml` and `scripts/sync_staged_release.py`.
  - **Flaw 10 & 11:** Sanitized `\ufffd` / NFKC encoding in `scripts/rag_content_planner.py`, rebuilt `rag_index.json` (`3,590` chunks), and archived `part1.py`–`part4.py` + `Save Soil Reel Content Plan - Copy.md` into `archive/`.

### 2026-12-20 (Session 35) — GitHub Actions Published Day 207 & Generated Days 255–257

- **Summary:** Pulled GitHub Actions' automated `Day 207` Instagram publish commit (`9fd231c`), generated and staged **Days 255–257** via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`, uploaded to `staged-reels`, and pushed to `main`.
- **Files Produced / Updated:**
  - `result_videos/day_255.mp4`..`day_257.mp4` & `outputs/ready_to_post/day_255`..`day_257` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `42.31`, `55.67`, `34.76`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `255–257` to `"Video Generated"` (`257` items, `258` rows).
- **Next Steps:** Continue immediately with **Days 258–260** per `AGENT.md` Rule 4 (and draft **Days 261–270** via `draft-brief`).

### 2026-12-20 (Session 34) — Generated & Synced Days 252–254

- **Summary:** Generated and staged **Days 252–254** via Gemini Chat (`Portrait 9:16`, quota hit right after Day 254 -> resets Dec 20 1:15 PM) + `scripts/generate_reels.py --from-raw`, uploaded new MP4s to the `staged-reels` GitHub Release, scheduled `task-704` for **1:16 PM IST** today to resume with **Days 255–257**, and re-armed daily `9:15 AM IST` schedule (`task-699`).
- **Files Produced / Updated:**
  - `result_videos/day_252.mp4`..`day_254.mp4` & `outputs/ready_to_post/day_252`..`day_254` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `59.26`, `36.22`, `32.51`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `252–254` to `"Video Generated"` (`257` items, `258` rows).
- **Next Steps:** At **1:16 PM IST** (`task-704`), resume with **Days 255–257**.

### 2026-12-19 (Session 33) — Added GitHub Actions Daily 9:00 AM IST Instagram Publisher

- **Summary:** Implemented `.github/workflows/daily_instagram_post.yml` (`cron: "30 3 * * *"` = 9:00 AM IST daily + `workflow_dispatch`), added `--next` & CSV/result_videos fallbacks + retry logic to `scripts/publish_instagram.py`, created `scripts/sync_staged_release.py`, tracked `outputs/published_log.json` in `.gitignore`, set `IG_USER_ID` and `IG_ACCESS_TOKEN` GitHub secrets, pushed to `main` (`adc1d08`), and uploaded all **45 staged reels (`Days 207–251`)** to the `staged-reels` GitHub Release.
- **Files Modified / Created:** `.github/workflows/daily_instagram_post.yml`, `scripts/sync_staged_release.py`, `scripts/publish_instagram.py`, `.gitignore`, `AGENT.md`, `outputs/published_log.json`, `PROGRESS.md`.
- **Verification:** `python scripts/publish_instagram.py --next --tag consciousplanet --dry-run` (selected Day `207`), `python scripts/sync_staged_release.py` (`45` reels uploaded), and GitHub Actions `dry_run=true` workflow dispatch triggered.

### 2026-12-19 (Session 32) — Generated & Staged Day 251 (Quota Hit on Day 252)

- **Summary:** Generated and staged **Day 251** (_China's Permanent Raised Beds_) via Gemini Chat (`Portrait 9:16`) + `scripts/generate_reels.py --from-raw` before hitting the quota on Day 252 (`"Videos will be available again on Dec 20 at 3:15 AM"`). Scheduled `task-610` for **3:16 AM IST on Dec 20** to resume with **Days 252–254**.
- **Files Produced / Updated:**
  - `result_videos/day_251.mp4` & `outputs/ready_to_post/day_251/` — Verified `9:16` H.264/AAC final reel (`motion_mad=26.69`, `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Day `251` to `"Video Generated"` (`257` items, `258` rows).
- **Next Steps:** At **3:16 AM IST (Dec 20)** (`task-610`), resume with **Days 252–254**; at **9:00 AM IST (Dec 20)** (`task-462`), publish **Day 207**.

### 2026-12-19 (Session 31) — Drafted Days 251–260 & Generated Days 248–250

- **Summary:** Fired the `10:15 PM` quota-reset timer (`task-574`), drafted and validated **Days 251–260** via `rag_content_planner.py draft-brief` + `check-unique` anti-slop linter (`[PASS]`, 0 warnings), and generated + staged **Days 248–250** via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `Save_Soil_Reel_Content_Plan.csv`, `build_excel.py`, `.xlsx`, `.md` — Added Days `251–260` (`257` items, `258` rows) and synced Days `248–250` to `"Video Generated"`.
  - `result_videos/day_248.mp4`..`day_250.mp4` & `outputs/ready_to_post/day_248`..`day_250` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `53.67`, `36.31`, `27.32`; `0` duplicates).
  - `PROGRESS.md` — Logged Session 31.
- **Next Steps:** Continue immediately with **Days 251–253** per `AGENT.md` Rule 4.

### 2026-12-19 (Session 30) — Generated & Staged Days 245–247 After 5:15 PM Quota Reset

- **Summary:** Fired the `5:15 PM` quota-reset timer (`task-556`), generated and staged **Days 245–247** via Gemini Chat (`Portrait 9:16`, quota hit right after Day 247 -> resets Dec 19 10:15 PM) + `scripts/generate_reels.py --from-raw`, and scheduled `task-574` for **10:16 PM IST** tonight to draft **Days 251–260** via RAG and generate **Days 248–250**.
- **Files Produced / Updated:**
  - `result_videos/day_245.mp4`..`day_247.mp4` & `outputs/ready_to_post/day_245`..`day_247` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `42.54`, `40.54`, `29.14`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `245–247` to `"Video Generated"` (`247` items, `248` rows).
- **Next Steps:** At **10:16 PM IST** (`task-574`), draft **Days 251–260** via `draft-brief` + `check-unique` and generate **Days 248–250**; tomorrow at **9:00 AM IST** (`task-462`), publish **Day 207**.

### 2026-12-19 (Session 29) — Generated & Staged Days 243–244 (Quota Hit on Day 245)

- **Summary:** Generated and staged **Days 243–244** via Gemini Chat (`Portrait 9:16`) + `scripts/generate_reels.py --from-raw` before hitting the quota on Day 245 (`"Videos will be available again on Dec 19 at 5:15 PM"`). Scheduled `task-556` for **5:16 PM IST** today to resume with **Days 245–247**.
- **Files Produced / Updated:**
  - `result_videos/day_243.mp4`..`day_244.mp4` & `outputs/ready_to_post/day_243`..`day_244` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `37.22`, `50.18`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `243–244` to `"Video Generated"` (`247` items, `248` rows).
- **Next Steps:** At **5:16 PM IST** (`task-556`), resume with **Days 245–247**; tomorrow at **9:00 AM IST** (`task-462`), publish **Day 207**.

### 2026-12-19 (Session 28) — Generated & Staged Days 240–242 After 12:15 PM Quota Reset

- **Summary:** Fired the `12:15 PM` quota-reset timer (`task-532`), generated and staged **Days 240–242** via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_240.mp4`..`day_242.mp4` & `outputs/ready_to_post/day_240`..`day_242` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `41.11`, `63.96`, `33.53`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `240–242` to `"Video Generated"` (`247` items, `248` rows).
- **Next Steps:** Continue with **Days 243–245** per `AGENT.md` Rule 4.

### 2026-12-19 (Session 27) — Generated Days 237–239 & Drafted Anti-Slop Batch Days 241–250

- **Summary:** Generated and staged **Days 237–239** via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`. Used the upgraded `rag_content_planner.py` (`draft-brief` + `check-unique` anti-slop linter) to draft **Days 241–250** (`[PASS]`, zero warnings), appended them to `Save_Soil_Reel_Content_Plan.csv`, and rebuilt `.xlsx` and `.md` (`247` items, `248` rows).
- **Files Produced / Updated:**
  - `result_videos/day_237.mp4`..`day_239.mp4` & `outputs/ready_to_post/day_237`..`day_239` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `72.96`, `26.21`, `59.51`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `build_excel.py`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `237–239` to `"Video Generated"` and added Days `241–250` (`Script Ready`).
- **Next Steps:** Continue with **Days 240–242** per `AGENT.md` Rule 4.

### 2026-12-19 (Session 26) — Upgraded RAG Content Planner With Anti-Slop Linter & Creative Rotation

- **Summary:** Implemented all 4 RAG & creative-quality upgrades in `scripts/rag_content_planner.py`: (1) sentence-boundary PDF chunking (`chunk_text`), (2) coherent `Country + Practice` header preservation on `Practices.csv` chunks, (3) `draft-brief` command rotating 10 storytelling formats while avoiding recent tropes, and (4) `lint-batch` (also integrated into `check-unique`) catching banned AI-slop clichés, repeated visual tropes, missing 3-beat `[0-2s]/[2-6s]/[6-8s]` logic, oversized overlays, and ungrounded `stat` fields.
- **Files Modified:** `scripts/rag_content_planner.py`, `PROGRESS.md`.
- **Verification:** `python scripts/rag_content_planner.py index` (`3,623` chunks across `8` PDFs + `1,196` farmer practices), `draft-brief --count 4`, and `lint-batch` on `days_231_240.json` (accurately flagged 3 qualitative `stat` entries lacking concrete numbers).

### 2026-12-19 (Session 25) — Published Day 206 to Instagram

- **Summary:** Re-armed daily `9:00 AM IST` schedule (`task-462`) after morning server restart, re-encoded `day_206/final_reel.mp4` with `-movflags +faststart` after transient `400 ProcessingFailedError`, and published **Day 206** (_The Rotational Grazing Traffic Cop_) live to Instagram (`Media ID: 18055546148817811`) with `@consciousplanet` tag. Video generation for **Days 237–239** is paused awaiting Chrome remote debugging (`chrome://inspect/#remote-debugging`).
- **Files Updated:** `outputs/published_log.json`, `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md`.
- **Next Steps:** Open Chrome with `chrome://inspect/#remote-debugging` enabled to generate **Days 237–239** and draft **Days 241–250** via RAG.

### 2026-12-18 (Session 24) — Generated & Staged Days 234–236

- **Summary:** Retried after Chrome remote-debugging reconnect, generated and staged **Days 234–236** via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_234.mp4`..`day_236.mp4` & `outputs/ready_to_post/day_234`..`day_236` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `55.76`, `58.51`, `37.31`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `234–236` to `"Video Generated"` (`237` items, `238` rows).
- **Next Steps:** Continue with **Days 237–239** per Rule 4 (and draft **Days 241–250** via RAG).

### 2026-12-18 (Session 23) — Drafted Days 231–240 via RAG & Generated Days 231–233

- **Summary:** Fired the `4:15 PM` quota-reset timer, drafted and validated **Days 231–240** (`Farmer Practices & Regional Policy Wins (Days 231–240)`) via `scripts/rag_content_planner.py` over `Practices.csv` + Regional Policy PDFs (`[PASS]`, threshold `0.38`), generated and staged **Days 231–233** via Gemini Chat (`Portrait 9:16`, quota hit right after Day 233 -> resets Dec 18 9:15 PM) + `scripts/generate_reels.py --from-raw`, and scheduled `task-417` for **9:16 PM IST** tonight to resume with **Days 234–236**.
- **Files Produced / Updated:**
  - `Save_Soil_Reel_Content_Plan.csv`, `build_excel.py`, `.xlsx`, `.md` — Added Days `231–240` (`237` items, `238` rows) and synced Days `231–233` to `"Video Generated"`.
  - `result_videos/day_231.mp4`..`day_233.mp4` & `outputs/ready_to_post/day_231`..`day_233` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `60.49`, `38.4`, `55.76`; `0` duplicates).
  - `PROGRESS.md` — Logged Session 23.
- **Next Steps:** At **9:16 PM IST** (`task-417`), auto-generate **Days 234–236**; tomorrow at **9:00 AM IST** (`task-356`), post **Day 206** and continue generating.

### 2026-12-18 (Session 22) — Generated Days 228–230 & Codified Quota-Resume Rule

- **Summary:** Added Rule 4 (continuous video generation & automatic quota-reset timer) to `AGENT.md`, generated and staged **Days 228–230** via Gemini Chat (`Portrait 9:16`, quota hit right after Day 230 -> resets Dec 18 4:15 PM) + `scripts/generate_reels.py --from-raw`, and scheduled `task-389` for **4:16 PM IST** today to draft **Days 231–240** via RAG and generate **Days 231–233**.
- **Files Produced / Updated:**
  - `AGENT.md` — Added Rule 4 in Section 7.
  - `result_videos/day_228.mp4`..`day_230.mp4` & `outputs/ready_to_post/day_228`..`day_230` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `40.62`, `53.78`, `50.64`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `228–230` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** At **4:16 PM IST** (`task-389`), auto-draft **Days 231–240** via `scripts/rag_content_planner.py` (targeting under-covered regions & `Practices.csv`) and generate **Days 231–233**.

### 2026-12-18 (Session 21) — Published Day 205 to Instagram & Generated Days 225–227

- **Summary:** Re-armed the `9:00 AM IST` daily schedule (`task-356`) after a server restart, published **Day 205** (_Mongolia's Article 8 Soil Shield_) live to Instagram (`Media ID: 18234356053331861`) with `@consciousplanet` tag, and generated + staged 3 more vertical `9:16` animated editorial cartoon reels (**Days 225–227**) via Gemini Chat (`Portrait 9:16`, no quota hit) + `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `outputs/published_log.json` — Recorded Day `205` (`media_id: 18234356053331861`).
  - `result_videos/day_225.mp4`..`day_227.mp4` & `outputs/ready_to_post/day_225`..`day_227` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `43.11`, `51.18`, `23.97`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Day `205` to `"Posted (IG)"` and Days `225–227` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Tomorrow's `9:00 AM IST` run (`task-356`) will publish Day `206`, draft **Days 231–240** via RAG (`Script Ready < 6`), and generate **Days 228–230**.

### 2026-12-17 (Session 20) — Generated & Staged Days 222–224 After 8:15 PM Quota Reset

- **Summary:** Fired the `8:15 PM` quota-reset timer, generated 3 more vertical `9:16` animated editorial cartoon reels (**Days 222–224**) via Gemini Chat (`Portrait 9:16`, no quota hit) and processed them with `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_222.mp4`..`day_224.mp4` & `outputs/ready_to_post/day_222`..`day_224` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `49.1`, `22.29`, `54.68`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `222–224` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Daily `9:00 AM IST` schedule (`task-311`) will publish Day `205` tomorrow and generate **Days 225–227** (and draft **Days 231–240** via RAG once `Script Ready < 6`).

### 2026-12-17 (Session 19) — Generated & Staged Days 219–221 After Quota Reset

- **Summary:** Fired the `3:15 PM` quota-reset timer, generated 3 more vertical `9:16` animated editorial cartoon reels (**Days 219–221**) via Gemini Chat (`Portrait 9:16`, no quota hit) and processed them with `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_219.mp4`..`day_221.mp4` & `outputs/ready_to_post/day_219`..`day_221` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `60.86`, `31.17`, `39.04`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `219–221` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Daily `9:00 AM IST` schedule (`task-311`) will publish Day `205` tomorrow and generate **Days 222–224**.

### 2026-12-17 (Session 18) — Generated & Staged Days 216–218 via Gemini Chat

- **Summary:** Generated and staged 3 more vertical `9:16` animated editorial cartoon reels (**Days 216–218**) via Gemini Chat (`Portrait 9:16`, quota hit right after Day 218 -> resets Dec 17 3:15 PM) and processed them with `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_216.mp4`..`day_218.mp4` & `outputs/ready_to_post/day_216`..`day_218` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `25.38`, `70.46`, `30.07`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Days `216–218` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Publish Day `205` tomorrow at 9:00 AM IST, and generate **Days 219–221** after **3:15 PM IST**.

### 2026-12-17 (Session 17) — Published Day 204 to Instagram & Generated Days 213–215

- **Summary:** Published **Day 204** (_Japan's 20,000-Site Report Card_) live to Instagram (`Media ID: 18082381559451218`) with `@consciousplanet` tag, generated + staged 3 new vertical `9:16` animated editorial cartoon reels (**Days 213–215**) via Gemini Chat (`Portrait 9:16`, quota hit right after Day 215 -> resets Dec 17 10:15 AM) + `scripts/generate_reels.py --from-raw`, and re-armed the daily `0 9 * * *` (9:00 AM IST) schedule (`task-242`).
- **Files Produced / Updated:**
  - `outputs/published_log.json` — Recorded Day `204` (`media_id: 18082381559451218`).
  - `result_videos/day_213.mp4`..`day_215.mp4` & `outputs/ready_to_post/day_213`..`day_215` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `33.46`, `47.86`, `27.49`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Day `204` to `"Posted (IG)"` and Days `213–215` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Publish Day `205` tomorrow (`python scripts/publish_instagram.py --day 205 --tag consciousplanet`), and generate **Days 216–218** in Gemini Chat.

### 2026-12-16 (Session 16) — Added Farmer `Practices.csv` Indexing to RAG Pipeline

- **Summary:** Integrated `Source_documents/for farmers Save-Soil/Practices.csv` (`1,196` non-empty farmer practice & economic case-study entries) into `scripts/rag_content_planner.py`, bringing the RAG index to `3,542` total chunks (`725` PDF chunks across 8 PDFs + `2,817` farmer practice chunks). Added `--source-type` (`all` | `pdf` | `practice`) filtering on `query` and `suggest-untapped`.
- **Files Modified:**
  - `scripts/rag_content_planner.py` — Added `PRACTICES_CSV` indexing, `source_type` tagging/filtering, and updated `cmd_coverage()`.
  - `PROGRESS.md` — Logged Session 16.
- **Verification:** `python scripts/rag_content_planner.py index` (`3,542` chunks), `coverage`, and `suggest-untapped --count 4 --source-type practice` all passed.

### 2026-12-16 (Session 15) — Upgraded RAG Pipeline Across All 8 Regional & Global PDFs

- **Summary:** Indexed all 8 PDFs in `Source_documents/` (`Africa`, `Asia`, `Europe`, `LAC`, `MENA`, `North America`, `Oceania`, and `Global` Policy Drafts -> `725` clean chunks in `scripts/rag_index.json`) and upgraded `scripts/rag_content_planner.py` with regional tagging/filtering (`--region`), bibliography/DOI noise filtering, cross-PDF boilerplate deduplication, auto-stale index rebuilds, and a new `coverage` command.
- **Files Modified:**
  - `scripts/rag_content_planner.py` — Added `infer_region_from_pdf()`, `is_noise_chunk()`, auto-stale `load_index()`, `--region` flags on `query`/`suggest-untapped`, and `cmd_coverage()`.
  - `PROGRESS.md` — Logged Session 15.
- **Verification:** `python scripts/rag_content_planner.py index` (`725` chunks from `8` PDFs), `coverage`, and `suggest-untapped --count 3 --region Africa` all passed.

### 2026-12-16 (Session 14) — Generated Days 210–212 & Published Day 203 to Instagram

- **Summary:** Published **Day 203** (_The Biomagnification Kitchen_) live to Instagram (`Media ID: 18096647522703300`) with `@consciousplanet` tag, and generated + staged 3 new vertical `9:16` animated editorial cartoon reels (**Days 210–212**) via Gemini Chat (`Portrait 9:16`) + `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `outputs/published_log.json` — Recorded Day `203` (`media_id: 18096647522703300`).
  - `result_videos/day_210.mp4`..`day_212.mp4` & `outputs/ready_to_post/day_210`..`day_212` — Verified `9:16` H.264/AAC final reels (`motion_mad`: `41.31`, `23.49`, `58.58`; `0` duplicates).
  - `Save_Soil_Reel_Content_Plan.csv`, `.xlsx`, `.md`, `PROGRESS.md` — Synced Day `203` to `"Posted (IG)"` and Days `210–212` to `"Video Generated"` (`227` items, `228` rows).
- **Next Steps:** Publish Day `204` tomorrow (`python scripts/publish_instagram.py --day 204 --tag consciousplanet`), and generate **Days 213–215** in Gemini Chat.

### 2026-12-15 (Session 13) — Consolidated Pipeline Around `Save_Soil_Reel_Content_Plan.csv` as Single Source of Truth

- **Summary:** Refactored `scripts/config.py`, `build_excel.py`, `scripts/rag_content_planner.py`, and `scripts/extract_pdf_facts.py` so `Save_Soil_Reel_Content_Plan.csv` is the single source of truth for all 227 entries, while `build_excel.py` continues to keep `Save_Soil_Reel_Content_Plan.xlsx` and `Save_Soil_Reel_Content_Plan.md` synchronized from the CSV.
- **Files Modified:**
  - `scripts/config.py` — Updated `load_all_items()` and `update_entry_status()` to read/write `Save_Soil_Reel_Content_Plan.csv` directly and invoke `build_excel.py`.
  - `build_excel.py` — Replaced `part1.py`–`part4.py` imports with `load_all_items()` from `Save_Soil_Reel_Content_Plan.csv`; generates `.xlsx` and `.md` mirrors without overwriting the source CSV.
  - `scripts/rag_content_planner.py` & `scripts/extract_pdf_facts.py` — Switched to `load_all_items()`.
  - `AGENT.md`, `PROGRESS.md` — Documented CSV-first workflow.
- **Verification:** `python build_excel.py` (`227` items, `228` rows), `python scripts/publish_instagram.py --day 203 --dry-run`, and `python scripts/rag_content_planner.py suggest-untapped --count 3` all passed.

### 2026-12-15 (Session 12) — Drafted Days 221–230 via Local RAG Content Planner

- **Summary:** Used `scripts/rag_content_planner.py` (`suggest-untapped` + targeted `query` calls) over `Source_documents/*.pdf` to draft 10 new unique `9:16` animated editorial cartoon reel scripts (**Days 221–230**) under `Global Policy & Regional Soil Insights (Days 221–230)`. Validated uniqueness (`[PASS]`, threshold `0.38`) and rebuilt all calendar exports.
- **Files Modified:**
  - `part4.py` — Appended Days `221–230` (`status: "Script Ready"`, `30` total entries in `DAYS_201_220`).
  - `build_excel.py` — Added `phase_descriptions` entry for `Global Policy & Regional Soil Insights (Days 221–230)`.
  - `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Rebuilt (`227` items, `228` rows) and updated inventory.
- **Verification:** `python scripts/rag_content_planner.py check-unique` passed (`0` issues); `python build_excel.py` exported `227` items (`228` rows, zero XML errors).
- **Next Steps:** Generate videos for `Days 210–230` in batches of 3 via Gemini Chat (`Portrait 9:16`) and process with `scripts/generate_reels.py --from-raw`.

### 2026-12-15 (Session 11) — Generated & Staged Days 207–209 via Gemini Chat Browser Pipeline

- **Summary:** Generated 3 vertical `9:16` animated editorial cartoon reels (**Days 207–209**) in Gemini Chat (Plus plan, `Portrait (9:16)` tool; no quota limit hit) and processed all 3 raw downloads (`gemini_generated_video_f74114f6.mp4`, `359eef3e.mp4`, `7c3eb240.mp4`) via `scripts/generate_reels.py --from-raw`.
- **Files Produced / Updated:**
  - `result_videos/day_207.mp4`, `result_videos/day_208.mp4`, `result_videos/day_209.mp4` — Verified `9:16` H.264/AAC final reels (raw downloads archived in `outputs/raw/`).
  - `outputs/ready_to_post/day_207`..`day_209` — Staged `final_reel.mp4`, platform captions, and `metadata.json`.
  - `result_videos/video_fingerprints.json` — Updated SHA-256 + 4-frame dHash fingerprints for Days 207–209.
  - `part4.py`, `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Synced Days `207–209` status to `"Video Generated"`.
- **Verification:** Quality & uniqueness checks passed for all 3 (`720x1280` raw, `10.0s`; `motion_mad`: `72.17`, `44.85`, `61.36`; `0` duplicates), and `build_excel.py` exported `217` items (`218` rows).
- **Next Steps:** Publish Day `203` tomorrow (`python scripts/publish_instagram.py --day 203 --tag consciousplanet`), and generate **Days 210–212** in Gemini Chat.

### 2026-12-15 (Session 10) — Published Day 202 Reel to Instagram

- **Summary:** Validated and published **Day 202** (_The 505 kg vs. 59 kg Nitrogen Seesaw_) to Instagram via Meta Graph API resumable upload with `@consciousplanet` tag, and synced `Production Status` across all tables.
- **Files Modified / Created:**
  - `outputs/published_log.json` — Recorded Day `202` (`media_id: 17921648109518017`).
  - `part4.py`, `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Synced Day `202` status to `"Posted (IG)"`.
- **Verification:** `python scripts/publish_instagram.py --day 202 --tag consciousplanet` succeeded (`Instagram Media ID: 17921648109518017`); `build_excel.py` exported `217` items (`218` rows).
- **Next Steps:** Publish Day `203` tomorrow (`python scripts/publish_instagram.py --day 203 --tag consciousplanet`), and generate **Days 207–220** in Gemini Chat.

### 2026-12-14 (Session 9) — Added Local RAG Content Planner, Project Rules & Daily Automation

- **Summary:** Merged `debug_unexpected_error` into `main`, added `scripts/rag_content_planner.py` (BM25 + uniqueness validator indexing `803` chunks from both PDFs in `Source_documents/`), codified mandatory table status-sync and no-overlay rules in `AGENT.md`, and created the **Daily Save Soil Reels** scheduled automation (9:00 AM IST daily).
- **Files Modified / Created:**
  - `AGENT.md` — Added mandatory table status-sync and no-overlay rules in Section 7.
  - `scripts/rag_content_planner.py` — Added `index`, `query`, `suggest-untapped`, and `check-unique` CLI commands.
  - `.gitignore` — Added `scripts/rag_index.json`.
  - `PROGRESS.md` — Logged Session 9.
- **Next Steps:** Enable **Daily Save Soil Reels** in the Automations dashboard; daily runs will publish 1 reel (`Days 202–206` next) and generate 3+ videos/day (`Days 207–220`, then 10-entry RAG batches).

### 2026-12-14 (Session 8) — Automated Instagram Publishing (Zero-Tunnel Resumable Upload) & Published Day 201

- **Summary:** Created Meta Developer App `Save Soil Reels` (`1840006514798478`), linked Facebook Page `Save Soil Reels` (`1475245492347628`) to `@abhiramravula` (`IG_USER_ID=17841433221857425`), generated a 60-day long-lived `IG_ACCESS_TOKEN` (expires 2027-02-12) in `.env`, added `--tag` (`user_tags` + `@mention`) and zero-tunnel Meta Resumable Upload (`upload_type=resumable` -> `rupload.facebook.com`) to `scripts/publish_instagram.py`, and published **Day 201** live to Instagram.
- **Files Modified / Created:**
  - `.env` (gitignored) — Stored `IG_USER_ID`, 60-day `IG_ACCESS_TOKEN`, and `IG_GRAPH_API_VERSION=v21.0`.
  - `scripts/generate_reels.py` — Disabled `ffmpeg` text-overlay burn-in by default (`--with-overlay` is now opt-in) and rebuilt `Days 201–206` cleanly without any black text box.
  - `scripts/publish_instagram.py` — Added `--tag` (`user_tags` without `x`/`y` for video media + caption `@mention`) and `upload_type=resumable` when `IG_MEDIA_BASE_URL` is blank.
  - `outputs/ready_to_post/day_201/`..`day_206/` & `result_videos/day_201.mp4`..`day_206.mp4` — Rebuilt clean 9:16 videos without overlay.
  - `part4.py`, `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Synced Day `201` status to `"Posted (IG)"`.
- **Verification:** Deleted initial Day 201 overlay test (`Dg7PQGgw3Xw`) and republished clean Day 201 via `python scripts/publish_instagram.py --day 201 --tag consciousplanet` (`Instagram Media ID: 17888117388526133`), and `build_excel.py` exported `217` items (`218` rows).
- **Next Steps:** Publish 1 reel/day (`python scripts/publish_instagram.py --day <N> --tag consciousplanet`), and generate **Days 207–209** in Gemini Chat after **5:15 PM IST**.

### 2026-12-14 (Session 7) — Generated & Verified Days 204–206 via Gemini Chat Browser Pipeline

- **Summary:** Ran Batch 2 in a fresh Gemini Chat (`https://gemini.google.com/app/d9b69ee6b1ab2359`, Plus plan, `Portrait (9:16)` tool) and downloaded 3 animated 9:16 cartoon reels (`Days 204–206`) before hitting the 3-video window limit (`Videos will be available again on Dec 14 at 5:15 PM`). Processed all 3 raw downloads (`gemini_generated_video_d3d3d50c.mp4`, `95d6759b.mp4`, `8b1a69bf.mp4`) via `scripts/generate_reels.py --from-raw` into `result_videos/` and `outputs/ready_to_post/`.
- **Files Produced / Updated:**
  - `result_videos/day_204.mp4`, `result_videos/day_205.mp4`, `result_videos/day_206.mp4` — Verified `1080x1920` H.264/AAC final reels with safe-zone `On-Screen Text Overlay` (raw downloads in `result_videos/raw/`).
  - `outputs/ready_to_post/day_204`..`day_206` — Staged platform captions (`caption_instagram.txt`, `caption_youtube_shorts.txt`, `caption_x.txt`) and `metadata.json`.
  - `result_videos/video_fingerprints.json` — Updated SHA-256 + 4-frame dHash fingerprints for Days 204–206.
  - `part4.py`, `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Synced `Days 204–206` status to `"Video Generated"`.
- **Verification:** Quality & uniqueness checks passed for all 3 (`720x1280` raw, `10.0s`; `motion_mad`: `37.89`, `83.76`, `36.08`; `0` duplicates), and `build_excel.py` exported `217` items (`218` rows).
- **Next Steps:** Resume after **5:15 PM IST** on Dec 14 (fresh Gemini chat for **Days 207–209**).

### 2026-12-10 (Session 6) — Generated & Verified Days 201–203 via Gemini Chat Browser Pipeline

- **Summary:** Ran Batch 1 in Gemini Chat (`https://gemini.google.com/app/f7025855f75bfecc`, Plus plan) and downloaded 3 animated 9:16 cartoon reels (`Days 201–203`) before hitting the 3-video window limit on Day 204 (`Resets Dec 10 at 1:15 PM IST`; weekly usage `8%`, resets Dec 16 at 11:15 AM). Added `check_video_quality()`, SHA-256 + 4-frame dHash duplicate detection (`result_videos/video_fingerprints.json`), and `--from-raw` processing into `result_videos/`.
- **Files Produced / Updated:**
  - `result_videos/day_201.mp4`, `result_videos/day_202.mp4`, `result_videos/day_203.mp4` — Verified `1080x1920` H.264/AAC final reels with safe-zone `On-Screen Text Overlay` (raw Chrome downloads archived in `result_videos/raw/`).
  - `outputs/ready_to_post/day_201`..`day_203` — Staged platform captions (`caption_instagram.txt`, `caption_youtube_shorts.txt`, `caption_x.txt`) and `metadata.json`.
  - `part4.py`, `Save_Soil_Reel_Content_Plan.xlsx`, `.csv`, `.md`, `PROGRESS.md` — Synced `Days 201–203` status to `"Video Generated"`.
- **Verification:** Quality & uniqueness checks passed for all 3 (`motion_mad`: `65.38`, `65.54`, `38.85`; `0` duplicates), and `build_excel.py` exported `217` items (`218` rows).
- **Next Steps:** Resume at **1:15 PM IST** (fresh Gemini chat for **Days 204–206**).

### 2026-12-09 (Session 5) — Added Days 201–220 From Policy PDFs & Built 9:16 Automation Pipeline

- **Summary:** Indexed both PDFs in `Source_documents/` (`Asia - Soil Revitalization Global Policy Draft.pdf` and `Soil Revitalization Global Policy Draft.pdf`), marked existing reference entries (`Days 1–155` and `161–200`) as `"Posted"`, authored 20 non-repeating 9:16 animated editorial cartoon reels (`Days 201–220`) in `part4.py` (with IG, YouTube Shorts, and X copies), and built the automated Veo + `ffmpeg` + Instagram Graph API pipeline in `scripts/`.
- **Files Modified / Created:**
  - `part1.py`, `part2.py`, `part3.py` — Updated `status` to `"Posted"` on all 195 numbered reference days (`Days 1–155`, `161–200`).
  - `part4.py` — Added `DAYS_201_220` (`20` entries, `status: "Script Ready"`).
  - `build_excel.py` — Added `part4` import and phase description; rebuilt `.xlsx` (`107,498` bytes), `.csv` (`254,968` bytes), and `.md` (`574,588` bytes).
  - `scripts/extract_pdf_facts.py`, `scripts/config.py`, `scripts/generate_reels.py`, `scripts/publish_instagram.py`, `.env.example`, `.gitignore` — Added automation suite (with `enterprise=True`, `GenerateVideosSource`, and inline `video_bytes` download for `google-genai` 3.6.1).
  - `README.md`, `AGENT.md`, `PROGRESS.md` — Updated inventory and usage guide.
- **Verification:**
  - `python build_excel.py` -> `218` rows (`217` exported, zero XML errors).
  - Deduplication check -> `0` theme overlaps between `DAYS_201_220` and `Days 1–200`.
  - `python scripts/generate_reels.py --days 201 --dry-run` + `python scripts/publish_instagram.py --day 201 --dry-run` -> verified `1080x1920` H.264/AAC MP4 with `ffmpeg` `expansion=none` safe-zone caption overlay and Graph API payload preview.
- **Next Steps:** Configure `.env` with `GEMINI_API_KEY`, run a live 1-reel test (`python scripts/generate_reels.py --days 201`), inspect `outputs/ready_to_post/day_201/final_reel.mp4`, then batch Days `202–220`.

### 2026-12-09 (Session 4) — Added Days 191–200 Newspaper Comic Concepts Across All Tables

- **Summary:** Added 10 new newspaper comic / editorial cartoon concepts (Days `191–200`: soil-derived medicines, 60-year topsoil clock, mulching vs. sunburn, future of farming, millets & dryland resilience, cheap food receipt, deep-rooted time capsule, soil-to-plate mineral relay, flood-vs.-drought seesaw, and national soil budget line) into `part3.py` under the new phase `Untapped Soil, Food & Policy Angles (Days 191–200)` (Days `186–190` were already present in `part3.py`). Updated `build_excel.py` summary strings dynamically and rebuilt `.xlsx`, `.csv`, and `.md` exports.
- **Files Modified:**
  - `part3.py` — Added Days `191–200` (`72` total entries in `DAYS_126_END`).
  - `build_excel.py` — Added phase description for Days `191–200` and dynamic total-entry / max-day labels in Sheet 2 and Markdown output.
  - `Save_Soil_Reel_Content_Plan.xlsx` (`93,054` bytes), `Save_Soil_Reel_Content_Plan.csv` (`217,949` bytes), `Save_Soil_Reel_Content_Plan.md` (`495,105` bytes) — Rebuilt.
  - `README.md`, `AGENT.md`, `PROGRESS.md` — Updated inventory counts and session log.
- **Verification:** Ran `python build_excel.py` (`198` rows in `Content Calendar`, `197` items exported, zero XML validation errors) and verified all 10 new entries across `.csv` and `.xlsx`.
- **Next Steps:** Fill missing Days `156–160` or begin reel production and track `"status"` in `part1.py`–`part3.py`.

### 2026-12-01 (Session 3) — Prioritized `Day`, `Prompt`, `Caption` Column Order Across All Tables

- **Summary:** Reordered all Content Calendar tables (`.xlsx`, `.csv`, and `.md`) so `Day`, `Prompt`, and `Caption` appear as the first three columns with verbatim text preserved from the original source. Updated Sheet 2 (`I`) and Sheet 3 (`K`) column-letter references dynamically in `build_excel.py`, and expanded Section 5 of `Save_Soil_Reel_Content_Plan.md` into the full 15-column Markdown table matching `.xlsx` and `.csv`.
- **Files Modified:**
  - `build_excel.py` — Reordered `headers_s1`, `widths_s1`, `record`, `row_styles`, dynamic column letters, and `write_markdown()`.
  - `Save_Soil_Reel_Content_Plan.xlsx` (`88,392` bytes), `Save_Soil_Reel_Content_Plan.csv` (`206,220` bytes), `Save_Soil_Reel_Content_Plan.md` (`468,948` bytes) — Rebuilt.
  - `README.md`, `AGENT.md`, `PROGRESS.md` — Updated documentation and session log.
- **Verification:** Ran `python build_excel.py` (`188` rows in `Content Calendar`, `187` items exported) and verified Sheet 1 XML headers and row 1 values via Python.
- **Next Steps:** Fill missing Days `156–160` or begin reel production and track `"status"` in `part1.py`–`part3.py`.

### 2026-12-01 (Session 2) — CSV & Markdown Mirror Exports + Status Support

- **Summary:** Extended `build_excel.py` to automatically export synchronized CSV and Markdown mirrors of the workbook so both humans (in IDE preview) and AI agents can read the content plan without binary `.xlsx` tooling. Also added optional `"status"` field support and atomic temp-file replacement for `.xlsx` writes when the workbook is open in another app.
- **Files Modified / Created:**
  - `build_excel.py` — Added `write_csv()`, `write_markdown()`, `md_cell()`, `item.get("status", "Not Started")`, and safe `.xlsx` temp-file replacement.
  - `Save_Soil_Reel_Content_Plan.csv` — Generated 188-row (header + 187 entries) UTF-8-SIG CSV (`206,220` bytes).
  - `Save_Soil_Reel_Content_Plan.md` — Generated Markdown mirror (`295,491` bytes).
  - `README.md`, `AGENT.md`, `PROGRESS.md` — Updated documentation and progress log.
- **Verification:** Ran `python build_excel.py`; exited `0`, validated `.xlsx` XML (`188` rows in Sheet 1, `187` items exported), and generated `.csv` and `.md` outputs.
- **Next Steps:** Fill missing Days `156–160` or begin reel production and set `"status"` fields in `part1.py`–`part3.py`.

### 2026-12-01 (Session 1) — Documentation & Progress Tracking Setup

- **Summary:** Inspected repository (`build_excel.py`, `part1.py`, `part2.py`, `part3.py`, `Save Soil Reel Content Plan - Copy.md`, and git commit `47c148c`) and created onboarding and progress-tracking documentation.
- **Files Created:**
  - `README.md` — Project overview, structure, sheet descriptions, and quick-start instructions.
  - `AGENT.md` — Agent onboarding guide, entry schema, creative guidelines, known quirks, and progress-saving protocol.
  - `PROGRESS.md` — Initialized inventory table, backlog, and session log.
- **Verification:** Verified entry counts via Python (`part1.py`: 60, `part2.py`: 65, `part3.py`: 62; total: 187 across 17 phases). Existing `build_excel.py` and `Save_Soil_Reel_Content_Plan.xlsx` were left unmodified.
- **Next Steps:** Generate missing Days `156–160` or begin producing reels and logging per-day status updates in this file.
