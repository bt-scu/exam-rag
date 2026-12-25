from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass(frozen=True)
class ParsedPage:
	page: int  # 1-based, matches what you see in a PDF viewer
	text: str  # may be empty (e.g. a scanned page with no text layer)


def parse_pdf(path: Path) -> Iterator[ParsedPage]:
	reader = PdfReader(path)

	for page_number, page in enumerate(reader.pages, start=1):
		text = page.extract_text() or ""
		yield ParsedPage(page=page_number, text=text)

