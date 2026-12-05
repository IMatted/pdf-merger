# pdf-merger

* **Author:** Danish Singh
* **Python Version: 3.15
* **Core Library:** pypdf

A fast, local CLI tool built with Python and `pypdf` to merge and slice PDFs directly from the terminal.

## Why I Built This
Merging PDFs shouldn't take 10 minutes of my time searching for a website, dodging paywalls, uploading personal documents to third-party servers, or creating an account just to download a file.

I wanted to create a lightweight, local alternative that preserves my privacy and can be run from the terminal. This tool isn't intended to replace Adobe Acrobat. It's a simple, dumb utility with a clean CLI, built to solve a problem in my daily workflow.



## Installation

### Option 1: Install as a Global CLI Tool (Recommended)
If you have [`uv`](https://docs.astral.sh/uv/) installed, you can install `merge` globally from GitHub so it is available anywhere in your terminal:

```bash
uv tool install git+https://github.com/IMatted/pdf-merger.git
```
*(Or, if you have already cloned the repository locally, run `uv tool install .` from the project root.)*

### Option 2: Local Development Setup
To clone the repository and run tests locally:

```bash
git clone https://github.com/IMatted/pdf-merger.git
cd pdf-merger
uv sync
```

Once synced, run the CLI with `uv run merge` or execute the test suite with `uv run pytest`.



## Usage

### 1. Basic Merge (Default Output)
Merge two or more PDFs in order. By default, the output is saved to `merged.pdf` (auto-incrementing to `merged_1.pdf`, `merged_2.pdf`, etc. if the file already exists):

```bash
merge doc1.pdf doc2.pdf
```

### 2. Specify an Output Filename (`-o` / `--output`)
Save the combined file to a custom path or filename:

```bash
merge report.pdf appendix.pdf -o final_submission.pdf
```

### 3. Extract & Merge Specific Page Ranges (`:[start-end]`)
Slice inclusive 1-based page ranges from each input file before merging:

```bash
merge "lecture_notes.pdf:[1-5]" "homework.pdf:[2-4]" -o study_guide.pdf
```

*(Note: Wrap arguments containing `[` and `]` in quotes so your shell does not treat them as wildcard patterns.)*

### 4. Mix Full PDFs and Sliced Pages
Combine entire documents with specific page selections in a single command:

```bash
merge cover_page.pdf "chapters.pdf:[10-25]" references.pdf -o packet.pdf
```

### 5. Overwrite an Existing Output File (`-f` / `--force`)
Bypass the auto-incrementing collision protection and overwrite the target file directly:

```bash
merge draft1.pdf draft2.pdf -o final.pdf --force
```

### 6. Filenames with Spaces
Quote paths containing spaces as usual:

```bash
merge "Lecture Notes.pdf:[1-3]" "Assignment 4.pdf:[1-2]" -o "Combined Notes.pdf"
```

### CLI Options

| Flag / Argument | Description | Default |
| :--- | :--- | :--- |
| `FILE[:[START-END]]` | One or more input PDFs with optional inclusive page range | Required |
| `-o`, `--output` | Output file path | `merged.pdf` |
| `-f`, `--force` | Overwrite output file if it already exists | `False` (auto-increments) |
| `-h`, `--help` | Show help message and exit | — |


# AI Disclaimer

Generative AI was used in this project to develop unittests for source code.