# LinkedIn Post & Architecture Kit — Save Soil AI Reels Automation

> Ready-to-publish LinkedIn post copy, Mermaid architecture diagrams, and a 5-slide infographic carousel blueprint for the **Save Soil Automated Instagram Reels Pipeline**.

---

## 1. Ready-to-Paste LinkedIn Post

I started by manually prompting **Gemini + Veo** and posting **200 #SaveSoil Instagram Reels** by hand. Over the last 10 days, I've been building an automated AI + DevOps pipeline to replace that manual bottleneck — still very much a **work in progress**, with **10 automated reels posted** so far and only the **last 3–4 hitting 7:15 AM IST on time** after fixing early scheduler hiccups. 🌍🌱

Most "AI content pipelines" fail in two places:
1. They generate generic AI slop with hallucinated stats.
2. Their scheduling breaks silently in production.

Here is how I engineered around both for the **#SaveSoil** movement:

🔹 **Multimodal RAG + Anti-Slop Linting (`3,603` indexed chunks)**
- Extracted real policy case studies, farmer ROI data, and **13 visual infographic/map cards** from Save Soil & FAO soil handbooks into a BM25 + semantic-dedup planner.
- Built a recurring **2D cartoon protagonist ("Raju Kaka")** with serialized 5-episode story arcs instead of disconnected one-off clips.
- Added an automated **Anti-Slop Linter** that rejects clichés, enforces a strict `[0-2s Hook] -> [2-6s Mechanism + Dialogue] -> [6-8s Payoff + SFX]` structure, and blocks topic repetition.

🔹 **Automated Video Generation + `ffmpeg` QA Gate**
- Orchestrates fresh **Gemini Veo** 9:16 video sessions (1 brand-new chat per clip to prevent multi-prompt video concatenation bugs).
- Every downloaded MP4 passes an automated `ffmpeg` / `ffprobe` quality gate: resolution, duration, brightness (`luma`), pixel motion (`motion_mad`), audio loudness (`dB`), plus **SHA-256 + perceptual `dHash`** duplicate detection.
- Supports `--stitch` mode to merge 10s episodes into **30s / 50s** full story compilations with normalized H.264/AAC audio.

🔹 **Zero-Server Cloud Publishing (GitHub Releases + `cron-job.org` + Meta Graph API)**
- Processed reels are synced to a **GitHub Release (`staged-reels`)** so heavy `.mp4` binaries never bloat Git history.
- Because GitHub Actions' native `cron` can drift 15–60+ minutes on the free tier, an external **`cron-job.org`** webhook triggers `workflow_dispatch` at **7:15 AM IST** sharp.
- The runner pulls the next staged reel, uploads it via Meta's `rupload.facebook.com` + Instagram Graph API (with automatic re-encoding fallback on `ProcessingFailedError`), logs the live permalink, prunes the posted release asset, and commits the updated status back to `main`.

**Where It Stands Today (Building in Public):**
- `200` manual Gemini/Veo reels shipped + `10` automated reels live so far (with `81` more generated/staged in the queue).
- **Reach:** Quality has visibly improved (peaking around **50K views** on a reel), though consistent repeatable virality is still a work in progress — which is why we're introducing **Raju Kaka**, a consistent recurring farmer character with multi-part serialized arcs.
- **The Real Bottleneck:** Instead of calling a paid Veo API directly with an API key, video generation currently depends on a **browser agent automating Gemini Chat** under a **Gemini Student subscription** (~3 videos per 6-hour reset). That single subscription is the main pillar holding up the generation loop right now.

🔹 **Why This Beats Paid APIs & SaaS Tools (Almost \$0 Cost)**
- **Near-free stack:** Local Python + BM25 RAG + `ffmpeg` + GitHub Actions + GitHub Releases + `cron-job.org` + Meta Graph API all run for **free**. The **only** paid piece is the **Gemini Student subscription**.
- **No per-second video API burn:** Paid video generation APIs charge per second of rendered video, which adds up fast across 100+ reels.
- **Full control vs. black-box SaaS:** Unlike Zapier/Make/Buffer-style tools, every step — anti-slop linting, `dHash` duplicate blocking, `--stitch` compilation, and Meta `rupload` retry/re-encode fallback — lives in versioned Python code I own.

I'd genuinely love your **honest review and opinions** on this setup:
- What do you think of this architecture?
- How would you **improve** it — especially to remove that single **Gemini Student subscription** bottleneck and turn consistent content quality into repeatable viral reach?

Check out the live reels here: https://www.instagram.com/abhiramravula/

Drop your thoughts or roast the stack in the comments! 👇

#AI #Automation #DevOps #GitHubActions #RAG #GenerativeAI #InstagramReels #Python #FFmpeg #SaveSoil #SustainableAgriculture

---

## 2. System Architecture Diagram

