# RAG pipeline – **Outline ➜ Full Report workflow (Gemini 2.5 Flash)**

"""
End‑to‑end dental‑practice valuation pipeline:
1. Loads seed PDF/MD reports → Chroma for style retrieval
2. `generate_outline(data)` – drafts a markdown TOC
3. `generate_full_report(outline, data)` – expands into full report with SDE explanations
4. CLI demo prints the result using a mocked data JSON

**Dependencies**: chromadb, pdfplumber, langchain, sentence‑transformers, google‑generativeai
"""

from __future__ import annotations
import os, textwrap, pathlib, argparse, json
from typing import List, Dict, Any

# -----------------------------------------------------------------------------
# 0 ‑ Environment & API key helper
# -----------------------------------------------------------------------------
# You can paste your key below when running in a notebook.
# GOOGLE_API_KEY = "YOUR_KEY_HERE"
GOOGLE_API_KEY = "AIzaSyATYMuGCBKEFHZ1s5G6UQLMZZmixHt-vJk"
# os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

if 'GOOGLE_API_KEY' not in os.environ and 'GOOGLE_API_KEY' in globals():
    os.environ['GOOGLE_API_KEY'] = globals()['GOOGLE_API_KEY']

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
import pdfplumber
import google.generativeai as genai
from langchain.text_splitter import MarkdownTextSplitter

# -----------------------------------------------------------------------------
# 1 ‑ Project paths & helpers
# -----------------------------------------------------------------------------
ROOT = pathlib.Path(__file__).parent if '__file__' in globals() else pathlib.Path.cwd()
DOCS_DIR = ROOT / 'seed_reports'


def _extract_pdf_text(path: pathlib.Path) -> str:
    try:
        with pdfplumber.open(path) as pdf:
            return '\n'.join(p.extract_text() or '' for p in pdf.pages)
    except Exception:
        return ''


def load_reports() -> List[str]:
    out: List[str] = []
    for p in DOCS_DIR.glob('*.*'):
        if p.suffix.lower() == '.pdf':
            out.append(_extract_pdf_text(p))
        elif p.suffix.lower() == '.md':
            out.append(p.read_text(encoding='utf-8'))
    return out

# -----------------------------------------------------------------------------
# 2 ‑ Vector DB bootstrap (SentenceTransformer local embeds)
# -----------------------------------------------------------------------------

def bootstrap_store(rebuild=False):
    db_path = ROOT / 'rag_store'
    if db_path.exists() and not rebuild:
        return chromadb.PersistentClient(path=str(db_path)).get_or_create_collection('reports')

    client = chromadb.PersistentClient(path=str(db_path))
    embed_fn = SentenceTransformerEmbeddingFunction(model_name='all-MiniLM-L6-v2')
    col = client.get_or_create_collection('reports', embedding_function=embed_fn, metadata={'hnsw:space': 'cosine'})

    docs, ids = [], []
    splitter = MarkdownTextSplitter(chunk_size=800, chunk_overlap=80)
    for i, full in enumerate(load_reports()):
        for j, chunk in enumerate(splitter.split_text(full)):
            docs.append(chunk)
            ids.append(f'r{i}_c{j}')
    if docs:
        col.add(ids=ids, documents=docs)
    return col

# -----------------------------------------------------------------------------
# 3 ‑ Prompt templates
# -----------------------------------------------------------------------------
PROMPT_OUTLINE = textwrap.dedent("""
    You are a senior US dental‑practice valuation analyst.
    Using ONLY the JSON data provided, draft a concise markdown outline (H1‑H3 headings) for a full SDE valuation report. Do NOT write the prose yet.

    JSON:
    ```json
    {data}
    ```
    ---
    Markdown Outline:
    """)

PROMPT_FULL = textwrap.dedent("""
    You are a senior US dental‑practice valuation analyst.
    Expand the given markdown outline into a full investor‑ready report. Follow constraints:
    • Use formal tone.  • In *Executive Summary* state Total SDE and implied valuation range.
    • In *SDE Breakdown* create a sub‑section per component, include the figure and the supplied justification.
    • Keep financial tables in markdown.

    ### Outline
    {outline}

    ### Data JSON
    ```json
    {data}
    ```
    ---
    Write the full report below:
    """)

