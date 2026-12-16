"""Compare a drawing register with a complete, page-level delivery list."""
import argparse
import csv
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
from contextlib import closing


def read_csv(path, header):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != header:
            raise ValueError(f"{path.name}: expected header {','.join(header)}")
        for row in reader:
            if len(row) != len(header):
                raise ValueError(f"{path.name}, line {reader.line_num}: wrong field count")
            if not all(cell.isprintable() for cell in row):
                raise ValueError(f"{path.name}, line {reader.line_num}: control character in field")
            yield [cell.strip() for cell in row]


def reconcile(register, delivery, page_count):
    if not 1 <= page_count <= 2**63 - 1:
        raise ValueError("Page count must be positive and fit a signed 64-bit integer.")
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE register (sheet TEXT PRIMARY KEY, rev TEXT NOT NULL);
            CREATE TABLE delivery (page INTEGER PRIMARY KEY, sheet TEXT, rev TEXT);
            CREATE INDEX by_sheet ON delivery (sheet);
        """)
        for sheet, rev in read_csv(register, ["sheet_id", "revision"]):
            if not sheet or not rev:
                raise ValueError("Every register row needs a sheet ID and revision.")
            try:
                db.execute("INSERT INTO register VALUES (?,?)", (sheet, rev))
            except sqlite3.IntegrityError:
                raise ValueError(f"Duplicate register ID: {sheet}") from None
        if not db.execute("SELECT 1 FROM register LIMIT 1").fetchone():
            raise ValueError("The register is empty.")

        for page, sheet, rev in read_csv(delivery, ["page", "sheet_id", "revision"]):
            if not page.isascii() or not page.isdigit() or not 1 <= int(page) <= page_count:
                raise ValueError(f"Expected an integer page from 1 to {page_count}, got {page!r}.")
            try:
                db.execute("INSERT INTO delivery VALUES (?,?,?)", (int(page), sheet, rev))
            except sqlite3.IntegrityError:
                raise ValueError(f"Duplicate page number: {page}") from None
        if db.execute("SELECT count(*) FROM delivery").fetchone()[0] != page_count:
            raise ValueError("Include every page once. Leave unreadable sheet IDs blank.")
        unknown = db.execute("SELECT 1 FROM delivery WHERE sheet='' LIMIT 1").fetchone()
        findings = []
        for sheet, expected in db.execute("SELECT * FROM register ORDER BY sheet"):
            hits = db.execute(
                "SELECT page,rev FROM delivery WHERE sheet=? ORDER BY page", (sheet,)
            ).fetchall()
            if not hits:
                status = "Unconfirmed" if unknown else "Missing"
            elif len(hits) > 1:
                status = "Duplicate"
            elif not hits[0][1]:
                status = "Revision unreadable"
            elif hits[0][1] != expected:
                status = "Revision mismatch"
            else:
                status = "Match"
            observed = ", ".join(f"p. {p} (rev {r or '?'})" for p, r in hits)
            findings.append((sheet, expected, observed, status))

        for page, sheet, rev in db.execute("""
            SELECT d.page, d.sheet, d.rev FROM delivery d
            LEFT JOIN register r ON r.sheet=d.sheet
            WHERE r.sheet IS NULL ORDER BY d.page
        """):
            findings.append((sheet, "", f"p. {page} (rev {rev or '?'})",
                             "Unlisted" if sheet else "ID unreadable"))
        return findings


def cell(value):
    # Escape table delimiters, HTML, link syntax and URL punctuation in input.
    text = "".join(c if c.isalnum() or c in " .,()?-/" else f"&#{ord(c)};"
                   for c in value)
    return re.sub(r"(?i)(?<=www)\.", "&#46;", text) or "—"


def report(rows, count):
    flagged = sum(row[-1] != "Match" for row in rows)
    lines = [
        "# Drawing register review", "",
        f"**{count} pages checked** · {flagged} rows need review", "",
        "Read the unidentified pages before requesting a replacement sheet. "
        "A blank ID can hide a sheet that appears to be missing.", "",
        "| Sheet | Expected revision | Delivered page and revision | Result |",
        "| --- | --- | --- | --- |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(map(cell, row)) + " |")
    lines.extend(["", "A match covers the supplied ID and revision only. "
                  "It does not confirm drawing content or approval status.", ""])
    return "\n".join(lines)


def save_new(path, text):
    # A hard link publishes the completed file atomically without replacing an
    # existing file, even if another process creates the destination meanwhile.
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False,
                                     encoding="utf-8", newline="\n") as tmp:
        scratch = Path(tmp.name)
        try:
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            tmp.close()
            scratch.unlink()
            raise
    try:
        os.link(scratch, path)
    except FileExistsError:
        raise ValueError(f"{path} already exists. Choose a new output name.") from None
    finally:
        scratch.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path)
    parser.add_argument("delivery", type=Path)
    parser.add_argument("--pages", type=int, required=True, help="Actual size of the delivery")
    parser.add_argument("--output", type=Path, help="New Markdown file. Defaults to stdout.")
    args = parser.parse_args()
    try:
        text = report(reconcile(args.register, args.delivery, args.pages), args.pages)
        if args.output:
            save_new(args.output, text)
        else:
            sys.stdout.buffer.write(text.encode("utf-8"))
    except (OSError, ValueError, csv.Error, sqlite3.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
