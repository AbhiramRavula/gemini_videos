"""Local RAG & Deduplication Engine for Save Soil Reel Content Planning.

Indexes both PDFs in Source_documents/ into chunked passages with BM25-style
statistics, retrieves relevant or untapped policy/science facts, and validates
that new 10-day batches have no duplicate or near-duplicate ideas.
"""

import argparse
import glob
import importlib.util
import json
import math
import os
import re
import sys
from collections import Counter

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
SOURCE_DIR = os.path.join(BASE_DIR, "Source_documents")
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
    """Load all DAYS_* lists from part1.py, part2.py, ..., partN.py."""
    entries = []
    part_files = sorted(glob.glob(os.path.join(BASE_DIR, "part*.py")))
    for path in part_files:
        mod_name = os.path.splitext(os.path.basename(path))[0]
        spec = importlib.util.spec_from_file_location(mod_name, path)
        if not spec or not spec.loader:
            continue
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for attr in dir(mod):
            if attr.startswith("DAYS_") and isinstance(getattr(mod, attr), list):
                entries.extend(getattr(mod, attr))
    return entries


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


def build_index() -> dict:
    """Extract and index all pages from PDFs in Source_documents/."""
    pdf_files = sorted(glob.glob(os.path.join(SOURCE_DIR, "*.pdf")))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in {SOURCE_DIR}")

    chunks = []
    df = Counter()
    for pdf_path in pdf_files:
        pdf_name = os.path.basename(pdf_path)
        reader = PdfReader(pdf_path)
        for page_idx, page in enumerate(reader.pages, start=1):
            raw = (page.extract_text() or "").strip()
            cleaned = re.sub(r"\s+", " ", raw)
            if len(cleaned) < 100:
                continue
            for sub_idx, chunk in enumerate(chunk_text(cleaned), start=1):
                tokens = tokenize(chunk)
                if len(tokens) < 15:
                    continue
                tf = Counter(tokens)
                for term in tf:
                    df[term] += 1
                chunks.append(
                    {
                        "id": f"{pdf_name}#p{page_idx}c{sub_idx}",
                        "source": pdf_name,
                        "page": page_idx,
                        "text": chunk,
                        "len": len(tokens),
                        "tf": dict(tf),
                    }
                )

    avg_len = sum(c["len"] for c in chunks) / max(1, len(chunks))
    index = {
        "total_chunks": len(chunks),
        "avg_len": avg_len,
        "df": dict(df),
        "chunks": chunks,
    }
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)
    print(f"Indexed {len(chunks)} chunks from {len(pdf_files)} PDFs -> {INDEX_PATH}")
    return index


def load_index() -> dict:
    if not os.path.exists(INDEX_PATH):
        return build_index()
    with open(INDEX_PATH, encoding="utf-8") as f:
        return json.load(f)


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


def cmd_query(query: str, top_k: int) -> None:
    index = load_index()
    q_tokens = tokenize(query)
    if not q_tokens:
        print("Query has no searchable tokens after stopword removal.")
        return

    scored = []
    for chunk in index["chunks"]:
        s = bm25_score(q_tokens, chunk, index)
        if s > 0:
            scored.append((s, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)

    print(f"Top {min(top_k, len(scored))} RAG matches for '{query}':\n")
    for rank, (score, chunk) in enumerate(scored[:top_k], start=1):
        print(f"[{rank}] ({score:.2f}) {chunk['source']} — Page {chunk['page']}")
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


def cmd_suggest_untapped(count: int) -> None:
    index = load_index()
    entries = load_all_calendar_entries()

    existing_token_sets = [
        set(tokenize(f"{e['theme']} {e['hook']} {e.get('stat', '')}"))
        for e in entries
    ]
    existing_nums = set()
    for e in entries:
        existing_nums.update(re.findall(r"\d+(?:\.\d+)?%", f"{e['theme']} {e.get('stat', '')} {e['caption']}"))

    candidates = []
    for chunk in index["chunks"]:
        text = chunk["text"]
        if any(skip in text.lower() for skip in ("table of contents", "references", "bibliography", "acknowledgement")):
            continue
        c_tokens = set(chunk["tf"].keys())
        max_sim = max((jaccard_similarity(c_tokens, et) for et in existing_token_sets), default=0.0)
        chunk_nums = set(re.findall(r"\d+(?:\.\d+)?%", text))
        new_nums = chunk_nums - existing_nums
        # Prefer fact-rich chunks with low overlap to existing entries
        novelty = (1.0 - max_sim) + 0.15 * min(3, len(new_nums))
        candidates.append((novelty, max_sim, sorted(new_nums), chunk))

    candidates.sort(key=lambda x: x[0], reverse=True)
    selected = []
    seen_pages = set()
    for novelty, max_sim, new_nums, chunk in candidates:
        page_key = (chunk["source"], chunk["page"] // 3)
        if page_key in seen_pages:
            continue
        seen_pages.add(page_key)
        selected.append((novelty, max_sim, new_nums, chunk))
        if len(selected) >= count:
            break

    print(f"Top {len(selected)} untapped source passages (low overlap with existing {len(entries)} entries):\n")
    for idx, (novelty, max_sim, new_nums, chunk) in enumerate(selected, start=1):
        nums_str = ", ".join(new_nums[:5]) if new_nums else "none"
        print(f"[{idx}] {chunk['source']} — Page {chunk['page']} (overlap={max_sim:.2f}, new % stats={nums_str})")
        print(f"    {chunk['text'][:420]}...\n")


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

    q_p = sub.add_parser("query", help="Search PDF chunks by topic/region and show related existing days")
    q_p.add_argument("text", help="Search query")
    q_p.add_argument("--top", type=int, default=6, help="Number of results")

    s_p = sub.add_parser("suggest-untapped", help="Surface untapped PDF passages for new 10-day batches")
    s_p.add_argument("--count", type=int, default=10, help="Number of passages to suggest")

    c_p = sub.add_parser("check-unique", help="Validate a JSON list of candidate entries for uniqueness")
    c_p.add_argument("json_path", help="Path to candidate JSON list")
    c_p.add_argument("--threshold", type=float, default=0.38, help="Jaccard similarity warning threshold")

    args = parser.parse_args()
    if args.cmd == "index":
        build_index()
    elif args.cmd == "query":
        cmd_query(args.text, args.top)
    elif args.cmd == "suggest-untapped":
        cmd_suggest_untapped(args.count)
    elif args.cmd == "check-unique":
        cmd_check_unique(args.json_path, args.threshold)


if __name__ == "__main__":
    main()
