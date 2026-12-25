from pathlib import Path

from exam_rag.ingest.parse import parse_pdf

# this file: <repo>/src/exam_rag/ingest/scripts/try_parse.py -> parents[4] is <repo>
REPO_ROOT = Path(__file__).resolve().parents[4]

parse_pdf(REPO_ROOT / "data/test/fall-2026/csci-163/syllabus.pdf")
