from pathlib import Path

from pypdf import PdfReader, PdfWriter


def resolve_output_path(output: Path, force: bool = False) -> Path:
    """Return output path, auto-incrementing to stem_n.pdf unless force=True."""
    if force or not output.exists():
        return output

    counter = 1
    while True:
        canidate = output.with_name(f"{output.stem}_{counter}{output.suffix}")
        if not canidate.exists():
            return canidate
        counter += 1

def merge_pdfs(
        specs: list[tuple[Path, int | None, int | None]],
        output: Path = Path("merged.pdf"),
        force: bool = False
) -> Path:
    """Merge PDFs according to (path, start, end) 1-indexed inclusive specs."""
    writer = PdfWriter()

    for filepath, start, end in specs:
        if not filepath.exists():
            raise FileNotFoundError(f"File Not Found '{filepath}'")

        reader = PdfReader(filepath)
        total_pages = len(reader.pages)

        if start is None or end is None:
            for page in reader.pages:
                writer.add_page(page)
        else:
            if end > total_pages:
                raise ValueError(
                    f"Range [{start}-{end}] exceeds page count ({total_pages}) for '{filepath}'"
                )
            for page_idx in range(start - 1, end):
                writer.add_page(reader.pages[page_idx])

    final_output = resolve_output_path(output, force=force)
    final_output.parent.mkdir(parents=True, exist_ok=True)

    with final_output.open("wb") as f:
        writer.write(f)

    return final_output
