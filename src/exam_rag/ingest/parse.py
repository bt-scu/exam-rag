from pathlib import Path

from pypdf import PdfReader


def parse_pdf(path: Path):
	# 1. Load the PDF
	reader = PdfReader(path)

	# 2. Check page count and metadata (optional)
	print(f"Total pages: {len(reader.pages)}")
	print(f"Metadata: {reader.metadata}")

	# 3. Extract text from all pages
	full_text = []
	for page in reader.pages:
		text = page.extract_text()
		if text:  # Handles pages that might be blank or image-only
			full_text.append(text)

	document_content = "\n".join(full_text)
	print(document_content)
