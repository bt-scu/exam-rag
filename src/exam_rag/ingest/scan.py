from collections.abc import Iterator
from pathlib import Path

SUPPORTED_SUFFIXES = {".pdf"}


def find_files(root: Path) -> Iterator[tuple[str, str, Path]]:
	"""Yield (term, class_, path) for each supported file under root/<term>/<class>/..."""
	for path in sorted(root.rglob("*")):
		if not path.is_file() or path.suffix.lower() not in SUPPORTED_SUFFIXES:
			continue

		parts = path.relative_to(root).parts
		if len(parts) < 3:  # needs at least <term>/<class>/<file>
			continue

		yield parts[0], parts[1], path
