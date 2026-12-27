"""Reads your CV and wishes, and writes the new Word files."""
import re
import sys

from docx import Document
from docx.shared import Pt

BULLET = re.compile(r"^\s*[-•*▪●]\s*")
CONTACT = [
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),  # email
    re.compile(r"(?:https?://|www\.|linkedin\.com|github\.com)\S*", re.I),  # links
    re.compile(r"(?<!\w)\+?\(?\d[\d ()-]{7,}\d(?!\w)"),  # phone
]
YEARS = re.compile(r"^\s*(19|20)\d\d\s*-\s*(19|20)\d\d\s*$")


class CV:
    """A CV as numbered lines. The model never sees the name, email, phone number or links."""

    def __init__(self, raw):
        rows = [r.strip() for r in raw if r.strip()]
        if len(rows) < 5:
            sys.exit("I couldn't read enough text in your CV. If it is a scan, save it as a Word or text file.")
        self.name, self.contact, self.lines = rows[0], [], []
        for row in rows[1:]:
            clean = row
            for pattern in CONTACT:
                clean = pattern.sub(lambda m: m[0] if YEARS.match(m[0]) else "", clean)
            if clean != row:
                self.contact.append(row)
                continue
            # A PDF breaks long bullets into several rows, so join them again.
            if self.lines and BULLET.match(self.lines[-1]) and not BULLET.match(row) and row[0].islower():
                self.lines[-1] += " " + row
            else:
                self.lines.append(row)

    def text(self):
        return "\n".join(self.lines)

    def numbered(self):
        return "\n".join(f"{n}. {line}" for n, line in enumerate(self.lines, 1))

    def profile(self):
        """The short text near the top that a new summary replaces, if there is one."""
        for n, line in enumerate(self.lines[:5]):
            if not BULLET.match(line) and line.rstrip().endswith("."):
                return n
        return None

    def bullet(self, n):
        return "- " if BULLET.match(self.lines[n]) else ""

    def can_change(self, n):
        """Only list items and full sentences. Headings, employers and dates stay as they are."""
        return bool(BULLET.match(self.lines[n])) or self.lines[n].rstrip().endswith(".")

    def reorder(self, lines, first):
        """Move the chosen items to the top of the list they are already in."""
        wanted, result, n = [i - 1 for i in first], [], 0
        while n < len(lines):
            end = n
            while end < len(lines) and BULLET.match(self.lines[end]):
                end += 1
            if end == n:
                result.append(lines[n])
                n += 1
                continue
            group = list(range(n, end))
            top = [i for i in dict.fromkeys(wanted) if i in group]
            result += [lines[i] for i in top + [i for i in group if i not in top]]
            n = end
        return result


def read_cv(folder):
    for path in (folder / "cv.docx", folder / "cv.pdf", folder / "cv.txt"):
        if not path.exists():
            continue
        if path.suffix == ".docx":
            doc = Document(str(path))
            rows = []
            for part in doc.iter_inner_content():
                if hasattr(part, "rows"):  # a table
                    rows += [p.text for row in part.rows for cell in dict.fromkeys(row.cells) for p in cell.paragraphs]
                else:
                    listed = part.style.name.startswith("List") or (part._p.pPr is not None and part._p.pPr.numPr is not None)
                    rows.append(("- " if listed and part.text.strip() else "") + part.text)
        elif path.suffix == ".pdf":
            from pypdf import PdfReader

            rows = [r for page in PdfReader(str(path)).pages for r in (page.extract_text() or "").splitlines()]
        else:
            rows = path.read_text(encoding="utf-8-sig").splitlines()
        return CV(rows)
    sys.exit(f"Put your CV in the {folder.name} folder and name it cv.docx, cv.pdf or cv.txt.")


def read_wishes(folder):
    path = folder / "wishes.txt"
    if not path.exists():
        sys.exit(f"There is no wishes.txt in the {folder.name} folder. Copy example/wishes.txt there and change it.")
    text = path.read_text(encoding="utf-8-sig").strip()

    def field(name):
        found = re.search(rf"^{name}:[ \t]*(.*)$", text, re.I | re.M)
        return found[1].strip() if found else ""

    def items(name):
        return [w.strip() for w in field(name).split(",") if w.strip()]

    # The first place is your country. Any others are regions you can work from, such as Asia.
    return {"text": text, "places": items("Country"), "words": items("Search words")}


def _new_page():
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    doc.styles["Normal"].paragraph_format.space_after = Pt(4)
    return doc


def _top(doc, cv):
    name = doc.add_paragraph().add_run(cv.name)
    name.bold, name.font.size = True, Pt(20)
    for row in cv.contact:
        doc.add_paragraph(row)


def write_cv(path, cv, lines, summary):
    doc = _new_page()
    _top(doc, cv)
    if summary:
        doc.add_paragraph(summary)
    for line in lines:
        if BULLET.match(line):
            doc.add_paragraph(BULLET.sub("", line), style="List Bullet")
        elif line.isupper():
            doc.add_paragraph().add_run(line).bold = True
        else:
            doc.add_paragraph(line)
    doc.save(str(path))


def write_letter(path, cv, job, letter):
    doc = _new_page()
    _top(doc, cv)
    doc.add_paragraph(f"\nApplication for {job['title']}, {job['company']}\n")
    doc.add_paragraph("Hello,")
    for part in re.split(r"\n\s*\n", letter):
        doc.add_paragraph(part.strip())
    doc.add_paragraph(f"Kind regards,\n{cv.name}")
    doc.save(str(path))
