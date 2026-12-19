import csv
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from xml.sax.saxutils import escape

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from scripts.config import load_all_items

OUTPUT_XLSX = os.path.join(BASE_DIR, "Save_Soil_Reel_Content_Plan.xlsx")
OUTPUT_CSV = os.path.join(BASE_DIR, "Save_Soil_Reel_Content_Plan.csv")
OUTPUT_MD = os.path.join(BASE_DIR, "Save_Soil_Reel_Content_Plan.md")


def clean_xml_text(text: str) -> str:
    """Strip characters disallowed in XML 1.0 while preserving tabs/newlines and emojis."""
    if text is None:
        return ""
    s = str(text)
    return re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]", "", s)


def extract_text_overlay(item: dict) -> str:
    if item.get("text_overlay_override"):
        return item["text_overlay_override"]
    prompt = item.get("prompt", "")
    # Match Text overlay: "..." or red text: "..."
    m = re.search(r'(?:Text overlay|red text)\s*:\s*"([^"]+)"', prompt, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'(?:Text overlay|red text)\s*:\s*(.+)$', prompt, re.IGNORECASE)
    if m2:
        return m2.group(1).strip().strip('"')
    return "—"


def extract_hashtags(caption: str) -> str:
    tags = re.findall(r"#[A-Za-z0-9_]+", caption or "")
    if not tags:
        return "—"
    # Preserve order, deduplicate
    seen = set()
    unique_tags = []
    for t in tags:
        if t not in seen:
            seen.add(t)
            unique_tags.append(t)
    return " ".join(unique_tags)


def col_letter(idx: int) -> str:
    """1-based column index to Excel column letter."""
    result = ""
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        result = chr(65 + rem) + result
    return result


def estimate_row_height(values: list, widths: list, min_h: float = 22.0, max_h: float = 260.0) -> float:
    max_lines = 1
    for val, w in zip(values, widths):
        s = str(val or "")
        if not s:
            continue
        effective_chars = max(int(w * 0.9), 8)
        lines = 0
        for para in s.split("\n"):
            lines += max(1, (len(para) + effective_chars - 1) // effective_chars)
        if lines > max_lines:
            max_lines = lines
    h = max_lines * 15.0 + 10.0
    return round(min(max(h, min_h), max_h), 1)


def make_cell_xml(col_idx: int, row_idx: int, value, style_id: int, force_string: bool = False) -> str:
    ref = f"{col_letter(col_idx)}{row_idx}"
    if isinstance(value, int) and not force_string:
        return f'<c r="{ref}" s="{style_id}" t="n"><v>{value}</v></c>'
    txt = escape(clean_xml_text(value))
    return f'<c r="{ref}" s="{style_id}" t="inlineStr"><is><t xml:space="preserve">{txt}</t></is></c>'


def build_sheet_xml(
    rows: list,
    col_widths: list,
    freeze_top_row: bool = False,
    auto_filter_ref: str = "",
    tab_selected: bool = False,
) -> str:
    """
    rows: list of dicts with:
      - 'cells': list of (value, style_id, force_string)
      - 'height': optional float
    """
    cols_xml = "".join(
        f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
        for i, w in enumerate(col_widths, start=1)
    )

    sheet_view_attrs = 'tabSelected="1" ' if tab_selected else ""
    if freeze_top_row:
        sheet_views_xml = (
            f'<sheetViews><sheetView {sheet_view_attrs}workbookViewId="0">'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
            '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>'
            "</sheetView></sheetViews>"
        )
    else:
        sheet_views_xml = (
            f'<sheetViews><sheetView {sheet_view_attrs}workbookViewId="0"/></sheetViews>'
        )

    rows_xml_parts = []
    for r_idx, row_spec in enumerate(rows, start=1):
        cells = row_spec["cells"]
        height = row_spec.get("height")
        if height is None:
            height = estimate_row_height([c[0] for c in cells], col_widths)
        cells_xml = "".join(
            make_cell_xml(c_idx, r_idx, val, style_id, force_str)
            for c_idx, (val, style_id, force_str) in enumerate(cells, start=1)
        )
        rows_xml_parts.append(
            f'<row r="{r_idx}" ht="{height}" customHeight="1">{cells_xml}</row>'
        )

    auto_filter_xml = f'<autoFilter ref="{auto_filter_ref}"/>' if auto_filter_ref else ""

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
        f"{sheet_views_xml}"
        '<sheetFormatPr defaultRowHeight="18"/>'
        f"<cols>{cols_xml}</cols>"
        f'<sheetData>{"".join(rows_xml_parts)}</sheetData>'
        f"{auto_filter_xml}"
        '<pageSetup orientation="landscape" paperSize="9" fitToWidth="1" fitToHeight="0"/>'
        "</worksheet>"
    )


