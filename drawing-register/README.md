# Drawing Register Check

**Construction document control** · Python and SQLite · Working prototype

[See the seven-page review](SAMPLE.md) · [Inspect the code](check.py) · [Read the tests](test_check.py)

A project engineer receives a drawing set. The register calls for A-103, but no readable page carries that ID. One page has an illegible title block. Should the engineer request a replacement or check that page first?

This command compares a sheet register with a page-by-page inventory. It gives a superintendent, coordinator or document controller a short list to review before issuing drawings, chasing a missing sheet or marking a revision current.

## What the review tells you

| Finding | Example | Next check |
| --- | --- | --- |
| Duplicate | Pages 2 and 3 both say A-102, with different revisions. | Confirm which page belongs in the issue. |
| Revision mismatch | Page 4 says S-201 revision 03. The register expects 04. | Check the transmittal and current issue. |
| Unconfirmed | A-103 has no match and page 7 has no readable ID. | Identify page 7 before reporting A-103 missing. |
| Missing | No page matches the expected ID, and every ID is readable. | Confirm the register and page inventory cover the same package. |

The report also identifies unlisted sheets and unreadable revisions. It never chooses between two versions for you.

## Run the example

Use Python 3.10 or newer with the standard `sqlite3` module. No package installation, server or network connection is needed. From this directory, run the following commands. On Windows, substitute `py -3` for `python` if appropriate.

```sh
python check.py register.csv delivery.csv --pages 7 --output review.md
python -m unittest -v
```

Open `review.md` in a Markdown viewer. The supplied synthetic data produces **one match and six rows to review**. Omitting `--output` writes the report to standard output. The `--output` option refuses to overwrite an existing file. Shell redirection can overwrite a file before the program starts. Choose a fresh name for each run. Exit code 0 means the comparison completed, even when it found discrepancies. Input and output errors return 2.

## Prepare a new comparison

1. Export [the register](register.csv) as UTF-8 CSV with the header `sheet_id,revision`. Use a single row for every expected sheet. Keep leading zeros.
2. Prepare [the delivery inventory](delivery.csv) with the header `page,sheet_id,revision`. Include every page once. Use the sheet identifier in the title block. A reference to another sheet in a note does not identify the page.
3. Leave an unreadable field blank. Supply the actual page count from the delivery, independent of the CSV row count. Page numbers must span 1 through that count.
4. Compare the output against the source documents. Keep real drawing sets and reports in your own approved storage.

## How it works

Python validates both files and loads an in-memory SQLite database. Unique keys reject ambiguous register rows and duplicate page numbers. An indexed lookup groups pages by sheet ID. A second query finds pages without a register match. The report retains the page numbers, expected revisions and observed revisions.

IDs and revisions are case-sensitive text after trimming surrounding whitespace. `01` and `1` differ. A single unreadable ID makes every unmatched expected sheet unconfirmed. A duplicate takes precedence over a revision mismatch so the reader can inspect all of its pages together.

## Validation and limits

Nine tests cover missing and unidentified pages, duplicates, exact revision text, bad inputs, Markdown handling and repeat runs. The CLI test compares the generated file with the checked-in sample. Tests ran on Windows with Python 3.14.11 and SQLite 3.50.4.

This experiment compares supplied data. It cannot read PDFs, verify that a drawing is approved or detect a misread ID that happens to match. File output needs a filesystem that supports hard links. The next experiment is to preserve source-page references from a title-block export and test how often a reviewer must resolve uncertain labels.

## Credits and use

Original, AI-generated implementation and tests for Ben Iskander's Engineering Lab. The examples are synthetic. Python and SQLite are accessed through the standard library. No third-party source is bundled. No open-source license has been granted for the original code. [Ask about use or collaboration](https://github.com/BenIskander/engineering-lab/issues).
