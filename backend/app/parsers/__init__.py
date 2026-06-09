from pathlib import Path

from .doc_parser import parse_doc
from .docx_parser import parse_docx
from .pdf_parser import parse_pdf
from .rtf_parser import parse_rtf
from .text_parser import parse_text

SUPPORTED_SUFFIXES = frozenset({".pdf", ".docx", ".doc", ".rtf", ".txt", ".md", ".markdown"})

# OLE2 / Compound File Binary signature — legacy binary Word (.doc). WPS and
# older Office often emit this even when the file is named ".docx", which
# python-docx (OOXML/zip only) can't open.
_OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def _is_ole2(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            return f.read(8) == _OLE2_MAGIC
    except OSError:
        return False


def parse_document(path: Path) -> str:
    """Dispatch to the right parser based on file extension. Returns plain text."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return parse_pdf(path)
    if suffix == ".docx":
        # A ".docx" that is actually legacy binary .doc (common from WPS) must
        # go through the LibreOffice converter, not python-docx.
        if _is_ole2(path):
            return parse_doc(path)
        return parse_docx(path)
    if suffix == ".doc":
        return parse_doc(path)
    if suffix == ".rtf":
        return parse_rtf(path)
    if suffix in (".txt", ".md", ".markdown"):
        return parse_text(path)
    raise ValueError(f"Unsupported file type: {suffix}")
