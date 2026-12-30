"""
Извлечение текста из файла технологической карты (ТК) для приоритетной подачи в ИИ.
Поддержка: PDF, DOCX, TXT/MD; DOC — Windows (Word COM) или LibreOffice (soffice), если доступны.
"""
from __future__ import annotations

import io
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _normalize_whitespace(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\x07", "\n")
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip()


def _decode_plain(data: bytes) -> str:
    if data.startswith(b"\xef\xbb\xbf"):
        return data.decode("utf-8-sig", errors="replace")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("cp1251", errors="replace")


def extract_from_pdf(data: bytes) -> str:
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        try:
            parts: list[str] = []
            for i in range(doc.page_count):
                parts.append(doc.load_page(i).get_text() or "")
            return "\n\n".join(parts)
        finally:
            doc.close()
    except Exception:
        try:
            import pypdfium2

            pdf = pypdfium2.PdfDocument(data)
            parts = []
            for page in pdf:
                tp = page.get_textpage()
                parts.append(tp.get_text_range())
            return "\n\n".join(parts)
        except Exception as e:
            raise RuntimeError(f"Не удалось извлечь текст из PDF: {e}") from e


def extract_from_docx(data: bytes) -> str:
    from docx import Document

    doc = Document(io.BytesIO(data))
    lines: list[str] = []
    for p in doc.paragraphs:
        t = (p.text or "").strip()
        if t:
            lines.append(t)
    for table in doc.tables:
        for row in table.rows:
            cells = [(c.text or "").strip() for c in row.cells]
            if any(cells):
                lines.append("\t".join(cells))
    return "\n".join(lines)


def extract_from_doc_win32(data: bytes) -> str:
    try:
        import win32com.client as w32
    except ImportError:
        return ""

    with tempfile.NamedTemporaryFile(suffix=".doc", delete=False) as tmp:
        tmp.write(data)
        path = Path(tmp.name)
    try:
        word = w32.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(str(path), ReadOnly=True)
        try:
            text = doc.Content.Text or ""
        finally:
            doc.Close(False)
            word.Quit()
        return text
    finally:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass


def extract_from_doc_libreoffice(data: bytes) -> str:
    soffice = shutil.which("soffice") or shutil.which("soffice.exe")
    if not soffice:
        return ""

    with tempfile.TemporaryDirectory() as d:
        in_path = Path(d) / "tech_card.doc"
        in_path.write_bytes(data)
        outdir = Path(d)
        try:
            subprocess.run(
                [soffice, "--headless", "--convert-to", "txt:Text", str(in_path), "--outdir", str(outdir)],
                check=True,
                capture_output=True,
                timeout=120,
                text=True,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError):
            return ""
        txt_path = outdir / "tech_card.txt"
        if not txt_path.is_file():
            return ""
        raw = txt_path.read_bytes()
        return _decode_plain(raw)


def extract_tech_card_text(filename: str, data: bytes) -> str:
    if not data:
        return ""
    name = (filename or "tech_card").lower()
    suffix = Path(name).suffix

    if suffix == ".pdf":
        text = extract_from_pdf(data)
    elif suffix == ".docx":
        text = extract_from_docx(data)
    elif suffix == ".doc":
        text = ""
        if sys.platform == "win32":
            try:
                text = extract_from_doc_win32(data)
            except Exception:
                text = ""
        if not text.strip():
            text = extract_from_doc_libreoffice(data)
    elif suffix in {".txt", ".md", ".text"}:
        text = _decode_plain(data)
    else:
        text = ""

    return _normalize_whitespace(text)
