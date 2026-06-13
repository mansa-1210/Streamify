"""Convert STREAMIFY_ACADEMIC_PROJECT_REPORT.md to PDF."""
from pathlib import Path
import re

import markdown
from xhtml2pdf import pisa

ROOT = Path(__file__).resolve().parent
MD_PATH = ROOT / "STREAMIFY_ACADEMIC_PROJECT_REPORT.md"
PDF_PATH = ROOT / "STREAMIFY_ACADEMIC_PROJECT_REPORT.pdf"

CSS = """
@page {
    size: A4;
    margin: 2cm;
}
body {
    font-family: "Times New Roman", Times, serif;
    font-size: 11pt;
    line-height: 1.5;
    color: #111;
}
h1 { font-size: 18pt; margin-top: 18pt; page-break-before: always; }
h1:first-of-type { page-break-before: auto; }
h2 { font-size: 14pt; margin-top: 14pt; }
h3 { font-size: 12pt; margin-top: 12pt; }
h4 { font-size: 11pt; margin-top: 10pt; }
p, li { text-align: justify; }
table {
    border-collapse: collapse;
    width: 100%;
    margin: 10pt 0;
    font-size: 9pt;
}
th, td {
    border: 1px solid #333;
    padding: 4pt 6pt;
    vertical-align: top;
}
th { background-color: #e8eef5; }
pre, code {
    font-family: Consolas, "Courier New", monospace;
    font-size: 8pt;
    background: #f5f5f5;
}
pre {
    white-space: pre-wrap;
    word-wrap: break-word;
    padding: 8pt;
    border: 1px solid #ccc;
}
.page-break { page-break-after: always; }
blockquote { margin-left: 20pt; color: #444; }
"""


def preprocess(md: str) -> str:
    # Remove YAML front matter
    if md.startswith("---"):
        end = md.find("---", 3)
        if end != -1:
            md = md[end + 3 :].lstrip()
    # HTML page-break hints from report
    md = md.replace(
        '<div style="page-break-after: always;"></div>',
        '<div class="page-break"></div>',
    )
    return md


def md_to_html(md: str) -> str:
    extensions = ["tables", "fenced_code", "nl2br", "sane_lists"]
    body = markdown.markdown(md, extensions=extensions)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Streamify Academic Project Report</title>
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""


def html_to_pdf(html: str, dest: Path) -> None:
    with open(dest, "wb") as out:
        status = pisa.CreatePDF(html.encode("utf-8"), dest=out, encoding="utf-8")
    if status.err:
        raise RuntimeError(f"PDF generation failed with {status.err} error(s)")


def main() -> None:
    if not MD_PATH.exists():
        raise FileNotFoundError(MD_PATH)
    md = preprocess(MD_PATH.read_text(encoding="utf-8"))
    html = md_to_html(md)
    html_to_pdf(html, PDF_PATH)
    size_mb = PDF_PATH.stat().st_size / (1024 * 1024)
    print(f"Created: {PDF_PATH}")
    print(f"Size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
