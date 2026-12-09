"""Extract structured topic digests from the Save Soil PDF policy drafts and audit existing calendar coverage."""

import json
import os
import re
import sys
from pypdf import PdfReader

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from part1 import DAYS_1_60
from part2 import DAYS_61_125
from part3 import DAYS_126_END

ASIA_PDF = os.path.join(BASE_DIR, "Source_documents", "Asia - Soil Revitalization Global Policy Draft.pdf")
GLOBAL_PDF = os.path.join(BASE_DIR, "Source_documents", "Soil Revitalization Global Policy Draft.pdf")
OUT_DIGEST = os.path.join(BASE_DIR, "scripts", "pdf_digest.json")


def extract_pages_text(pdf_path: str, page_numbers_1based: list[int]) -> dict[str, str]:
    reader = PdfReader(pdf_path)
    total = len(reader.pages)
    result = {}
    for p in page_numbers_1based:
        if 1 <= p <= total:
            txt = (reader.pages[p - 1].extract_text() or "").strip()
            # Collapse excessive whitespace while preserving paragraphs
            txt = re.sub(r"[ \t]+", " ", txt)
            result[str(p)] = txt
    return result


def build_existing_index() -> list[dict]:
    items = DAYS_1_60 + DAYS_61_125 + DAYS_126_END
    return [
        {
            "day": x["day"],
            "theme": x["theme"],
            "hook": x["hook"],
            "pillar": x["pillar"],
            "region": x["region"],
            "stat": x.get("stat", "—"),
        }
        for x in items
    ]


def main() -> None:
    # Target untapped sections across Asia PDF (pages 1-based in PDF)
    asia_pages = list(range(38, 63))  # Ch 3.2 Asia threats, ramifications, policies, monitoring, Ch 4 intro
    # Target untapped sections across Global PDF (Ch 1.8-1.9, Ch 2.1-2.6, Ch 3.2-3.8 highlights, Ch 4 Solution Matrix)
    global_pages = [
        15, 16, 17, 18, 19, 24, 25, 26,  # Migration, SDGs, Soil Diversity, SSM principles
        37, 42, 45, 50,                  # African Union highlights
        95, 98, 102, 110, 118,           # Europe / EU / UK / Ukraine
        132, 136, 142, 150,              # Latin America & Caribbean
        167, 170, 175, 182,              # MENA
        192, 196, 202, 210,              # North America
        220, 224, 230, 238,              # Oceania
        248, 249, 251, 253, 254, 255,    # Ch 4 Solution Matrix
    ]

    digest = {
        "existing_count": len(DAYS_1_60) + len(DAYS_61_125) + len(DAYS_126_END),
        "existing_entries": build_existing_index(),
        "asia_pdf_pages": extract_pages_text(ASIA_PDF, asia_pages),
        "global_pdf_pages": extract_pages_text(GLOBAL_PDF, global_pages),
    }

    os.makedirs(os.path.dirname(OUT_DIGEST), exist_ok=True)
    with open(OUT_DIGEST, "w", encoding="utf-8") as f:
        json.dump(digest, f, indent=2, ensure_ascii=False)
    print(f"Wrote {OUT_DIGEST} ({os.path.getsize(OUT_DIGEST)} bytes)")
    print(f"Indexed {len(digest['asia_pdf_pages'])} Asia pages and {len(digest['global_pdf_pages'])} Global pages.")


if __name__ == "__main__":
    main()