def build_styles_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="5">
    <font><sz val="11"/><color rgb="FF1F2937"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="11"/><color rgb="FF14532D"/><name val="Calibri"/></font>
    <font><b/><sz val="14"/><color rgb="FF14532D"/><name val="Calibri"/></font>
    <font><i/><sz val="10"/><color rgb="FF4B5563"/><name val="Calibri"/></font>
  </fonts>
  <fills count="7">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1B4332"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF0FDF4"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFFFFFF"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFDCFCE7"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFFEF3C7"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFD1D5DB"/></left>
      <right style="thin"><color rgb="FFD1D5DB"/></right>
      <top style="thin"><color rgb="FFD1D5DB"/></top>
      <bottom style="thin"><color rgb="FFD1D5DB"/></bottom>
      <diagonal/>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="13">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="center" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="left" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="left" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="2" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="2" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1">
      <alignment horizontal="left" vertical="center"/>
    </xf>
    <xf numFmtId="0" fontId="4" fillId="0" borderId="0" xfId="0" applyFont="1" applyAlignment="1">
      <alignment horizontal="left" vertical="center" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="left" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="2" fillId="5" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="6" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="left" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="4" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="top" wrapText="1"/>
    </xf>
    <xf numFmtId="0" fontId="0" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">
      <alignment horizontal="center" vertical="top" wrapText="1"/>
    </xf>
  </cellXfs>
  <cellStyles count="1">
    <cellStyle name="Normal" xfId="0" builtinId="0"/>
  </cellStyles>
