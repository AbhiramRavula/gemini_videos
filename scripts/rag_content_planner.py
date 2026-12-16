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


def chunk_text(text: str, max_words: int = 180, overlap_words: int = 40) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    step = max(1, max_words - overlap_words)
    for start in range(0, len(words), step):
        chunk = " ".join(words[start : start + max_words])
        if len(chunk) >= 80:
            chunks.append(chunk)
        if start + max_words >= len(words):
            break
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
            cleaned = re.sub(r"\s+", " ", raw)
            if len(cleaned) < 100 or is_noise_chunk(cleaned):
                continue
            for sub_idx, chunk in enumerate(chunk_text(cleaned), start=1):
                if is_noise_chunk(chunk):
                    continue
                _add_chunk(f"{pdf_name}#p{page_idx}c{sub_idx}", pdf_name, "pdf", region, page_idx, chunk)

    practice_count = 0
    if os.path.exists(PRACTICES_CSV):
        with open(PRACTICES_CSV, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row_idx, row in enumerate(reader, start=1):
                country = (row.get("Country or territory") or "").strip()
                practice = (row.get("Practice") or "").strip()
                desc = re.sub(r"\s+", " ", (row.get("Description and supporting text") or "")).strip()
                econ = re.sub(r"\s+", " ", (row.get("Economic benefits and following case studies") or "")).strip()
                if not practice or (not desc and not econ):
                    continue
                zone = (row.get("Agroecological zone") or "").strip()
                soils = (row.get("Soils") or "").strip()
                land_use = (row.get("Land use") or "").strip()
                parts = [f"{country} ({zone}, {land_use}, Soils: {soils}) — Practice: {practice}."]
                if desc:
                    parts.append(desc)
                if econ:
                    parts.append(f"Economic benefits & case studies: {econ}")
                full_text = " ".join(parts)
                # Keep chunks concise for BM25 parity with PDF chunks
                for sub_idx, chunk in enumerate(chunk_text(full_text, max_words=220, overlap_words=30), start=1):
                    _add_chunk(f"Practices.csv#r{row_idx}c{sub_idx}", "Practices.csv", "practice", country or "Global", row_idx, chunk)
                practice_count += 1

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
    print(f"Indexed {len(chunks)} chunks ({len(pdf_files)} PDFs + {practice_count} farmer practices) -> {INDEX_PATH}")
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


def cmd_suggest_untapped(count: int, region: str | None = None, source_type: str = "all") -> None:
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
        # Prefer fact-rich chunks with low overlap to existing entries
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
        # Deduplicate shared boilerplate across Global & Regional drafts
        if any(jaccard_similarity(c_tokens, st) >= 0.45 for st in selected_token_sets):
            continue
        seen_pages.add(page_key)
        selected_token_sets.append(c_tokens)
        selected.append((novelty, max_sim, new_nums, chunk))
        if len(selected) >= count:
            break

    scope = f" in region '{region}'" if region else ""
    print(f"Top {len(selected)} untapped source passages{scope} [source_type={source_type}] (low overlap with existing {len(entries)} entries):\n")
    for idx, (novelty, max_sim, new_nums, chunk) in enumerate(selected, start=1):
        nums_str = ", ".join(new_nums[:5]) if new_nums else "none"
        loc_label = "Row" if chunk.get("source_type") == "practice" else "Page"
        print(f"[{idx}] [{chunk.get('region', 'Global')}] {chunk['source']} — {loc_label} {chunk['page']} (overlap={max_sim:.2f}, new % stats={nums_str})")
        print(f"    {chunk['text'][:420]}...\n")


def cmd_coverage() -> None:
    index = load_index()
    entries = load_all_calendar_entries()

    pdf_counts = Counter(c.get("region", "Global") for c in index["chunks"] if c.get("source_type", "pdf") == "pdf")
    practice_total = sum(1 for c in index["chunks"] if c.get("source_type") == "practice")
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

    print(f"RAG Coverage Report ({len(index['sources'])} sources, {index['total_chunks']} chunks | {practice_total} farmer practice chunks | {len(entries)} calendar entries):\n")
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

    if issues == 0:
        print(f"[PASS] All {len(candidates)} candidate entries are unique (threshold={threshold:.2f}).")
    else:
        print(f"\nFound {issues} uniqueness issue(s). Revise flagged entries before adding.")
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Save Soil RAG & Uniqueness Planner")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("index", help="Build/rebuild RAG index from Source_documents/*.pdf")

    q_p = sub.add_parser("query", help="Search PDF & farmer practice chunks by topic/region")
    q_p.add_argument("text", help="Search query")
    q_p.add_argument("--top", type=int, default=6, help="Number of results")
    q_p.add_argument("--region", help="Optional region/country filter")
    q_p.add_argument("--source-type", choices=["all", "pdf", "practice"], default="all", help="Filter by source type")

    s_p = sub.add_parser("suggest-untapped", help="Surface untapped passages for new 10-day batches")
    s_p.add_argument("--count", type=int, default=10, help="Number of passages to suggest")
    s_p.add_argument("--region", help="Optional region/country filter")
    s_p.add_argument("--source-type", choices=["all", "pdf", "practice"], default="all", help="Filter by source type")

    sub.add_parser("coverage", help="Show indexed PDF & practice chunk counts vs calendar reel counts")

    c_p = sub.add_parser("check-unique", help="Validate a JSON list of candidate entries for uniqueness")
    c_p.add_argument("json_path", help="Path to candidate JSON list")
    c_p.add_argument("--threshold", type=float, default=0.38, help="Jaccard similarity warning threshold")

    args = parser.parse_args()
    if args.cmd == "index":
        build_index()
    elif args.cmd == "query":
        cmd_query(args.text, args.top, region=args.region, source_type=args.source_type)
    elif args.cmd == "suggest-untapped":
        cmd_suggest_untapped(args.count, region=args.region, source_type=args.source_type)
    elif args.cmd == "coverage":
        cmd_coverage()
    elif args.cmd == "check-unique":
        cmd_check_unique(args.json_path, args.threshold)


if __name__ == "__main__":
    main()
