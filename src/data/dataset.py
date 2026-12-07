"""The academic notes dataset: CSV import and export of notes with their metadata.

Columns: subject, topic, title, course, level, keywords, description, content. The bundled
dataset (src/assets/academic_notes_dataset.csv) is synthetic: written for this project, no real
student work and no personal information.
"""

import csv
from collections.abc import Iterable
from pathlib import Path

from data.models import Note, NoteFields

COLUMNS = ("subject", "topic", "title", "course", "level", "keywords", "description", "content")
REQUIRED = ("subject", "topic", "title", "content")
BUNDLED_PATH = Path(__file__).resolve().parent.parent / "assets" / "academic_notes_dataset.csv"
MAX_ROWS = 2000


class DatasetError(ValueError):
    """Raised when a dataset file cannot be used; the message is safe to show to the user."""


def read_rows(path: str | Path = BUNDLED_PATH) -> list[NoteFields]:
    """Read a dataset CSV into note fields. Rows missing a required value are skipped."""
    try:
        with Path(path).open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            header = {name.strip().lower() for name in (reader.fieldnames or [])}
            missing = [c for c in REQUIRED if c not in header]
            if missing:
                raise DatasetError(f"The file is missing these columns: {', '.join(missing)}.")
            rows: list[NoteFields] = []
            for index, raw in enumerate(reader):
                if index >= MAX_ROWS:
                    raise DatasetError(f"The file has more than {MAX_ROWS} rows.")
                row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
                if not all(row.get(c) for c in REQUIRED):
                    continue
                rows.append(
                    NoteFields(
                        title=row["title"][:100],
                        subject=row["subject"],
                        topic=row["topic"],
                        course=row.get("course", ""),
                        level=row.get("level", "") or "Other",
                        description=row.get("description", "")[:500],
                        content=row["content"],
                        keywords=row.get("keywords", ""),
                    )
                )
            return rows
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise DatasetError("The file could not be read as a UTF-8 CSV dataset.") from error


def write_rows(path: str | Path, notes: Iterable[Note]) -> int:
    """Write notes to a dataset CSV. Returns the number of rows written."""
    count = 0
    try:
        with Path(path).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=COLUMNS)
            writer.writeheader()
            for note in notes:
                writer.writerow({c: getattr(note, c) for c in COLUMNS})
                count += 1
    except OSError as error:
        raise DatasetError("The file could not be saved. Choose another folder.") from error
    return count
