"""
Jobindex.dk AI Job Matcher
Searches for jobs, scores them against your CV, exports to Excel.

Requirements:
    pip install anthropic openpyxl

Usage:
    python job_matcher.py
"""

import json
import re
from datetime import datetime, timedelta

import anthropic
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ── CONFIG ────────────────────────────────────────────────────────────────────

API_KEY    = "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"          # ← your Anthropic API key
MODEL      = "claude-haiku-4-5-20251001"

KEYWORDS   = "data scientist machine learning neuroscience bioinformatics"
DATE_FROM  = (datetime.today() - timedelta(days=7)).strftime("%Y-%m-%d")
DATE_TO    = datetime.today().strftime("%Y-%m-%d")
CITIES     = ["København", "Aarhus", "Odense"]   # [] = all of Denmark
RADIUS_KM  = 20                                    # ignored if CITIES is empty
MAX_JOBS   = 15
OUTPUT     = "job_matches.xlsx"

CV = """
PhD Neuroscientist & Data Scientist. Danish native, fluent English, basic German & Arabic.
PhD (Dr. rer. nat.) Neuroscience, University of Hamburg 2021–2025.
MSc & BSc Biochemistry & Molecular Biology, University of Southern Denmark.
International experience: Germany, France, Australia.

Skills: Python (Advanced), MATLAB (Advanced), R (Intermediate), SQL, Git.
ML/AI: Scikit-learn, PyTorch, TensorFlow, Random Forest, SVM, Neural Networks,
       PCA, t-SNE, Object Detection, Image Segmentation.
Data: Plotly, Bokeh, Matplotlib, Seaborn, Streamlit, Jupyter, custom GUIs (PyQt).
Bioinformatics: Suite2p, CaImAn, DeepLabCut, CellProfiler, QuPath, Cellpose,
                ImageJ/FIJI, Napari, Kilosort2, Brainstorm, Inscopix API.
Wet-lab: PCR, qPCR, RNA-seq, RNAscope, IHC, Western Blot, ELISA, Cell Culture.
Microscopy: Confocal, Epifluorescence, 1-Photon & 2-Photon in vivo calcium imaging.
In Vivo: Stereotaxic surgery, GRIN lens implantation, FELASA Cat B certified.

Key achievements:
- 6 TB miniscope pipeline adopted by 4+ lab members
- 97% accurate Random Forest cell classifier (5 500+ labeled examples)
- 3–5× RNAscope throughput increase, 30% fewer re-analysis cycles
- Co-authored publication: Dudas et al. (2025) arXiv:2505.03339

Open to: data science, ML/AI engineering, bioinformatics, computational biology,
         life science / biotech / pharma, scientific software development.
"""

# ── HELPERS ───────────────────────────────────────────────────────────────────

def extract_json(text: str) -> list:
    text = re.sub(r"```(?:json)?", "", text).replace("```", "")
    s, e = text.find("["), text.rfind("]")
    if s == -1 or e == -1:
        return []
    chunk = text[s:e+1]
    try:
        return json.loads(chunk)
    except json.JSONDecodeError:
        chunk = re.sub(r",\s*\{[^}]*$", "]", chunk)
        try:
            return json.loads(chunk)
        except json.JSONDecodeError:
            return []


