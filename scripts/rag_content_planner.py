"""Local RAG & Deduplication Engine for Save Soil Reel Content Planning.

Indexes both PDFs in Source_documents/ into chunked passages with BM25-style
statistics, retrieves relevant or untapped policy/science facts, and validates
that new 10-day batches have no duplicate or near-duplicate ideas.
"""

import argparse
import csv
import glob
import json
import math
import os
import re
import sys
import unicodedata
from collections import Counter

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.config import load_all_items

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader

SOURCE_DIR = os.path.join(BASE_DIR, "Source_documents")
PRACTICES_CSV = os.path.join(SOURCE_DIR, "for farmers Save-Soil", "Practices.csv")
INFOGRAPHIC_JSON = os.path.join(SOURCE_DIR, "infographic_facts.json")
INDEX_PATH = os.path.join(SCRIPT_DIR, "rag_index.json")

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "were",
    "will", "with", "this", "these", "those", "their", "they", "them", "can", "also",
    "such", "more", "most", "into", "over", "under", "than", "between", "through",
    "soil", "soils", "savesoil", "save",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
    return [t for t in tokens if len(t) > 2 and t not in STOPWORDS]


def load_all_calendar_entries() -> list[dict]:
    """Load all calendar entries from Save_Soil_Reel_Content_Plan.csv."""
    return load_all_items()