</styleSheet>"""


def main():
    all_items = load_all_items()

    # Verify ordering: integer days sorted 1..200+, followed by Bonus entries
    numeric_items = [x for x in all_items if isinstance(x["day"], int)]
    bonus_items = [x for x in all_items if not isinstance(x["day"], int)]
    numeric_items.sort(key=lambda x: x["day"])
    ordered_items = numeric_items + bonus_items

    # Verify uniqueness of days
    day_keys = [x["day"] for x in ordered_items]
    assert len(day_keys) == len(set(day_keys)), "Duplicate day found!"

    # ---------------- SHEET 1: Content Calendar ----------------
    headers_s1 = [
        "Day",
        "Prompt",
        "Caption",
        "Theme / Concept",
        "Phase / Batch",
        "Sarcastic Comic Hook / Uplifting Twist",
        "Visual Style / Format",
        "Tone / Angle",
        "Core Save Soil Pillar",
        "Region / Context",
        "On-Screen Text Overlay",
        "Key Stat / Fact",
        "Hashtags",
        "Production Status",
        "Notes",
    ]
    widths_s1 = [10, 64, 58, 28, 28, 38, 24, 22, 24, 18, 34, 26, 30, 16, 28]

    s1_rows = [
        {
            "cells": [(h, 1, True) for h in headers_s1],
            "height": 34.0,
        }
    ]
    calendar_records = []

    for idx, item in enumerate(ordered_items):
        is_bonus = not isinstance(item["day"], int)
        if is_bonus:
            s_left = 8
            s_center_bold = 9
            s_center = 9
        else:
            is_even = (idx % 2 == 1)
            s_left = 3 if is_even else 2
            s_center_bold = 5 if is_even else 4
            s_center = 12 if is_even else 11

        overlay = extract_text_overlay(item)
        hashtags = extract_hashtags(item["caption"])
        notes = item.get("notes", "") or "—"
        stat = item.get("stat", "—") or "—"
        status = item.get("status", "Not Started") or "Not Started"

        record = [
            item["day"],
            item["prompt"],
            item["caption"],
            item["theme"],
            item["phase"],
            item["hook"],
            item["style"],
            item["tone"],
            item["pillar"],
            item["region"],
            overlay,
            stat,
            hashtags,
            status,
            notes,
        ]
        calendar_records.append(record)

        row_styles = [
            (s_center_bold, is_bonus),  # Day
            (s_left, True),             # Prompt
            (s_left, True),             # Caption
            (s_left, True),             # Theme / Concept
            (s_left, True),             # Phase / Batch
            (s_left, True),             # Hook
            (s_left, True),             # Visual Style
            (s_left, True),             # Tone
            (s_left, True),             # Core Pillar
            (s_center, True),           # Region
            (s_left, True),             # Text Overlay
            (s_left, True),             # Key Stat
            (s_left, True),             # Hashtags
            (s_center, True),           # Production Status
            (s_left, True),             # Notes
        ]
        row_cells = [
            (val, st, force_str)
            for val, (st, force_str) in zip(record, row_styles)
        ]
        s1_rows.append({"cells": row_cells})

    sheet1_xml = build_sheet_xml(
        s1_rows,
        widths_s1,
        freeze_top_row=True,
        auto_filter_ref=f"A1:{col_letter(len(headers_s1))}{len(s1_rows)}",
        tab_selected=True,
    )

    # ---------------- SHEET 2: Overview & Gaps ----------------
    widths_s2 = [38, 16, 24, 58]
    s2_rows = [
        {
            "cells": [
                ("Save Soil Reel Content Plan — Summary & Source Audit", 6, True),
                ("", 0, True),
                ("", 0, True),
                ("", 0, True),
            ],
            "height": 28.0,
        },
        {
            "cells": [
                (f"Total Entries: {len(ordered_items)} ({len(numeric_items)} Numbered Days: 1–155 & 161–{max(x['day'] for x in numeric_items)} + {len(bonus_items)} Bonus 9:16 Viral Production Packages)", 7, True),
                ("", 0, True),
                ("", 0, True),
                ("", 0, True),
            ],
            "height": 22.0,
        },
        {"cells": [("", 0, True)] * 4, "height": 12.0},
        {
            "cells": [
                ("Phase / Batch", 1, True),
                ("Reel Count", 1, True),
                ("Day Range", 1, True),
                ("Primary Style & Focus", 1, True),
            ],
            "height": 28.0,
        },
    ]

    phase_order = []
    phase_counts = Counter()
    phase_styles = {}
    for item in ordered_items:
        p = item["phase"]
        if p not in phase_counts:
            phase_order.append(p)
            phase_styles[p] = item["style"]
        phase_counts[p] += 1

    phase_descriptions = {
        "Core Foundation (Days 1–10)": "AI text-to-video ([Visual Style]); foundational soil crises & Save Soil CTA",
        "Data & Policy Deep-Dive (Days 11–15)": "AI video; 3–6% SOM target, 27% carbon, 3.91B reach, 40% biodiversity, policy",
        "Viral Relatable Hooks (Days 16–20)": "AI video; scroll-stopping consumer & emotional hooks (tasteless food, dirt vs soil)",
        "2026 Milestones & Urgency (Days 21–25)": "AI video; 2026 context (Khet Bachao Abhiyan, COP evolution, 40% species warning)",
        "Real-World Solutions & Trends (Days 26–30)": "AI video; mulching, rainforest paradox, urban compost, man-on-the-street Soil Check",
        "Non-AI Human POV & Experiments (Days 31–50)": "Raw handheld POV vlogs & tactile sensory tests (Sponge Test, Petrichor, Root Depth)",
        "Satirical Newspaper Comic (Days 51–75)": "2D newspaper comic / editorial cartoons; sharp satire on 60% ag land, chemicals & policy",
        "Positive & Uplifting Comic (Days 76–95)": "Cheerful newspaper comics; soil food web, humus sponge, policy handbook, peace",
        "Global Traditional & Policy Solutions (Days 96–110)": "Newspaper comics; Terra Preta, Uganda, Bangladesh, China, Sahel, Australia & Soil Doctors",
        "River Revitalization & Water Sponge (Days 111–115)": "Newspaper comics; 1% SOM = 20,000 gal/acre, Cauvery Calling, riverbed trees, aquifers",
        "India-Specific Agriculture & Policy (Days 116–125)": "Newspaper comics; Rice-Wheat, Panchagavya, Budget 2022, Pigeon Pea-Lac, Moringa, IFS, 0.3–0.4% SOC",
        "Funny & Informative Science Satire (Days 126–140)": "Humorous comics; 3–6% audit, 20,000-gal tank, >50% ag runoff, monsoon vs sponge, Cauvery",
        "Policy-Backed Data & Economics (Days 141–150)": "Data-backed satire; 350% ROI ($2,494->$8,663/ha), 10% fee cap, 56% runoff, 54M ha no-till, 30–90% yield drop",
        "Waste-to-Soil & Urban Loops (Days 151–155)": "Newspaper comics; landfill methane vs urban composting & kitchen-to-field waste segregation",
        "Global Policy, Carbon & Micro-Heroes (Days 161–180)": "Newspaper comics; red tape, carbon brokers, mycelium, glomalin (27%), 660M hunger, 52% & 90% 2050 stats",
        "Untapped Science & Policy Narratives (Days 181–190)": "Newspaper comics; 87% biomass, root exudates, 27,000 tropical species/yr, salt/acid seesaw, rural youth",
        "Untapped Soil, Food & Policy Angles (Days 191–200)": "Newspaper comics; soil medicine, topsoil clock, mulching, future farmers, millets, cheap food receipt, deep roots, mineral relay, flood/drought, soil budget",
        "Global & Asia Policy Cartoon Reels (Days 201–220)": "9:16 2D animated editorial cartoons from Asia & Global Policy Drafts (salinity, N imbalance, Japan/Mongolia/China laws, 12 SDGs, EU/LAC/Africa/MENA/NA/Oceania)",
        "Global Policy & Regional Soil Insights (Days 221–230)": "RAG-sourced 9:16 2D animated editorial cartoons (micronutrient decline, Amazon flying rivers, Central Asia pastures, land reform, Ukraine LDN, MENA/Pacific/Caribbean/Tenure/Eurasia)",
        "Farmer Practices & Regional Policy Wins (Days 231–240)": "RAG-sourced 9:16 animated cartoons from Practices.csv & Regional Policy Drafts (Australia shelterbelts, EU CAP €387B, East Timor biochar, Lablab intercropping, Ghana bamboo, Turkey no-till, Kenya/Ethiopia, Mongolia dairy, Africa science, Thailand silage)",
        "Creative Formats & Farmer Case Studies (Days 241–250)": "Anti-slop rotated storytelling formats from Practices.csv & Policy Drafts (Mali receipt, Libya myth-vs-data, Kazakhstan infomercial, Albania courtroom, Italy nature-doc, Venezuela chain, Sudan field lab, Vietnam micro-POV, Sri Lanka split-screen, 4-pillar blueprint)",
        "Global Practices & Anti-Slop Series (Days 251–260)": "Anti-slop rotated storytelling formats from Practices.csv (China PRB, Australia no-till ledger, NZ wet-soil myth, US contour strips & rotational grazing, India pigeon-pea, Caucasus pastures, Ireland dairy, Kazakhstan phytoremediation, Cambodia silage)",
        "Bonus Production Reels (Viral 9:16 Packages)": "Complete multi-scene 9:16 8K AI prompts + Voiceover scripts (Bank Account & 1,000-yr Terra Preta Biochar)",
    }

    for i, p in enumerate(phase_order):
        st_l = 3 if i % 2 == 1 else 2
        st_c = 5 if i % 2 == 1 else 4
        rng = p.split("(")[-1].rstrip(")") if "(" in p else p
        s2_rows.append(
            {
                "cells": [
                    (p, st_l, True),
                    (phase_counts[p], st_c, False),
                    (rng, st_c, True),
                    (phase_descriptions.get(p, phase_styles[p]), st_l, True),
                ]
            }
        )

    s2_rows.append(
        {
            "cells": [
                ("TOTAL", 9, True),
                (len(ordered_items), 9, False),
                (f"Days 1–{max(x['day'] for x in numeric_items)} + {len(bonus_items)} Bonus", 9, True),
                ("Complete consolidated calendar from structured Python datasets", 8, True),
            ],
            "height": 24.0,
        }
    )

    s2_rows.append({"cells": [("", 0, True)] * 4, "height": 14.0})
    s2_rows.append(
        {
            "cells": [
                ("Core Save Soil Pillar", 1, True),
                ("Reel Count", 1, True),
                ("% Share", 1, True),
                ("Notes", 1, True),
            ],
            "height": 26.0,
        }
    )

    pillar_col = col_letter(headers_s1.index("Core Save Soil Pillar") + 1)
    overlay_col = col_letter(headers_s1.index("On-Screen Text Overlay") + 1)

    pillar_counts = Counter(x["pillar"] for x in ordered_items)
    for i, (pillar, cnt) in enumerate(pillar_counts.most_common()):
        st_l = 3 if i % 2 == 1 else 2
        st_c = 5 if i % 2 == 1 else 4
        pct = f"{cnt / len(ordered_items) * 100:.1f}%"
        s2_rows.append(
            {
                "cells": [
                    (pillar, st_l, True),
                    (cnt, st_c, False),
                    (pct, st_c, True),
                    (f"Filterable in 'Content Calendar' column {pillar_col}", st_l, True),
                ]
            }
        )

    s2_rows.append({"cells": [("", 0, True)] * 4, "height": 14.0})
    s2_rows.append(
        {
            "cells": [
                ("Source Document Audit / Anomalies Found", 1, True),
                ("Affected Days", 1, True),
                ("Handling in Excel", 1, True),
                ("Details", 1, True),
            ],
            "height": 26.0,
        }
    )

    audit_notes = [
        (
            "Missing Day Numbers",
            "Days 156–160",
            "Documented in Notes & Overview",
            "In Save Soil Reel Content Plan.md, prompts jump directly from Day 155 (Urban Compost Alchemy) to Day 161 (Bureaucratic Soil Red Tape). Days 156–160 were never generated in the source.",
        ),
        (
            "Out-of-Order Batch",
            "Days 141–145 vs 146–150",
            "Sorted numerically 141–150",
            "In the source markdown, Days 146–150 appear before Days 141–145. They are sorted chronologically (141 -> 150) in the Content Calendar sheet.",
        ),
        (
            "Parallel / Overlapping Concepts",
            "141/146, 142/149, 143/150",
            "Both retained + flagged in Notes",
            "Days 141 & 146 (350% ROI), 142 & 149 (0.041 Pg C Forest Memory), and 143 & 150 (56% River Runoff) cover closely matching data points with slightly different wording; all are preserved.",
        ),
        (
            "Unnumbered Viral Packages",
            "Bonus 1 & Bonus 2",
            "Added as Bonus 1 & Bonus 2",
            "Two full 9:16 multi-scene viral production packages (with voiceover scripts) appear between Day 175 and Day 176 in the source doc. Included at the bottom of Content Calendar with voiceovers in Notes.",
        ),
    ]
    for title, days_ref, handling, detail in audit_notes:
        s2_rows.append(
            {
                "cells": [
                    (title, 10, True),
                    (days_ref, 10, True),
                    (handling, 10, True),
                    (detail, 10, True),
                ]
            }
        )

    sheet2_xml = build_sheet_xml(s2_rows, widths_s2, freeze_top_row=False)

    # ---------------- SHEET 3: System Prompt & Tips ----------------
    widths_s3 = [28, 32, 85]
    s3_rows = [
        {
            "cells": [
                ("Save Soil Production Playbook — System Prompt & Guidelines", 6, True),
                ("", 0, True),
                ("", 0, True),
            ],
            "height": 28.0,
        },
        {"cells": [("", 0, True)] * 3, "height": 10.0},
        {
            "cells": [
                ("Category", 1, True),
                ("Section", 1, True),
                ("Guideline / Prompt Text", 1, True),
            ],
            "height": 26.0,
        },
    ]

    guide_rows = [
        (
            "System Prompt",
            "Role & Purpose",
            'You are the creative lead and scriptwriter for the "Save Soil" movement. Your mission is to create highly viral, authentic, and "non-AI" looking content that educates the public on the importance of soil health.',
        ),
        (
            "System Prompt",
            "Core Narrative",
            '• Urgency: Soil is not just "dirt"—it is a living ecosystem that holds the solution to climate change, food security, and water scarcity.\n• The Goal: Our primary strategy is the 3–6% organic content target required to prevent "soil extinction".\n• Human Connection: Every piece of content must emphasize that soil health is a human issue, a personal legacy issue, and a necessary "election issue" for every citizen.',
        ),
        (
            "System Prompt",
            'Style Guidelines ("Non-AI" Look)',
            '• Format: Focus on POV storytelling, raw sensory experiments, and "man-on-the-street" style inquiries.\n• Tone: Vulnerable, gritty, and conversational. Avoid corporate jargon, overly dramatic stock-style adjectives, and polished studio perfection. Speak like a friend explaining a crisis to another friend.\n• Visuals: Focus on macro-cinematography of soil, tactile "experiment" footage (digging, touching, smelling), and real-world contrasts (healthy vs. degraded soil).\n• Engagement: Always include a subtle call to action that encourages the viewer to care about the ground beneath them and participate in the global movement.',
        ),
        (
            "AI Video Production Tips",
            "Visual Consistency",
            'Include consistent quality keywords like "High resolution, 4k, cinematic color grading, soft natural lighting" in prompts when using Sora, Runway, Pika, Kling, or Gemini/LTX.',
        ),
        (
            "AI Video Production Tips",
            "Text Overlays",
            f"If AI video generators struggle to render text overlays cleanly, add the extracted 'On-Screen Text Overlay' (Column {overlay_col}) separately in CapCut or Premiere for sharp typography.",
        ),
        (
            "Virality Tips",
            "First 3 Seconds & Audio",
            "• Hook First: The first 3 seconds are vital—ensure the opening movement or text overlay is visually striking.\n• Trending Audio: Use inspirational or cinematic trending tracks (or fast-paced ambient synth -> upbeat rhythm) and always ask a question in comments to boost engagement.",
        ),
        (
            "Non-AI Authenticity Rules",
            "Filming & Audio",
            '• Embrace Imperfection: Leave in stutters, natural laughs, or a messy workspace.\n• Sound is 50% of the Experience: Use your phone\'s natural mic for water pouring, crunching dry soil, rain, or boots on grass.\n• Natural Lighting & No Scripts: Skip studio lights; film in kitchen/backyard sunlight and use prompts as a mental pathway.\n• Show the Failure: If a test (like the Toughness Test) fails to break dead soil, keep it in—that failure is the point.',
        ),
        (
            "Strategic Counter-Argument",
            "Why Individual Action Matters for 60% Ag Land",
            "1. Market Signal Drives the Farm: Urban demand for nutrient-dense/organic food forces supply chains to pivot.\n2. Policy is Shaped by Citizens: Pushing 193 nations to incentivize 3–6% organic matter makes soil an election issue.\n3. Grassroots Blueprint: Initiatives like India's Khet Bachao Abhiyan pair Soil Health Cards & natural farming directly with farmers at scale.",
        ),
    ]

    for i, (cat, sec, body) in enumerate(guide_rows):
        st = 3 if i % 2 == 1 else 2
        st_b = 5 if i % 2 == 1 else 4
        s3_rows.append(
            {
                "cells": [
                    (cat, st_b, True),
                    (sec, st, True),
                    (body, st, True),
                ]
            }
        )

    sheet3_xml = build_sheet_xml(s3_rows, widths_s3, freeze_top_row=False)

    # ---------------- Package .xlsx ----------------
    content_types_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/worksheets/sheet3.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""

    root_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    workbook_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Content Calendar" sheetId="1" r:id="rId1"/>
    <sheet name="Overview &amp; Gaps" sheetId="2" r:id="rId2"/>
    <sheet name="System Prompt &amp; Tips" sheetId="3" r:id="rId3"/>
  </sheets>
</workbook>"""

    workbook_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet3.xml"/>
  <Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    styles_xml = build_styles_xml()

    os.makedirs(os.path.dirname(OUTPUT_XLSX), exist_ok=True)
    tmp_xlsx = OUTPUT_XLSX + ".tmp"
    with zipfile.ZipFile(tmp_xlsx, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml.encode("utf-8"))
        zf.writestr("_rels/.rels", root_rels_xml.encode("utf-8"))
        zf.writestr("xl/workbook.xml", workbook_xml.encode("utf-8"))
        zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels_xml.encode("utf-8"))
        zf.writestr("xl/styles.xml", styles_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet1.xml", sheet1_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet2.xml", sheet2_xml.encode("utf-8"))
        zf.writestr("xl/worksheets/sheet3.xml", sheet3_xml.encode("utf-8"))

    # Validate XML inside the generated .xlsx before replacing target
    with zipfile.ZipFile(tmp_xlsx, "r") as zf:
        for name in zf.namelist():
            data = zf.read(name)
            ET.fromstring(data)
        s1_tree = ET.fromstring(zf.read("xl/worksheets/sheet1.xml"))
        ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        rows_found = s1_tree.findall(".//m:sheetData/m:row", ns)

    try:
        os.replace(tmp_xlsx, OUTPUT_XLSX)
        print(f"Created {OUTPUT_XLSX} ({os.path.getsize(OUTPUT_XLSX)} bytes)")
        print(f"Sheet 1 ('Content Calendar') total rows (incl. header): {len(rows_found)}")
    except PermissionError:
        if os.path.exists(tmp_xlsx):
            os.remove(tmp_xlsx)
        print(
            f"[WARNING] Could not overwrite {OUTPUT_XLSX} because it is open in another program. "
            "Close it and rerun to refresh the .xlsx file."
        )
    print(f"Total items exported: {len(ordered_items)}")

    # ---------------- Export Markdown Mirror (CSV is source of truth) ----------------
    print(f"Source CSV: {OUTPUT_CSV} ({os.path.getsize(OUTPUT_CSV)} bytes)")

    write_markdown(
        OUTPUT_MD,
        headers_s1=headers_s1,
        ordered_items=ordered_items,
        calendar_records=calendar_records,
        phase_order=phase_order,
        phase_counts=phase_counts,
        phase_descriptions=phase_descriptions,
        phase_styles=phase_styles,
        pillar_counts=pillar_counts,
        audit_notes=audit_notes,
        guide_rows=guide_rows,
    )
    print(f"Created {OUTPUT_MD} ({os.path.getsize(OUTPUT_MD)} bytes)")