def ask_claude(client: anthropic.Anthropic, system: str, prompt: str,
               use_web_search: bool = False) -> str:
    kwargs = dict(
        model=MODEL,
        max_tokens=2000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    if use_web_search:
        # web_search requires the beta header and betas parameter
        kwargs["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]
        resp = client.beta.messages.create(**kwargs, betas=["web-search-2025-03-05"])
    else:
        resp = client.messages.create(**kwargs)

    # Extract text from all content blocks (text + web_search_result blocks)
    parts = []
    for b in resp.content:
        if hasattr(b, "text"):
            parts.append(b.text)
        elif hasattr(b, "type") and b.type == "web_search_result":
            for r in getattr(b, "results", []):
                parts.append(r.get("content", ""))
    return "\n".join(parts)


# ── STEP 1 — SCRAPE ───────────────────────────────────────────────────────────

def fetch_jobs(client: anthropic.Anthropic) -> list:
    location = (
        f"in or within {RADIUS_KM} km of {', '.join(CITIES)} (Denmark)"
        if CITIES else "anywhere in Denmark"
    )
    prompt = f"""
Search jobindex.dk for "{KEYWORDS}" jobs {location},
posted between {DATE_FROM} and {DATE_TO}, currently open (not expired).
Return ONLY a JSON array of up to {MAX_JOBS} individual job listings.
Each job must be its own object — do NOT group them.

Schema:
[
  {{
    "title": "...",
    "company": "...",
    "location": "...",
    "url": "https://www.jobindex.dk/...",
    "posted": "YYYY-MM-DD",
    "deadline": "YYYY-MM-DD or Not specified",
    "employment_type": "Full-time / Part-time / Contract / ...",
    "description": "2-3 sentence summary of responsibilities and requirements"
  }}
]
"""
    system = "You are a job search assistant. Reply ONLY with a raw JSON array. No prose, no markdown."
    raw = ask_claude(client, system, prompt, use_web_search=True)
    jobs = extract_json(raw)
    print(f"  Found {len(jobs)} job listings.")
    return jobs


# ── STEP 2 — MATCH ────────────────────────────────────────────────────────────

def match_jobs(client: anthropic.Anthropic, jobs: list) -> list:
    prompt = f"""
Score each job 0–100 for fit with this CV. The candidate has a rare blend of
wet-lab biology, ML/AI, data science, and strong communication skills.
Be generous with transferable skills.

CV:
{CV}

Jobs:
{json.dumps(jobs, ensure_ascii=False)}

Return ONLY a JSON array sorted by score descending.

Schema:
[
  {{
    "title": "...",
    "company": "...",
    "location": "...",
    "url": "...",
    "posted": "...",
    "deadline": "...",
    "employment_type": "...",
    "description": "...",
    "score": 85,
    "match_tag": "Strong Match",
    "reason": "One sentence why this fits the CV.",
    "transferable": "One sentence on skill gap or transferable skill.",
    "key_requirements": "Comma-separated list of 3-5 key requirements."
  }}
]

match_tag values: "Perfect Fit" (90+), "Strong Match" (75-89),
                  "Good Match" (60-74), "Possible Fit" (40-59), "Stretch Role" (<40)
"""
    system = "You are a recruitment analyst. Reply ONLY with a raw JSON array. No prose, no markdown."
    raw = ask_claude(client, system, prompt)
    matched = extract_json(raw)
    print(f"  Scored {len(matched)} jobs.")
    return matched


# ── STEP 3 — EXCEL ────────────────────────────────────────────────────────────

SCORE_COLOURS = {
    "Perfect Fit":  ("15803d", "f0fdf4"),
    "Strong Match": ("1d4ed8", "eff6ff"),
    "Good Match":   ("a16207", "fefce8"),
    "Possible Fit": ("c2410c", "fff7ed"),
    "Stretch Role": ("7e22ce", "fdf4ff"),
}

COLUMNS = [
    ("Score",            "score",            8),
    ("Match",            "match_tag",        14),
    ("Job Title",        "title",            32),
    ("Company",          "company",          22),
    ("Location",         "location",         18),
    ("Type",             "employment_type",  14),
    ("Posted",           "posted",           12),
    ("Deadline",         "deadline",         12),
    ("Why It Fits",      "reason",           40),
    ("Transferable",     "transferable",     34),
    ("Key Requirements", "key_requirements", 40),
    ("Description",      "description",      50),
    ("URL",              "url",              40),
]

def score_fill(tag: str):
    _, bg = SCORE_COLOURS.get(tag, ("374151", "f8fafc"))
    return PatternFill("solid", fgColor=bg.upper())

def score_font(tag: str, bold=False):
    color, _ = SCORE_COLOURS.get(tag, ("374151", "f8fafc"))
    return Font(color=color.upper(), bold=bold)

def thin_border():
    s = Side(style="thin", color="D1D5DB")
    return Border(left=s, right=s, top=s, bottom=s)

def write_excel(jobs: list, path: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "Job Matches"
    ws.freeze_panes = "A2"

    # ── header row ────────────────────────────────────────────────────────────
    hdr_fill = PatternFill("solid", fgColor="0F2744")
    hdr_font = Font(color="FFFFFF", bold=True, size=11)
    hdr_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for col_i, (label, _, width) in enumerate(COLUMNS, 1):
        cell = ws.cell(row=1, column=col_i, value=label)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = hdr_align
        cell.border = thin_border()
        ws.column_dimensions[get_column_letter(col_i)].width = width

    ws.row_dimensions[1].height = 30

    # ── data rows ─────────────────────────────────────────────────────────────
    for row_i, job in enumerate(jobs, 2):
        tag = job.get("match_tag", "Good Match")
        row_fill = score_fill(tag)

        for col_i, (_, key, _) in enumerate(COLUMNS, 1):
            val = job.get(key, "")
            cell = ws.cell(row=row_i, column=col_i, value=val)
            cell.border = thin_border()
            cell.alignment = Alignment(vertical="top", wrap_text=True,
                                       horizontal="center" if key in ("score","match_tag","posted","deadline","employment_type") else "left")

            if key == "score":
                cell.font = score_font(tag, bold=True)
                cell.fill = row_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif key == "match_tag":
                cell.font = score_font(tag, bold=True)
                cell.fill = row_fill
            elif key == "url":
                if val:
                    cell.value = "Open job →"
                    cell.hyperlink = val
                    cell.font = Font(color="1D4ED8", underline="single")
            else:
                cell.fill = PatternFill("solid", fgColor="FFFFFF") if row_i % 2 == 0 else PatternFill("solid", fgColor="F8FAFC")

        ws.row_dimensions[row_i].height = 60

    # ── meta sheet ────────────────────────────────────────────────────────────
    ms = wb.create_sheet("Search Config")
    meta = [
        ("Keywords",   KEYWORDS),
        ("Date From",  DATE_FROM),
        ("Date To",    DATE_TO),
        ("Cities",     ", ".join(CITIES) if CITIES else "All Denmark"),
        ("Radius",     f"{RADIUS_KM} km" if CITIES else "N/A"),
        ("Max Jobs",   MAX_JOBS),
        ("Generated",  datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("Model",      MODEL),
    ]
    for r, (k, v) in enumerate(meta, 1):
        ms.cell(r, 1, k).font = Font(bold=True)
        ms.cell(r, 2, str(v))
    ms.column_dimensions["A"].width = 16
    ms.column_dimensions["B"].width = 50

    # Auto-fit row heights based on content length
    for row in ws.iter_rows(min_row=2):
        max_lines = 1
        for cell in row:
            if cell.value and isinstance(cell.value, str):
                col_w = ws.column_dimensions[get_column_letter(cell.column)].width
                lines = max(1, len(cell.value) // max(1, int(col_w)))
                max_lines = max(max_lines, lines)
        ws.row_dimensions[row[0].row].height = min(max(40, max_lines * 15), 120)

    wb.save(path)
    print(f"  Saved → {path}")


# ── MAIN ──────────────────────────────────────────────────────────────────────

def main():
    client = anthropic.Anthropic(api_key=API_KEY)

    print("🔍 Fetching jobs from Jobindex.dk...")
    jobs = fetch_jobs(client)
    if not jobs:
        print("❌ No jobs found. Try different keywords or a wider date range.")
        return

    print("🤖 Matching jobs against CV...")
    matched = match_jobs(client, jobs)
    if not matched:
        print("❌ Matching failed. Try again.")
        return

    print("📊 Writing Excel file...")
    write_excel(matched, OUTPUT)
    print(f"✅ Done! Open '{OUTPUT}' to see your ranked job matches.")


if __name__ == "__main__":
    main()