# LinkedIn Post & Architecture Kit — Save Soil AI Reels Automation

> Ready-to-publish LinkedIn post copy, Mermaid architecture diagrams, and a 5-slide infographic carousel blueprint for the **Save Soil Automated Instagram Reels Pipeline**.

---

## 1. Story-Driven LinkedIn Post Options (Pick Your Hook)

> Three narrative-first versions — each grounded in **personal purpose (Save Soil)**, the **200 manual reels → hands-free 7:15 AM IST** shift, the **\$0 stack + 1x Gemini Student subscription** bottleneck, and **Raju Kaka**.

---

### Option A — "200 Manual Reels → Hands-Free at 7:15 AM" (Final Ready-to-Post + Pairs with Meme Image)

I posted **200 Instagram Reels by hand** for a cause I believe in — until the manual grind almost broke my consistency.

Now, at **7:15 AM IST**, a new animated Reel goes live on my page while I'm completely hands-free. 🌍🌱

I didn't start this page for views, reviews, or to chase creator fame. I started because **#SaveSoil** felt like an all-round solution to almost everything — from climate change to water scarcity — and one of the rare places where **ecology and economy actually work together**.

For 200 days, I prompted **Gemini + Veo** manually, downloaded clips, wrote captions, and hit post myself. One reel crossed **~50K views**, and the quality kept improving. But willpower doesn't scale at 7 AM every single morning — so I engineered the repetitive work away:

🔹 **The Brain (Multimodal RAG + Anti-Slop Linter):** Indexed `3,603` chunks from Save Soil policy PDFs, farmer economics data, and **13 visual infographic cards** — then gave the series a recurring cartoon farmer protagonist (**Raju Kaka**) so every reel tells a connected story instead of random AI facts.
🔹 **The Quality Gate (`ffmpeg` + `dHash`):** Every clip goes through automated resolution, brightness, motion, audio loudness, and perceptual duplicate checks (and `--stitch` can merge 10s beats into 30s–50s episodes).
🔹 **The Hands-Free Publisher:** Heavy `.mp4`s live in **GitHub Releases**, an external **`cron-job.org`** webhook triggers **GitHub Actions** at **7:15 AM IST**, and Python publishes via the **Meta Graph API** — logging the live link back to Git.

**The honest reality (still a work in progress):**
- Over the last 10 days, **10 automated reels** have gone live — and the last **3–4 hit 7:15 AM IST right on schedule**.
- Almost **everything runs for free** (Python, `ffmpeg`, GitHub Actions, `cron-job.org`, Meta Graph API).
- The **only paid piece** — and the single pillar holding up video generation right now — is **1x Gemini Student subscription** driven by a browser agent instead of a paid Veo API key.

It's imperfect, held together by engineering grit and a student plan — but it lets me keep showing up for a cause I care about without burning out.

Live reels: https://www.instagram.com/abhiramravula/

What do you think of this kind of near-free automation setup — and how would you remove that single-pillar bottleneck? 👇

#SaveSoil #Automation #AI #DevOps #GitHubActions #Python #RAG #BuildInPublic #SustainableAgriculture

---

### Option B — "The One-Pillar Confession" (Best Paired with the Stack Meme Image)

Every morning at **7:15 AM IST**, a brand-new animated Reel publishes to my Instagram — **completely hands-free**.

And yes, this entire automation stack is precariously balanced on **one Gemini Student subscription**. 😅

What started as pure personal satisfaction — sharing **#SaveSoil** stories because the mission matters to me — turned into **200 manually prompted Gemini + Veo reels** (with one hitting **~50K views**). I didn't want to stop, I just wanted my mornings back.

So I built a nearly **\$0** pipeline using tools I already owned:
- **BM25 RAG + 13 Infographic Cards** (`3,603` chunks) + an **Anti-Slop Linter**
- **Raju Kaka** — a recurring 2D farmer character with multi-part storylines
- **`ffmpeg` + perceptual `dHash`** quality & duplicate checks
- **GitHub Releases + `cron-job.org` + GitHub Actions + Meta Graph API** for 7:15 AM IST publishing

**Where it's at:** 10 automated reels posted over the last 10 days (last 3–4 right on time at 7:15 AM IST). Still a work in progress — and because I don't pay for per-second video APIs, a browser agent automating Gemini Chat on a student plan is literally the single pillar keeping the whole stack standing.

Live page: https://www.instagram.com/abhiramravula/

Roast the architecture or tell me how you'd level it up! 👇

#BuildInPublic #AI #Python #GitHubActions #Automation #SaveSoil #GenerativeAI

---

### Option C — "Purpose First, Engineering Second" (Short & Punchy)

I didn't build an Instagram automation system to game an algorithm.
I built it because **#SaveSoil** mattered to me personally — and after **200 manual reels**, I needed a way to keep going without burning out.

Today, my page runs on a near-free pipeline (**Python, local RAG, `ffmpeg`, GitHub Actions, `cron-job.org`, Meta Graph API**) with just **one Gemini Student subscription** powering the video generation.

The result so far:
- **200 manual reels** shipped + **10 automated reels** live (last 3–4 hitting **7:15 AM IST** sharp)
- **~50K peak views** on a single reel
- A new recurring protagonist (**Raju Kaka**) turning dry soil policy into serialized stories

It's still rough around the edges — especially relying on a browser agent instead of a paid Veo API — but watching technology quietly handle the repetitive work for a cause you care about is unbeatable.

See it in action: https://www.instagram.com/abhiramravula/

Would love your honest thoughts on the stack and how you'd improve it! 👇

#SaveSoil #Automation #DevOps #AI #Python #BuildInPublic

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
