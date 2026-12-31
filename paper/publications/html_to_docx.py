"""Convert generated publication HTML into editable DOCX files."""

from __future__ import annotations

from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def _set_run_font(run, size: float = 11.5, bold: bool = False, italic: bool = False) -> None:
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0x11, 0x11, 0x11)


def _add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    _set_run_font(run, 10)


def _setup(doc: Document, header: str) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header_p.add_run(header)
    _set_run_font(run, 9)
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_page_number(footer_p)
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11.5)
    style.paragraph_format.space_after = Pt(8)
    style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    style.paragraph_format.line_spacing = 1.15


def _apply_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        if edge in {"top", "bottom"}:
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), "8")
            element.set(qn("w:color"), "111111")
        elif edge == "insideH":
            element.set(qn("w:val"), "single")
            element.set(qn("w:sz"), "4")
            element.set(qn("w:color"), "666666")
        else:
            element.set(qn("w:val"), "nil")
        borders.append(element)
    tbl_pr.append(borders)


def _img_path(src: str) -> Path:
    parsed = urlparse(src)
    if parsed.scheme == "file":
        return Path(unquote(parsed.path))
    return Path(src)


class _HtmlToDocx(HTMLParser):
    def __init__(self, doc: Document, base_dir: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.doc = doc
        self.base_dir = base_dir
        self.in_body = False
        self.skip = False
        self.stack: list[str] = []
        self.runs: list[tuple[str, dict]] = []
        self.para_class = ""
        self.list_type: str | None = None
        self.table: list[list[str]] | None = None
        self.row: list[str] | None = None
        self.cell_parts: list[str] | None = None
        self.caption = ""
        self.in_caption = False
        self.figure_src: str | None = None
        self.figcaption = ""
        self.in_figcaption = False
        self.bold = 0
        self.italic = 0
        self.sup = 0
        self.sub = 0
        self.href: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = {k: v or "" for k, v in attrs}
        if tag == "body":
            self.in_body = True
            return
        if not self.in_body:
            return
        if tag in {"script", "style"}:
            self.skip = True
            return
        self.stack.append(tag)
        if tag in {"strong", "b"}:
            self.bold += 1
        elif tag in {"em", "i"}:
            self.italic += 1
        elif tag == "sup":
            self.sup += 1
        elif tag == "sub":
            self.sub += 1
        elif tag == "a":
            self.href = attr.get("href") or None
        elif tag == "br":
            self._add_text("\n")
        elif tag in {"p", "h1", "h2", "h3", "li"}:
            self.runs = []
            self.para_class = attr.get("class", "")
        elif tag in {"ul", "ol"}:
            self.list_type = tag
        elif tag == "table":
            self.table = []
            self.caption = ""
        elif tag == "caption":
            self.in_caption = True
            self.caption = ""
        elif tag == "tr":
            self.row = []
        elif tag in {"td", "th"}:
            self.cell_parts = []
        elif tag == "figure":
            self.figure_src = None
            self.figcaption = ""
        elif tag == "img":
            self.figure_src = attr.get("src", "")
        elif tag == "figcaption":
            self.in_figcaption = True
            self.figcaption = ""

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"}:
            self.skip = False
            return
        if not self.in_body:
            return
        if tag in {"strong", "b"} and self.bold:
            self.bold -= 1
        elif tag in {"em", "i"} and self.italic:
            self.italic -= 1
        elif tag == "sup" and self.sup:
            self.sup -= 1
        elif tag == "sub" and self.sub:
            self.sub -= 1
        elif tag == "a":
            self.href = None
        elif tag in {"p", "h1", "h2", "h3"}:
            self._flush_paragraph(tag)
        elif tag == "li":
            self._flush_paragraph("li")
        elif tag in {"ul", "ol"}:
            self.list_type = None
        elif tag in {"td", "th"}:
            if self.row is not None and self.cell_parts is not None:
                self.row.append("".join(self.cell_parts).strip())
            self.cell_parts = None
        elif tag == "tr":
            if self.table is not None and self.row is not None:
                self.table.append(self.row)
            self.row = None
        elif tag == "caption":
            self.in_caption = False
        elif tag == "table":
            self._flush_table()
        elif tag == "figcaption":
            self.in_figcaption = False
        elif tag == "figure":
            self._flush_figure()
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data: str) -> None:
        if not self.in_body or self.skip:
            return
        if self.in_caption:
            self.caption += data
            return
        if self.in_figcaption:
            self.figcaption += data
            return
        if self.cell_parts is not None:
            self.cell_parts.append(data)
            return
        if self.stack and self.stack[-1] in {"p", "h1", "h2", "h3", "li", "strong", "em", "b", "i", "sup", "sub", "span"}:
            self._add_text(data)
        elif any(t in {"p", "h1", "h2", "h3", "li"} for t in self.stack):
            self._add_text(data)

    def _add_text(self, text: str) -> None:
        if not text:
            return
        self.runs.append(
            (
                text,
                {
                    "bold": self.bold > 0,
                    "italic": self.italic > 0,
                    "sup": self.sup > 0,
                    "sub": self.sub > 0,
                    "href": self.href,
                },
            )
        )

    def _flush_paragraph(self, tag: str) -> None:
        text = "".join(part for part, _ in self.runs).strip()
        if not text and tag != "p":
            self.runs = []
            return
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(8)
        if tag in {"h1", "h2", "h3"}:
            para.paragraph_format.keep_with_next = True
            para.paragraph_format.space_before = Pt(12 if tag != "h1" else 0)
            para.paragraph_format.space_after = Pt(6)
        if tag == "li":
            para.paragraph_format.left_indent = Inches(0.25)
            prefix = "• "
            run = para.add_run(prefix)
            _set_run_font(run, 11.5)
        size = 11.5
        if tag == "h1":
            size = 16
        elif tag == "h2":
            size = 13
        elif tag == "h3":
            size = 12
        elif "kicker" in self.para_class:
            size = 10.5
        elif "subtitle" in self.para_class:
            size = 12
        elif "note" in self.para_class or "small" in self.para_class or "eq-note" in self.para_class:
            size = 10
        elif "eq" in self.para_class:
            size = 11.5
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for chunk, flags in self.runs:
            run = para.add_run(chunk)
            _set_run_font(
                run,
                size,
                bold=flags["bold"] or tag in {"h1", "h2", "h3"} or "kicker" in self.para_class,
                italic=flags["italic"] or "subtitle" in self.para_class or "note" in self.para_class,
            )
            run.font.superscript = flags["sup"]
            run.font.subscript = flags["sub"]
            if flags["href"]:
                link = OxmlElement("w:hyperlink")
                link.set(qn("r:id"), para.part.relate_to(flags["href"], RT.HYPERLINK, is_external=True))
                run.font.underline = True
                link.append(run._r)
                para._p.append(link)
        self.runs = []
        self.para_class = ""

    def _flush_table(self) -> None:
        if not self.table:
            self.table = None
            return
        if self.caption.strip():
            cap = self.doc.add_paragraph()
            cap.paragraph_format.keep_with_next = True
            cap.paragraph_format.space_after = Pt(4)
            run = cap.add_run(self.caption.strip())
            _set_run_font(run, 10.5, bold=True)
        cols = max(len(row) for row in self.table)
        table = self.doc.add_table(rows=len(self.table), cols=cols)
        for r_idx, row in enumerate(self.table):
            for c_idx in range(cols):
                value = row[c_idx] if c_idx < len(row) else ""
                cell = table.rows[r_idx].cells[c_idx]
                cell.text = ""
                run = cell.paragraphs[0].add_run(value)
                _set_run_font(run, 8.5 if cols >= 7 else 9, bold=(r_idx == 0))
        _apply_table_borders(table)
        self.doc.add_paragraph()
        self.table = None
        self.caption = ""

    def _flush_figure(self) -> None:
        if self.figure_src:
            path = self.base_dir / _img_path(self.figure_src)
            if path.exists():
                para = self.doc.add_paragraph()
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = para.add_run()
                run.add_picture(str(path), width=Inches(6.3))
        if self.figcaption.strip():
            cap = self.doc.add_paragraph()
            cap.paragraph_format.space_after = Pt(8)
            run = cap.add_run(self.figcaption.strip())
            _set_run_font(run, 10.5, italic=True)
        self.figure_src = None
        self.figcaption = ""


def html_file_to_docx(html_path: Path, docx_path: Path, header: str, title: str | None = None) -> None:
    doc = Document()
    _setup(doc, header)
    parser = _HtmlToDocx(doc, html_path.parent)
    parser.feed(html_path.read_text(encoding="utf-8"))
    parser.close()
    release = datetime(2026, 12, 31, 0, 0, 0)
    doc.core_properties.author = "Wilfred Assolloh"
    doc.core_properties.subject = "Bunker Hill Community College"
    doc.core_properties.title = title or header
    doc.core_properties.comments = ""
    doc.core_properties.created = release
    doc.core_properties.modified = release
    doc.save(docx_path)
