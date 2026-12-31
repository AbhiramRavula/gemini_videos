---
name: save-soil-reels-pipeline
description: >-
  End-to-end runbook for scripting, generating, quality-checking, staging, and
  tracking Save Soil 9:16 Instagram Reels (both 10s episodes and 3-scene 30s stories).
  Use when drafting new reel scripts, generating Gemini Veo videos in the browser,
  stitching 30s multi-scene reels, syncing to staged-reels, or checking IG analytics.
---

# Save Soil Reels Automation Pipeline

Replicate this exact workflow to keep daily **7:15 AM IST** Instagram Reels running
with zero duplicates, clean audio/video, and synced Git state.

---

## 1. Pre-Flight Sync (Always First)

1. `cd` to the main repo (`c:\Users\abhir\Desktop\1234567890\gemini_auto\gemini_videos`).
2. Pull GitHub Actions' latest daily Instagram publish commit:
   ```powershell
   git pull origin main
   ```
3. Check for `Script Ready` days in `Save_Soil_Reel_Content_Plan.csv`. If fewer than
   3 remain, draft a new 10-day batch (Section 2).

---

## 2. Scripting & Anti-Slop Linting

1. Pull untapped, non-repeating facts from PDFs, `Practices.csv`, and `infographic_facts.json`:
   ```powershell
   python scripts/rag_content_planner.py draft-brief --count 10
   python scripts/rag_content_planner.py draft-brief --source-type infographic --count 8
   ```
2. Draft 5-episode **Raju Kaka** seasons using the frozen `PROTAGONIST_DESCRIPTOR` from
   `scripts/rag_content_planner.py`.
   - **10s single-clip format:** `[0-2s]` Hook → `[2-6s]` Mechanism + `Dialogue:` + concrete stat → `[6-8s]` Payoff + `SFX:` + `Text overlay:` (`<= 9` words).
   - **30s 3-scene format:** Write `[Scene 1]` (0–10s Hook/Crisis), `[Scene 2]` (10–20s Mechanism), `[Scene 3]` (20–30s Payoff) sharing the same props/setting and frozen `PROTAGONIST_DESCRIPTOR`.
3. Validate with `lint_entries(drafts, [])` (must return `[]`), append to
   `Save_Soil_Reel_Content_Plan.csv`, and run `python build_excel.py`.

---

## 3. Gemini Veo Video Generation (Browser Subagent Rules)

Every 6-hour Gemini quota window yields **~3 videos** (either **3 × 10s reels** or **1 × 30s 3-scene reel**):

1. Open a **brand-new `New chat`** at `https://gemini.google.com/app` for **every single clip**.
   - **NEVER** reuse a chat (reusing concatenates old + new videos into 20s/30s mashups).
   - **DO NOT** attach `assets/raju_kaka_character_sheet.jpg` (landscape attachments hang `Portrait 9:16`).
2. Select **Upload & tools → More tools → Create video → Portrait (9:16)**.
3. Paste the sanitized Veo prompt verbatim (strip `Text overlay:` lines; `ffmpeg` overlays are OFF by default).
4. Wait for `"Your video is ready!"`, click **Download video**, wait 6 seconds for `Downloads\gemini_generated_video_*.mp4`.
5. **Delete the temporary chat immediately** (`⋮ → Delete → Delete`).
6. If Gemini shows `"You're out of videos for now..."`, stop immediately, note the exact reset time, and arm a `schedule` timer for 1 minute after reset.

---

## 4. Local Post-Processing, QA & 30s Stitching

- **Standard 10s reel (1 clip at a time right after download):**
  ```powershell
  python scripts/generate_reels.py --days <N> --from-latest-download
  ```
- **3-scene 30s story reel (all 3 scenes for 1 day):**
  ```powershell
  # After each scene downloads:
  python scripts/generate_reels.py --days <N> --save-part 1 --from-latest-download
  python scripts/generate_reels.py --days <N> --save-part 2 --from-latest-download
  python scripts/generate_reels.py --days <N> --save-part 3 --from-latest-download
  # Merge into final 30s reel:
  python scripts/generate_reels.py --days <N> --stitch-parts
  ```
- Quality gates verified automatically: `720x1280` / `1080x1920`, duration, `luma`, `motion_mad`, audio `dB`, and `SHA-256 + 64-bit dHash` duplicate check.

---

## 5. Cloud Release Sync, Progress & Git Push

1. Upload new `Video Generated` MP4s to the `staged-reels` GitHub Release (auto-prunes already-posted assets):
   ```powershell
   python scripts/sync_staged_release.py
   ```
2. Update `PROGRESS.md` (Section 1 inventory counts, Section 2 phase table, new Section 4 Session Log entry).
3. Commit and push **only tracked state** (`result_videos/*.mp4` is `.gitignore`d):
   ```powershell
   git add Save_Soil_Reel_Content_Plan.csv result_videos/video_fingerprints.json PROGRESS.md
   git commit -m "chore: stage Days <start>-<end>"
   git push origin main
   ```
4. Arm a one-shot `schedule` timer (`DurationSeconds: 21600`, or exact reset time) for the next batch.

---

## 6. Daily Publishing & Analytics Verification

- **Daily 7:15 AM IST Auto-Post:** Triggered by `cron-job.org` (`workflow_dispatch`) → `.github/workflows/daily_instagram_post.yml` → `python scripts/publish_instagram.py --next`. Uses a permanent Meta System User Token (`IG_ACCESS_TOKEN`).
- **Check Reel Performance Anytime:**
  ```powershell
  python scripts/publish_instagram.py --analytics
  ```