def chunk_text(text: str, max_words: int = 180, overlap_sentences: int = 1, prefix: str = "") -> list[str]:
    """Split text into chunks aligned to sentence boundaries so passages never start mid-thought."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if not sentences:
        return []
    chunks = []
    cur: list[str] = []
    cur_words = 0
    for sent in sentences:
        w = len(sent.split())
        if cur and cur_words + w > max_words:
            body = " ".join(cur)
            full = f"{prefix}{body}".strip() if (prefix and not body.startswith(prefix.strip())) else body
            if len(full) >= 80:
                chunks.append(full)
            cur = cur[-overlap_sentences:] if overlap_sentences > 0 else []
            cur_words = sum(len(s.split()) for s in cur)
        cur.append(sent)
        cur_words += w
    if cur:
        body = " ".join(cur)
        full = f"{prefix}{body}".strip() if (prefix and not body.startswith(prefix.strip())) else body
        if len(full) >= 80:
            chunks.append(full)
    return chunks


def infer_region_from_pdf(pdf_name: str) -> str:
    prefix = pdf_name.split(" - ", 1)[0].strip() if " - " in pdf_name else ""
    mapping = {
        "Africa": "Africa",
        "Asia": "Asia",
        "Europe": "Europe",
        "LAC": "LAC",
        "MENA": "MENA",
        "North America": "North America",
        "Oceania": "Oceania",
    }
    return mapping.get(prefix, "Global")


def is_noise_chunk(text: str) -> bool:
    low = text.lower()
    if any(skip in low for skip in ("table of contents", "acknowledgement", "list of figures", "list of tables")):
        return True
    # Filter bibliography / reference list chunks packed with DOIs, URLs, or et al. citations
    url_hits = len(re.findall(r"https?://|doi\.org", low))
    year_parens = len(re.findall(r"\(\d{4}\)\.", text))
    if url_hits >= 2 or year_parens >= 2:
        return True
    return False


def _current_sources_meta() -> dict[str, int]:
    pdf_files = sorted(glob.glob(os.path.join(SOURCE_DIR, "*.pdf")))
    meta = {os.path.basename(p): int(os.path.getmtime(p)) for p in pdf_files}
    if os.path.exists(PRACTICES_CSV):
        meta["Practices.csv"] = int(os.path.getmtime(PRACTICES_CSV))
    if os.path.exists(INFOGRAPHIC_JSON):
        meta["infographic_facts.json"] = int(os.path.getmtime(INFOGRAPHIC_JSON))
    return meta


def build_index() -> dict:
    """Extract and index all PDFs in Source_documents/ and farmer Practices.csv."""
    pdf_files = sorted(glob.glob(os.path.join(SOURCE_DIR, "*.pdf")))
    if not pdf_files and not os.path.exists(PRACTICES_CSV):
        raise FileNotFoundError(f"No PDF files or Practices.csv found in {SOURCE_DIR}")

    chunks = []
    df = Counter()
    sources_meta = _current_sources_meta()

    def _add_chunk(cid: str, source: str, source_type: str, region: str, page: int, text: str) -> None:
        tokens = tokenize(text)
        if len(tokens) < 15:
            return
        tf = Counter(tokens)
        for term in tf:
            df[term] += 1
        chunks.append(
            {
                "id": cid,
                "source": source,
                "source_type": source_type,
                "region": region,
                "page": page,
                "text": text,
                "len": len(tokens),
                "tf": dict(tf),
            }
        )

    for pdf_path in pdf_files:
        pdf_name = os.path.basename(pdf_path)
        region = infer_region_from_pdf(pdf_name)
        reader = PdfReader(pdf_path)
        for page_idx, page in enumerate(reader.pages, start=1):
            raw = (page.extract_text() or "").strip()
            cleaned = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", raw).replace("\ufffd", "")).strip()
            if len(cleaned) < 100 or is_noise_chunk(cleaned):
                continue
            for sub_idx, chunk in enumerate(chunk_text(cleaned), start=1):
                if is_noise_chunk(chunk):
                    continue
                _add_chunk(f"{pdf_name}#p{page_idx}c{sub_idx}", pdf_name, "pdf", region, page_idx, chunk)

    def _clean_field(val: str | None) -> str:
        text = unicodedata.normalize("NFKC", val or "").replace("\ufffd", "")
        return re.sub(r"\s+", " ", text).strip()

    practice_count = 0
    if os.path.exists(PRACTICES_CSV):
        with open(PRACTICES_CSV, encoding="utf-8-sig", errors="replace", newline="") as f:
            reader = csv.DictReader(f)
            for row_idx, row in enumerate(reader, start=1):
                country = _clean_field(row.get("Country or territory"))
                practice = _clean_field(row.get("Practice"))
                desc = _clean_field(row.get("Description and supporting text"))
                econ = _clean_field(row.get("Economic benefits and following case studies"))
                if not practice or (not desc and not econ):
                    continue
                zone = _clean_field(row.get("Agroecological zone"))
                soils = _clean_field(row.get("Soils"))
                land_use = _clean_field(row.get("Land use"))
                header = f"{country} ({zone}, {land_use}, Soils: {soils}) — Practice: {practice}. "
                parts = [header.strip()]
                if desc:
                    parts.append(desc)
                if econ:
                    parts.append(f"Economic benefits & case studies: {econ}")
                full_text = " ".join(parts)
                # Keep each sub-chunk coherent with Country + Practice header
                for sub_idx, chunk in enumerate(chunk_text(full_text, max_words=220, overlap_sentences=1, prefix=header), start=1):
                    _add_chunk(f"Practices.csv#r{row_idx}c{sub_idx}", "Practices.csv", "practice", country or "Global", row_idx, chunk)
                practice_count += 1

    infographic_count = 0
    if os.path.exists(INFOGRAPHIC_JSON):
        with open(INFOGRAPHIC_JSON, encoding="utf-8") as f:
            cards = json.load(f)
        for card in cards:
            text_body = (
                f"{card.get('title', '')}. {card.get('text', '')} "
                f"Visual metaphor: {card.get('visual_metaphor', '')} "
                f"Key numbers: {', '.join(card.get('key_numbers', []))}"
            ).strip()
            _add_chunk(
                card.get("id", f"infographic_{infographic_count + 1}"),
                card.get("source", "infographic_facts.json"),
                "infographic",
                card.get("region", "Global"),
                int(card.get("page", 0)),
                text_body,
            )
            infographic_count += 1

    avg_len = sum(c["len"] for c in chunks) / max(1, len(chunks))
    index = {
        "total_chunks": len(chunks),
        "avg_len": avg_len,
        "sources": sources_meta,
        "df": dict(df),
        "chunks": chunks,
    }
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    print(f"Indexed {len(chunks)} chunks ({len(pdf_files)} PDFs + {practice_count} farmer practices + {infographic_count} infographics) -> {INDEX_PATH}")
    return index


def load_index() -> dict:
    current_sources = _current_sources_meta()
    if not os.path.exists(INDEX_PATH):
        return build_index()
    with open(INDEX_PATH, encoding="utf-8") as f:
        index = json.load(f)
    if index.get("sources") != current_sources:
        print("[RAG] Detected new or updated sources in Source_documents/ — rebuilding index...")
        return build_index()
    return index


def bm25_score(query_tokens: list[str], chunk: dict, index: dict, k1: float = 1.5, b: float = 0.75) -> float:
    n_docs = index["total_chunks"]
    avg_len = index["avg_len"]
    df = index["df"]
    tf_map = chunk["tf"]
    doc_len = chunk["len"]
    score = 0.0
    for term in query_tokens:
        if term not in tf_map:
            continue
        tf = tf_map[term]
        n_q = df.get(term, 0)
        idf = math.log(1.0 + (n_docs - n_q + 0.5) / (n_q + 0.5))
        denom = tf + k1 * (1.0 - b + b * (doc_len / max(1.0, avg_len)))
        score += idf * (tf * (k1 + 1.0)) / denom
    return score


def jaccard_similarity(tokens_a: set[str], tokens_b: set[str]) -> float:
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def cmd_query(query: str, top_k: int, region: str | None = None, source_type: str = "all") -> None:
    index = load_index()
    q_tokens = tokenize(query)
    if not q_tokens:
        print("Query has no searchable tokens after stopword removal.")
        return

    region_norm = region.strip().lower() if region else None
    scored = []
    for chunk in index["chunks"]:
        if source_type != "all" and chunk.get("source_type", "pdf") != source_type:
            continue
        if region_norm and region_norm not in chunk.get("region", "").lower():
            continue
        s = bm25_score(q_tokens, chunk, index)
        if s > 0:
            scored.append((s, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)

    scope = f" (region={region})" if region else ""
    print(f"Top {min(top_k, len(scored))} RAG matches for '{query}'{scope} [source_type={source_type}]:\n")
    for rank, (score, chunk) in enumerate(scored[:top_k], start=1):
        loc_label = "Row" if chunk.get("source_type") == "practice" else "Page"
        print(f"[{rank}] ({score:.2f}) [{chunk.get('region', 'Global')}] {chunk['source']} — {loc_label} {chunk['page']}")
        print(f"    {chunk['text'][:380]}...\n")

    entries = load_all_calendar_entries()
    q_set = set(q_tokens)
    related = []
    for item in entries:
        item_tokens = set(tokenize(f"{item['theme']} {item['hook']} {item.get('stat', '')}"))
        sim = jaccard_similarity(q_set, item_tokens)
        if sim > 0.08:
            related.append((sim, item))
    related.sort(key=lambda x: x[0], reverse=True)
    if related:
        print("Existing calendar entries on similar topics (DO NOT REPEAT):")
        for _, item in related[:8]:
            print(f"  - Day {item['day']}: {item['theme']} ({item['region']})")


PROTAGONIST_NAME = "Raju Kaka"
PROTAGONIST_DESCRIPTOR = (
    "Raju Kaka, a warm 50-year-old Indian smallholder farmer with sun-weathered skin, "
    "thick salt-and-pepper handlebar mustache, bright marigold-yellow turban, "
    "rolled-up indigo cotton kurta, mud-speckled off-white dhoti, and brass soil trowel"
)

EPISODE_ARCS = [
    ("Ep 1: The Farm Crisis / Hook", "Open with Raju Kaka facing a relatable Indian farm problem that hooks viewers in 0-2s."),
    ("Ep 2: Testing the Myth", "Raju Kaka tests a common farming myth on his 1-acre plot and gets surprised by the data."),
    ("Ep 3: Global-to-Local Proof", "Raju Kaka discovers how farmers abroad solved his exact problem and tries it at home."),
    ("Ep 4: Underground Discovery", "Raju Kaka looks below his boots to see how microbes, roots, or worms react."),
    ("Ep 5: Harvest Payoff & Cliffhanger", "Raju Kaka sees the measurable payoff and teases the next season's soil challenge."),
]

STORY_FORMATS = [
    ("Side-by-Side Split-Screen Trial", "Compare Practice A vs. Practice B with a clear measurable outcome."),
    ("Receipt / Cost-Benefit Breakdown", "Show an itemized farm bill or yield receipt before vs. after 3–6% SOM."),
    ("Myth-vs-Data Duel", "Open with a common farming myth, then debunk it with one hard number."),
    ("Satirical Infomercial / Product Ad", "Parody a chemical 'quick fix' before revealing the biological solution."),
    ("Courtroom Cross-Examination", "Put a soil-depleting habit on trial with earthworms/crops as witnesses."),
    ("Nature-Documentary Parody", "Narrate a tiny soil organism's daily job like a high-stakes wildlife film."),
    ("Time-Lapse Cause-and-Effect Chain", "Trace a 3-step chain reaction from soil practice -> water/nutrients -> harvest."),
    ("Historical Policy Flashback", "Show the exact year/law that turned degradation around in a real country."),
    ("Microscope / Underground POV", "Camera dives below the boots into root-microbe trade highways."),
    ("Farmer Roundtable / Field Lab", "Two farmers compare notes over a real soil test or crop trial."),
]

BANNED_AI_SLOP = [
    "tapestry", "delve", "game-changer", "game changer", "unlock the secret",
    "symphony", "testament", "in today's fast-paced", "fast-paced world",
    "breathtaking", "awe-inspiring", "beacon of hope", "paradigm shift",
]

REPEATED_TROPES = [
    "earthworm wearing", "tiny beret", "traffic-cop", "piggy bank",
    "gauge flashes", "meter ticks", "blinks red", "farmers smile as",
]


def _select_untapped(count: int, region: str | None = None, source_type: str = "all") -> tuple[list, int]:
    index = load_index()
    entries = load_all_calendar_entries()

    existing_token_sets = [
        set(tokenize(f"{e['theme']} {e['hook']} {e.get('stat', '')}"))
        for e in entries
    ]
    existing_nums = set()
    for e in entries:
        existing_nums.update(re.findall(r"\d+(?:\.\d+)?%", f"{e['theme']} {e.get('stat', '')} {e['caption']}"))

    region_norm = region.strip().lower() if region else None
    candidates = []
    for chunk in index["chunks"]:
        if source_type != "all" and chunk.get("source_type", "pdf") != source_type:
            continue
        if region_norm and region_norm not in chunk.get("region", "").lower():
            continue
        text = chunk["text"]
        if chunk.get("source_type", "pdf") == "pdf" and is_noise_chunk(text):
            continue
        c_tokens = set(chunk["tf"].keys())
        max_sim = max((jaccard_similarity(c_tokens, et) for et in existing_token_sets), default=0.0)
        chunk_nums = set(re.findall(r"\d+(?:\.\d+)?%", text))
        new_nums = chunk_nums - existing_nums
        novelty = (1.0 - max_sim) + 0.15 * min(3, len(new_nums))
        candidates.append((novelty, max_sim, sorted(new_nums), c_tokens, chunk))

    candidates.sort(key=lambda x: x[0], reverse=True)
    selected = []
    seen_pages = set()
    selected_token_sets = []
    for novelty, max_sim, new_nums, c_tokens, chunk in candidates:
        bucket = chunk["page"] if chunk.get("source_type") == "practice" else chunk["page"] // 3
        page_key = (chunk["source"], bucket)
        if page_key in seen_pages:
            continue
        if any(jaccard_similarity(c_tokens, st) >= 0.45 for st in selected_token_sets):
            continue
        seen_pages.add(page_key)
        selected_token_sets.append(c_tokens)
        selected.append((novelty, max_sim, new_nums, chunk))
        if len(selected) >= count:
            break
    return selected, len(entries)


def cmd_suggest_untapped(count: int, region: str | None = None, source_type: str = "all") -> None:
    selected, total_entries = _select_untapped(count, region=region, source_type=source_type)
    scope = f" in region '{region}'" if region else ""
    print(f"Top {len(selected)} untapped source passages{scope} [source_type={source_type}] (low overlap with existing {total_entries} entries):\n")
    for idx, (novelty, max_sim, new_nums, chunk) in enumerate(selected, start=1):
        nums_str = ", ".join(new_nums[:5]) if new_nums else "none"
        loc_label = "Row" if chunk.get("source_type") == "practice" else "Page"
        print(f"[{idx}] [{chunk.get('region', 'Global')}] {chunk['source']} — {loc_label} {chunk['page']} (overlap={max_sim:.2f}, new % stats={nums_str})")
        print(f"    {chunk['text'][:420]}...\n")


def cmd_draft_brief(count: int, region: str | None = None, source_type: str = "all") -> None:
    """Pair untapped RAG passages with rotated non-repeating storytelling formats & anti-slop rules."""
    selected, total_entries = _select_untapped(count, region=region, source_type=source_type)
    entries = load_all_calendar_entries()
    recent_text = " ".join(
        f"{e.get('style', '')} {e.get('hook', '')} {e.get('prompt', '')}".lower()
        for e in entries[-10:]
    )
    # Put formats not seen in the last 10 days first
    ranked_formats = sorted(
        STORY_FORMATS,
        key=lambda f: 1 if f[0].split()[0].lower() in recent_text else 0,
    )

    print(f"Serialized Draft Briefs ({len(selected)} slots | Protagonist: {PROTAGONIST_NAME} | Reference: assets/raju_kaka_character_sheet.jpg):\n")
    print(f"Frozen Descriptor: {PROTAGONIST_DESCRIPTOR}\n")
    for idx, (_, max_sim, new_nums, chunk) in enumerate(selected):
        fmt_name, fmt_guide = ranked_formats[idx % len(ranked_formats)]
        ep_name, ep_goal = EPISODE_ARCS[idx % len(EPISODE_ARCS)]
        loc_label = "Row" if chunk.get("source_type") == "practice" else "Page"
        print(f"--- Slot {idx + 1} [{ep_name}]: {fmt_name} ---")
        print(f"  Arc Goal    : {ep_goal}")
        print(f"  Format Goal : {fmt_guide}")
        print(f"  Source      : [{chunk.get('region', 'Global')}] {chunk['source']} ({loc_label} {chunk['page']}, overlap={max_sim:.2f})")
        print(f"  New % Stats : {', '.join(new_nums[:5]) if new_nums else 'use concrete number/law from excerpt'}")
        print(f"  Excerpt     : {chunk['text'][:460]}...\n")


def lint_entries(candidates: list[dict], existing: list[dict]) -> list[str]:
    """Check candidate entries for AI-slop clichés, trope repetition, missing 3-beat arc, and ungrounded stats."""
    warnings: list[str] = []
    recent_prompts = " ".join(e.get("prompt", "").lower() for e in existing[-5:])
    batch_tropes: Counter = Counter()

    for cand in candidates:
        day = cand.get("day")
        prompt = cand.get("prompt", "")
        caption = cand.get("caption", "")
        stat = (cand.get("stat") or "").strip()
        combined = f"{prompt} {caption} {cand.get('hook', '')}".lower()

        for phrase in BANNED_AI_SLOP:
            if phrase in combined:
                warnings.append(f"[SLOP] Day {day}: banned cliché '{phrase}'")

        for buzz in ("vibrant", "glowing", "thriving"):
            if combined.count(buzz) > 1:
                warnings.append(f"[SLOP] Day {day}: overused filler '{buzz}' ({combined.count(buzz)}x)")

        for trope in REPEATED_TROPES:
            if trope in prompt.lower():
                batch_tropes[trope] += 1
                if trope in recent_prompts or batch_tropes[trope] > 1:
                    warnings.append(f"[TROPE] Day {day}: repeated visual trope '{trope}'")

        for marker in ("[0-2s]", "[2-6s]", "[6-8s]", "SFX:", "Text overlay:"):
            if marker.lower() not in prompt.lower():
                warnings.append(f"[LOGIC] Day {day}: missing '{marker}' in prompt")

        m_ov = re.search(r'Text overlay\s*:\s*"([^"]+)"', prompt, re.IGNORECASE)
        if m_ov:
            ov_words = len(m_ov.group(1).split())
            if ov_words > 9:
                warnings.append(f"[OVERLAY] Day {day}: Text overlay too long for 2s hook ({ov_words} words > 9)")

        if "raju kaka" not in prompt.lower() and "kaka" not in prompt.lower():
            warnings.append(f"[PROTAGONIST] Day {day}: prompt missing recurring protagonist 'Raju Kaka'")

        if "dialogue:" not in prompt.lower() and not re.search(r'(says|asks|exclaims|whispers)\s*[,:]?\s*"', prompt, re.IGNORECASE):
            warnings.append(f"[VOICE] Day {day}: prompt lacks spoken Dialogue line for native Veo speech")

        if "?" not in caption and not re.search(r"\b(share|send|comment|tag|save|part|episode|follow)\b", caption, re.IGNORECASE):
            warnings.append(f"[CTA] Day {day}: caption lacks a question (?) or share/episode CTA")

        if not stat or stat == "—" or not re.search(r"\d|law|act|unccd|fao|cap|policy", stat, re.IGNORECASE):
            warnings.append(f"[UNGROUNDED] Day {day}: 'stat' lacks concrete number, law, or case reference")

        for field_name in ("theme", "hook", "prompt", "stat", "caption"):
            if "\ufffd" in (cand.get(field_name) or ""):
                warnings.append(f"[ENCODING] Day {day}: '{field_name}' contains replacement char '\\ufffd'")

    return warnings


def cmd_coverage() -> None:
    index = load_index()
    entries = load_all_calendar_entries()

    pdf_counts = Counter(c.get("region", "Global") for c in index["chunks"] if c.get("source_type", "pdf") == "pdf")
    practice_total = sum(1 for c in index["chunks"] if c.get("source_type") == "practice")
    infographic_total = sum(1 for c in index["chunks"] if c.get("source_type") == "infographic")
    entry_counts = Counter()
    for e in entries:
        reg = e.get("region", "").lower()
        if "mena" in reg or "middle east" in reg or "iran" in reg or "egypt" in reg:
            entry_counts["MENA"] += 1
        elif any(k in reg for k in ("africa", "kenya", "ethiopia", "nigeria")):
            entry_counts["Africa"] += 1
        elif any(k in reg for k in ("india", "asia", "china", "japan", "mongolia", "indonesia", "kazakhstan")):
            entry_counts["Asia"] += 1
        elif any(k in reg for k in ("europe", "eu", "ukraine", "uk", "france")):
            entry_counts["Europe"] += 1
        elif any(k in reg for k in ("latin", "lac", "argentina", "brazil", "caribbean", "amazon")):
            entry_counts["LAC"] += 1
        elif "north america" in reg or "us" in reg:
            entry_counts["North America"] += 1
        elif "oceania" in reg or "pacific" in reg or "australia" in reg or "fiji" in reg:
            entry_counts["Oceania"] += 1
        else:
            entry_counts["Global"] += 1

    print(f"RAG Coverage Report ({len(index['sources'])} sources, {index['total_chunks']} chunks | {practice_total} farmer practice chunks | {infographic_total} infographic cards | {len(entries)} calendar entries):\n")
    print(f"{'Region':<16} {'PDF Chunks':>12} {'Calendar Reels':>16}")
    print("-" * 46)
    for region in sorted(set(pdf_counts) | set(entry_counts)):
        print(f"{region:<16} {pdf_counts[region]:>12} {entry_counts[region]:>16}")


def cmd_check_unique(json_path: str, threshold: float) -> None:
    with open(json_path, encoding="utf-8") as f:
        candidates = json.load(f)
    if not isinstance(candidates, list):
        raise ValueError("Candidate JSON must be a list of entry dicts.")

    existing = load_all_calendar_entries()
    existing_days = {str(e["day"]) for e in existing}
    existing_themes = {e["theme"].strip().lower(): e["day"] for e in existing}
    existing_sets = [
        (e["day"], e["theme"], set(tokenize(f"{e['theme']} {e['hook']} {e.get('stat', '')}")))
        for e in existing
    ]

    issues = 0
    for cand in candidates:
        day = cand.get("day")
        theme = cand.get("theme", "").strip()
        if str(day) in existing_days:
            print(f"[FAIL] Duplicate day: {day}")
            issues += 1
        if theme.lower() in existing_themes:
            print(f"[FAIL] Exact duplicate theme '{theme}' (matches Day {existing_themes[theme.lower()]})")
            issues += 1

        c_set = set(tokenize(f"{theme} {cand.get('hook', '')} {cand.get('stat', '')}"))
        for e_day, e_theme, e_set in existing_sets:
            sim = jaccard_similarity(c_set, e_set)
            if sim >= threshold:
                print(f"[WARN] Day {day} '{theme}' has {sim:.2f} similarity with Day {e_day} '{e_theme}'")
                issues += 1

        # Also check intra-batch duplicates
        existing_days.add(str(day))
        existing_themes[theme.lower()] = day
        existing_sets.append((day, theme, c_set))

    lint_issues = lint_entries(candidates, existing)
    for w in lint_issues:
        print(w)
    issues += len(lint_issues)

    if issues == 0:
        print(f"[PASS] All {len(candidates)} candidate entries are unique and passed anti-slop lint (threshold={threshold:.2f}).")
    else:
        print(f"\nFound {issues} issue(s). Revise flagged entries before adding.")
        sys.exit(1)


def cmd_lint_batch(json_path: str) -> None:
    with open(json_path, encoding="utf-8") as f:
        candidates = json.load(f)
    if not isinstance(candidates, list):
        raise ValueError("Candidate JSON must be a list of entry dicts.")
    existing = load_all_calendar_entries()
    warnings = lint_entries(candidates, existing)
    if not warnings:
        print(f"[PASS] All {len(candidates)} entries passed anti-slop, trope, 3-beat logic, and stat checks.")
    else:
        for w in warnings:
            print(w)
        print(f"\nFound {len(warnings)} anti-slop warning(s).")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Save Soil RAG & Uniqueness Planner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("index", help="Build/rebuild RAG index from Source_documents/*.pdf")

    q_p = sub.add_parser("query", help="Search PDF & farmer practice chunks by topic/region")
    q_p.add_argument("text", help="Search query")
    q_p.add_argument("--top", type=int, default=6, help="Number of results")
    q_p.add_argument("--region", help="Optional region/country filter")
    q_p.add_argument("--source-type", choices=["all", "pdf", "practice", "infographic"], default="all", help="Filter by source type")

    s_p = sub.add_parser("suggest-untapped", help="Surface untapped passages for new 10-day batches")
    s_p.add_argument("--count", type=int, default=10, help="Number of passages to suggest")
    s_p.add_argument("--region", help="Optional region/country filter")
    s_p.add_argument("--source-type", choices=["all", "pdf", "practice", "infographic"], default="all", help="Filter by source type")

    b_p = sub.add_parser("draft-brief", help="Generate creative draft briefs rotating non-repeating storytelling formats")
    b_p.add_argument("--count", type=int, default=10, help="Number of briefs to generate")
    b_p.add_argument("--region", help="Optional region/country filter")
    b_p.add_argument("--source-type", choices=["all", "pdf", "practice", "infographic"], default="all", help="Filter by source type")

    l_p = sub.add_parser("lint-batch", help="Run anti-slop, trope-repetition, 3-beat logic, and stat checks on candidate JSON")
    l_p.add_argument("json_path", help="Path to candidate JSON list")

    sub.add_parser("coverage", help="Show indexed PDF & practice chunk counts vs calendar reel counts")

    c_p = sub.add_parser("check-unique", help="Validate a JSON list of candidate entries for uniqueness & anti-slop")
    c_p.add_argument("json_path", help="Path to candidate JSON list")
    c_p.add_argument("--threshold", type=float, default=0.38, help="Jaccard similarity warning threshold")

    args = parser.parse_args()
    if args.cmd == "index":
        build_index()
    elif args.cmd == "query":
        cmd_query(args.text, args.top, region=args.region, source_type=args.source_type)
    elif args.cmd == "suggest-untapped":
        cmd_suggest_untapped(args.count, region=args.region, source_type=args.source_type)
    elif args.cmd == "draft-brief":
        cmd_draft_brief(args.count, region=args.region, source_type=args.source_type)
    elif args.cmd == "lint-batch":
        cmd_lint_batch(args.json_path)
    elif args.cmd == "coverage":
        cmd_coverage()
    elif args.cmd == "check-unique":
        cmd_check_unique(args.json_path, args.threshold)


if __name__ == "__main__":
    main()
