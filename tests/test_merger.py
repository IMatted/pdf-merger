from pathlib import Path

import pytest
from pypdf import PdfReader, PdfWriter

from pdf_merger.cli import main, parse_file_range
from pdf_merger.merger import merge_pdfs


def create_pdf(path: Path, num_pages: int) -> Path:
    """Helper to generate a valid PDF with `num_pages` blank pages."""
    writer = PdfWriter()
    for _ in range(num_pages):
        writer.add_blank_page(width=200, height=200)
    with path.open("wb") as f:
        writer.write(f)
    return path


# --- Page Ranges & Merging ---


def test_merge_full_pdfs(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 2)
    pdf_b = create_pdf(tmp_path / "b.pdf", 3)
    output = tmp_path / "merged.pdf"

    result = merge_pdfs([(pdf_a, None, None), (pdf_b, None, None)], output=output)

    assert result == output
    assert output.exists()
    assert len(PdfReader(output).pages) == 5


def test_merge_with_page_ranges(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 6)
    pdf_b = create_pdf(tmp_path / "b.pdf", 5)
    output = tmp_path / "sliced.pdf"

    # Inclusive 1-based ranges: [2-4] -> 3 pages, [1-1] -> 1 page
    result = merge_pdfs([(pdf_a, 2, 4), (pdf_b, 1, 1)], output=output)

    assert result == output
    assert len(PdfReader(output).pages) == 4


def test_merge_mixed_full_and_sliced(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 3)
    pdf_b = create_pdf(tmp_path / "b.pdf", 4)
    output = tmp_path / "mixed.pdf"

    result = merge_pdfs([(pdf_a, None, None), (pdf_b, 2, 3)], output=output)

    assert len(PdfReader(result).pages) == 5


# --- Auto-Incrementing Filenames & --force ---


def test_auto_increment_filename_collisions(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 1)
    pdf_b = create_pdf(tmp_path / "b.pdf", 1)
    base_output = tmp_path / "merged.pdf"

    first = merge_pdfs([(pdf_a, None, None)], output=base_output)
    second = merge_pdfs([(pdf_a, None, None), (pdf_b, None, None)], output=base_output)
    third = merge_pdfs([(pdf_b, None, None)], output=base_output)

    assert first == tmp_path / "merged.pdf"
    assert second == tmp_path / "merged_1.pdf"
    assert third == tmp_path / "merged_2.pdf"
    assert len(PdfReader(first).pages) == 1
    assert len(PdfReader(second).pages) == 2
    assert len(PdfReader(third).pages) == 1


def test_force_overwrites_existing_file(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 1)
    pdf_b = create_pdf(tmp_path / "b.pdf", 4)
    output = tmp_path / "merged.pdf"

    merge_pdfs([(pdf_a, None, None)], output=output)
    assert len(PdfReader(output).pages) == 1

    overwritten = merge_pdfs(
        [(pdf_a, None, None), (pdf_b, None, None)],
        output=output,
        force=True,
    )

    assert overwritten == output
    assert not (tmp_path / "merged_1.pdf").exists()
    assert len(PdfReader(output).pages) == 5


# --- Invalid Inputs ---


@pytest.mark.parametrize(
    "bad_spec",
    [
        "doc.pdf:1-3",          # Missing square brackets
        "doc.pdf:[3-1]",        # Start greater than end
        "doc.pdf:[0-2]",        # Zero-based page index
        "doc.pdf:[-1-3]",       # Negative start page
        "doc.pdf:[1-]",         # Incomplete range
        "doc.pdf:[abc]",        # Non-numeric range
        ":[1-2]",               # Missing filename
    ],
)
def test_parse_file_range_rejects_invalid_specs(bad_spec: str) -> None:
    with pytest.raises(Exception):
        parse_file_range(bad_spec)


def test_missing_input_file_raises(tmp_path: Path) -> None:
    missing = tmp_path / "does_not_exist.pdf"
    with pytest.raises(FileNotFoundError):
        merge_pdfs([(missing, None, None)], output=tmp_path / "out.pdf")


def test_out_of_bounds_page_range_raises(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 3)
    with pytest.raises(ValueError):
        merge_pdfs([(pdf_a, 1, 10)], output=tmp_path / "out.pdf")


def test_start_page_greater_than_end_page_raises(tmp_path: Path) -> None:
    pdf_a = create_pdf(tmp_path / "a.pdf", 5)
    with pytest.raises(ValueError):
        merge_pdfs([(pdf_a, 4, 2)], output=tmp_path / "out.pdf")


# --- CLI End-to-End Tests ---


def test_cli_end_to_end_merge_and_force(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    create_pdf(tmp_path / "notes.pdf", 4)
    create_pdf(tmp_path / "hw.pdf", 3)

    # First run with slicing and custom output
    exit_code = main(["notes.pdf:[1-2]", "hw.pdf:[2-3]", "-o", "packet.pdf"])
    assert exit_code == 0
    assert len(PdfReader(tmp_path / "packet.pdf").pages) == 4

    # Second run without --force creates packet_1.pdf
    exit_code = main(["notes.pdf", "-o", "packet.pdf"])
    assert exit_code == 0
    assert (tmp_path / "packet_1.pdf").exists()

    # Third run with --force overwrites packet.pdf
    exit_code = main(["notes.pdf:[1-1]", "-o", "packet.pdf", "--force"])
    assert exit_code == 0
    assert len(PdfReader(tmp_path / "packet.pdf").pages) == 1