```mermaid
flowchart TD
    subgraph Knowledge["1. Multimodal Knowledge Base"]
        PDF["Save Soil & FAO Policy PDFs"]
        CSV_IN["Farmer Practices CSV"]
        INFO["Visual Infographics & Maps (13 Cards)"]
    end

    subgraph Planner["2. RAG & Anti-Slop Engine (Python)"]
        RAG["rag_content_planner.py\n(BM25 + Jaccard Dedup)"]
        LINT["Anti-Slop Linter\n(3-Beat Arc, Dialogue, SFX, Stats)"]
        CAL["Save_Soil_Reel_Content_Plan.csv\n(Single Source of Truth: 297 Days)"]
    end

    subgraph VideoGen["3. Video Generation & QA"]
        GEMINI["Gemini Chat (Veo 3, Portrait 9:16)\n1 Fresh Chat per Clip"]
        FFMPEG["generate_reels.py\n(ffmpeg QA: Luma, Motion MAD, Audio dB)"]
        HASH["SHA-256 + 64-bit Perceptual dHash\n(Duplicate Blocker)"]
        STITCH["--stitch Mode\n(Merge 10s Clips -> 30s/50s Reels)"]
    end

    subgraph Cloud["4. Punctual Cloud Publishing (7:15 AM IST)"]
        REL["GitHub Release: staged-reels\n(day_<N>.mp4 Binaries)"]
        CRON["cron-job.org Webhook\n(01:45 UTC / 7:15 AM IST Sharp)"]
        GHA["GitHub Actions Runner\n(daily_instagram_post.yml)"]
        META["publish_instagram.py\n(rupload + Meta Graph API)"]
        IG["Instagram Reels + Permalink Log"]
    end

    PDF --> RAG
    CSV_IN --> RAG
    INFO --> RAG
    RAG --> LINT --> CAL
    CAL --> GEMINI --> FFMPEG --> HASH
    FFMPEG --> STITCH
    HASH --> REL
    CRON -->|"workflow_dispatch"| GHA
    REL --> GHA
    CAL --> GHA
    GHA --> META --> IG
    META -->|"Auto-commit Status & Permalink"| CAL
```

---

## 3. Daily 7:15 AM IST Publishing Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Cron as cron-job.org (7:15 AM IST)
    participant GHA as GitHub Actions (Ubuntu)
    participant Rel as GitHub Release (staged-reels)
    participant Meta as Meta Graph API / rupload
    participant Repo as GitHub Repo (main)

    Cron->>GHA: POST /actions/workflows/.../dispatches
    GHA->>Repo: Checkout main & read Save_Soil_Reel_Content_Plan.csv
    GHA->>Rel: Download next 'Video Generated' asset (day_<N>.mp4)
    GHA->>Meta: Upload MP4 to rupload.facebook.com (3 retries + re-encode fallback)
    Meta-->>GHA: Container Status = FINISHED
    GHA->>Meta: Publish Reel + fetch live Instagram permalink
    GHA->>Rel: Prune published day_<N>.mp4 (stays under 1,000-asset cap)
    GHA->>Repo: Update CSV ('Posted (IG)') + published_log.json & push [skip ci]
```

---

## 4. 5-Slide LinkedIn Carousel Infographic Blueprint

> You can export these 5 slides in Canva / Figma / PowerPoint as a PDF carousel to pair with the LinkedIn post above.

### Slide 1 — Title Hook
- **Headline:** *How I Went From 200 Manual AI Reels to a Fully Automated Daily Instagram Pipeline*
- **Subhead:** *Turning manual Gemini + Veo prompting into an automated RAG, QA, and 7:15 AM IST GitHub Actions publishing system.*
- **Key Stat Badges:** `200 Manual Reels -> Automated` | `3,603 RAG Chunks` | `7:15 AM IST Auto-Post`

### Slide 2 — The 3 Problems I Had to Solve
1. **AI Slop & Repetition:** Generic prompts repeat clichés and hallucinate numbers → Solved with **BM25 RAG + Anti-Slop Linter + Serialized Protagonist ("Raju Kaka")**.
2. **Silent Video Glitches:** Reusing AI video chats concatenated old + new clips into 20s/30s mashups → Solved with **1 fresh chat per clip + `ffmpeg` duration/motion/dHash gates**.
3. **Unreliable Cloud Cron:** GitHub's native `schedule` drifted 15–60+ min → Solved with **`cron-job.org` → `workflow_dispatch`**.

### Slide 3 — Content Brain (Multimodal RAG)
- **Inputs:** Policy PDFs + Farmer Economics CSV + **13 Visual Infographic Cards**
- **Structure Enforced on Every Script:**
  - `[0–2s]` Visual Hook & Problem
  - `[2–6s]` Mechanism + Spoken `Dialogue:` + Verified Stat
  - `[6–8s]` Concrete Payoff + `SFX:`
- **Result:** Story-driven 5-episode seasons instead of random facts.

### Slide 4 — Media QA & Storage Architecture
- **Local `ffmpeg` Gate:** Checks `720x1280` 9:16, `<= 12.5s` (or `<= 90s` for `--stitch`), brightness (`luma`), pixel motion (`motion_mad`), audio loudness (`dB`), and perceptual `dHash` uniqueness.
- **Clean Git Repo:** Heavy `.mp4` files stay out of Git commits and live in **GitHub Releases (`staged-reels`)**, auto-pruned after posting.

### Slide 5 — Daily Cloud Publish Flow & Results
- **07:15 AM IST:** `cron-job.org` fires GitHub Actions (stabilized over the last 3–4 runs after native GitHub cron drifted).
- **07:16 AM IST:** Runner downloads `day_<N>.mp4`, uploads to Meta Graph API, verifies `FINISHED`, publishes Reel, and logs the Instagram permalink back to Git.
- **Honest Reality:** Quality is up (~50K peak views), and everything runs **nearly free** (except the **Gemini Student subscription**), though relying on a browser agent instead of a paid Veo API key is the single bottleneck. Next up: scaling **Raju Kaka** arcs and 30s–50s `--stitch` compilations.