def md_cell(value) -> str:
    """Escape pipes and preserve newlines via <br> for clean Markdown table cells."""
    s = str(value if value is not None else "—")
    return s.replace("|", "\\|").replace("\r\n", "<br>").replace("\n", "<br>")


def write_csv(path: str, headers: list, rows: list) -> None:
    """Write the Content Calendar table as UTF-8-SIG CSV for Excel, IDE CSV viewers, and agents."""
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def write_markdown(
    path: str,
    headers_s1: list,
    ordered_items: list,
    calendar_records: list,
    phase_order: list,
    phase_counts: Counter,
    phase_descriptions: dict,
    phase_styles: dict,
    pillar_counts: Counter,
    audit_notes: list,
    guide_rows: list,
) -> None:
    """Write a readable Markdown mirror of all 3 workbook sheets with Day, Prompt, Caption first."""
    total = len(ordered_items)
    numeric_days = [x["day"] for x in ordered_items if isinstance(x["day"], int)]
    bonus_count = total - len(numeric_days)
    max_day = max(numeric_days)
    lines = [
        "# Save Soil Reel Content Plan (Readable Table & Prompt Catalog)",
        "",
        "> Auto-generated by `build_excel.py` alongside `Save_Soil_Reel_Content_Plan.xlsx` and `Save_Soil_Reel_Content_Plan.csv`.",
        f"> **Total Entries:** {total} ({len(numeric_days)} Numbered Days: 1–155 & 161–{max_day} + {bonus_count} Bonus 9:16 Viral Production Packages)",
        "> **Primary Columns:** `Day`, `Prompt`, and `Caption` are placed first (Columns 1–3) across `.xlsx`, `.csv`, and `.md`, preserved verbatim from the source.",
        "",
        "---",
        "",
        "## 1. Phase / Batch Overview",
        "",
        "| Phase / Batch | Reel Count | Day Range | Primary Style & Focus |",
        "| --- | ---: | --- | --- |",
    ]

    for p in phase_order:
        rng = p.split("(")[-1].rstrip(")") if "(" in p else p
        desc = phase_descriptions.get(p, phase_styles[p])
        lines.append(f"| {md_cell(p)} | {phase_counts[p]} | {md_cell(rng)} | {md_cell(desc)} |")

    lines.extend([
        f"| **TOTAL** | **{total}** | **Days 1–{max_day} + {bonus_count} Bonus** | **Consolidated calendar from structured Python datasets** |",
        "",
        "## 2. Core Save Soil Pillar Breakdown",
        "",
        "| Core Save Soil Pillar | Reel Count | % Share |",
        "| --- | ---: | ---: |",
    ])

    for pillar, cnt in pillar_counts.most_common():
        pct = f"{cnt / total * 100:.1f}%"
        lines.append(f"| {md_cell(pillar)} | {cnt} | {pct} |")

    lines.extend([
        "",
        "## 3. Source Document Audit & Gaps",
        "",
        "| Issue / Note | Affected Days | Handling | Details |",
        "| --- | --- | --- | --- |",
    ])

    for title, days_ref, handling, detail in audit_notes:
        lines.append(
            f"| {md_cell(title)} | {md_cell(days_ref)} | {md_cell(handling)} | {md_cell(detail)} |"
        )

    lines.extend([
        "",
        "## 4. System Prompt & Production Guidelines",
        "",
    ])
    for cat, sec, body in guide_rows:
        lines.append(f"### {cat} — {sec}")
        lines.append("")
        lines.append(body)
        lines.append("")

    lines.extend([
        "---",
        "",
        "## 5. Content Calendar Table (`Day`, `Prompt`, `Caption` First)",
        "",
        "| " + " | ".join(md_cell(h) for h in headers_s1) + " |",
        "| " + " | ".join("---" for _ in headers_s1) + " |",
    ])

    for rec in calendar_records:
        lines.append("| " + " | ".join(md_cell(val) for val in rec) + " |")

    lines.extend([
        "",
        "---",
        "",
        "## 6. Copy-Paste Per-Day Cards (Raw Multiline View)",
        "",
    ])

    for rec in calendar_records:
        day, prompt, caption, theme, phase, hook, style, tone, pillar, region, overlay, stat, hashtags, status, notes = rec
        heading = f"Day {day}" if isinstance(day, int) else str(day)
        lines.extend([
            f"### {heading}: {theme}",
            "",
            f"- **Phase:** {phase}",
            f"- **Hook:** {hook}",
            f"- **Visual Style:** {style} | **Tone:** {tone} | **Pillar:** {pillar} | **Region:** {region}",
            f"- **Key Stat / Fact:** {stat} | **Production Status:** {status}",
            f"- **On-Screen Text Overlay:** {overlay}",
            "",
            "**Prompt:**",
            "",
            prompt,
            "",
            "**Caption:**",
            "",
            caption,
            "",
            f"**Hashtags:** {hashtags}",
            "",
        ])
        if notes and notes != "—":
            lines.extend([f"**Notes:** {notes}", ""])
        lines.extend(["---", ""])

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main()
