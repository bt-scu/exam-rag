from pathlib import Path

from exam_rag.ingest.parse import parse_pdf
from exam_rag.ingest.scan import find_files

# this file: <repo>/src/exam_rag/ingest/scripts/try_parse.py -> parents[4] is <repo>
REPO_ROOT = Path(__file__).resolve().parents[4]

for term, class_, path in find_files(REPO_ROOT / "data/test"):
	for p in parse_pdf(path):
		preview = p.text[:100].replace("\n", " ")
		print(term, "|", class_, "|", path.name, "|", p.page, "|", preview if p.text.strip() else "[EMPTY]")
