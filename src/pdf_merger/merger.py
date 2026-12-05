from pathlib import Path

from pypdf import PdfReader, PdfWriter


def resolve_output_path(output: Path, force: bool = False) -> Path:
    """Return `output` if `force` is True or path is free; otherwise auto-increment."""
    if force or not output.exists():
        return output

    counter = 1
    while True:
        candidate = output.with_name(f"{output.stem}_{counter}{output.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def merge_pdfs(
    specs: list[tuple[Path, int | None, int | None]],
    output: Path = Path("merged.pdf"),
    force: bool = False,
) -> Path:
    """Merge PDFs (and optional 1-based inclusive page ranges) into `output`."""
    if not specs:
        raise ValueError("At least one input PDF must be provided.")

    writer = PdfWriter()

    for file_path, start, end in specs:
        if not file_path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")
        if not file_path.is_file():
            raise ValueError(f"Input path is not a file: {file_path}")

        reader = PdfReader(file_path)
        total_pages = len(reader.pages)

        if start is not None and end is not None:
            if start < 1:
                raise ValueError(f"Start page must be >= 1, got {start} for '{file_path}'")
            if start > end:
                raise ValueError(
                    f"Start page ({start}) cannot be greater than end page ({end}) for '{file_path}'"
                )
            if end > total_pages:
                raise ValueError(
                    f"End page ({end}) exceeds total pages ({total_pages}) in '{file_path}'"
                )
            page_indices = range(start - 1, end)
        else:
            page_indices = range(total_pages)

        for idx in page_indices:
            writer.add_page(reader.pages[idx])

    final_output = resolve_output_path(output, force=force)
    final_output.parent.mkdir(parents=True, exist_ok=True)

    with final_output.open("wb") as f:
        writer.write(f)

    return final_output