# -----------------------------------------------------------------------------
# 4 ‑ LLM helpers
# -----------------------------------------------------------------------------

genai.configure(api_key=os.environ.get('GOOGLE_API_KEY', ''))
LLM_MODEL = 'models/gemini-2.5-flash'

def _call_llm(prompt: str) -> str:
    model = genai.GenerativeModel(LLM_MODEL)
    return model.generate_content(prompt).text

# -----------------------------------------------------------------------------
# 5 ‑ Public API functions
# -----------------------------------------------------------------------------

def generate_outline(data: Dict[str, Any], top_k: int = 4) -> str:
    store = bootstrap_store()
    query = f"dental valuation report outline {data.get('Clinic', '')}"
    retrieved = store.query(query_texts=[query], n_results=top_k)['documents'][0]
    context = '\n\n'.join(retrieved)

    prompt = PROMPT_OUTLINE.format(data=json.dumps(data, indent=2))
    return _call_llm(prompt)


def generate_full_report(outline: str, data: Dict[str, Any], top_k: int = 4) -> str:
    store = bootstrap_store()
    retrieved = store.query(query_texts=['dental valuation prose style'], n_results=top_k)['documents'][0]
    context = '\n\n'.join(retrieved)
    prompt = PROMPT_FULL.format(outline=outline, data=json.dumps(data, indent=2))
    return _call_llm(prompt)

# -----------------------------------------------------------------------------
# 6 ‑ Sample mocked data for demo
# -----------------------------------------------------------------------------
SAMPLE_DATA = {
    "Clinic": "Demo Dental NYC",
    "Valuation_Date": "2025-07-22",
    "Revenue_Trailing12": 1_546_696,
    "EBITDA_Trailing12": 545_301,
    "Total_SDE": 460_000,
    "SDE": {
        "Net_Profit_pre_tax": 350_000,
        "Owner_Salary_minus_Market": 60_000,
        "Owner_Perks": 18_000,
        "Interest": 12_000,
        "Depreciation": 9_000,
        "Amortization": 4_000,
        "Non_Recurring": 7_000
    },
    "Addback_Justifications": {
        "Net_Profit_pre_tax": "Base accounting profit before income tax adjustments.",
        "Owner_Salary_minus_Market": "Portion of DDS salary above fair‑market compensation.",
        "Owner_Perks": "Clinic‑paid personal auto, phone, and family health insurance.",
        "Interest": "Financing cost—assumed refinanced by buyer, thus added back.",
        "Depreciation": "Non‑cash charge; added back to reflect cash flow.",
        "Amortization": "Non‑cash; pertains to prior goodwill amortization.",
        "Non_Recurring": "One‑time legal settlement expense in FY 2024."
    },
    "Valuation_Multiples": {"EBITDA_multiple": 4.5, "Revenue_multiple": 0.8},
    "Debt_Service_Annual": 168_008,
    "Buyer_Tax_Rate": 0.25,
    "Practice_Overview": {
        "Location": "Midtown Manhattan, NY",
        "Patient_Base": "95% Fee‑For‑Service, 2,100 active patients",
        "Operatories": 6,
        "Technology": ["Digital X‑ray", "Itero Scanner", "CBCT"]
    },
    "SWOT": {
        "Strengths": ["High FFS revenue", "Prime Manhattan location", "Robust hygiene program"],
        "Weaknesses": ["Limited Saturday hours"],
        "Opportunities": ["Add implant services", "Expand evening hours"],
        "Threats": ["Rising rent costs"]
    }
}

# -----------------------------------------------------------------------------
# 7 ‑ CLI demo
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cli', action='store_true', help='Run demo generating outline + report')
    args = parser.parse_args()

    if args.cli:
        print('▶ Generating outline …')
        ol = generate_outline(SAMPLE_DATA)
        print(ol)
        print('\n▶ Generating full report …')
        full = generate_full_report(ol, SAMPLE_DATA)
        print(full)
