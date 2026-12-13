"""PDF/Word to text with Docling + Tesseract (Macedonian, Albanian, English).

Optional dependency: pip install -r requirements-ocr.txt, plus the Tesseract
`mkd`, `sqi` and `eng` language packs. Not covered by the CI tests.
"""
from pathlib import Path

from .schema import Document


def ingest(path: Path) -> Document:
    if path.suffix.lower() == ".txt":
        return Document(id=path.stem, name=path.name, text=path.read_text(encoding="utf-8"))
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions, TesseractCliOcrOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    options = PdfPipelineOptions(do_ocr=True)
    options.ocr_options = TesseractCliOcrOptions(lang=["mkd", "sqi", "eng"])
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )
    result = converter.convert(path).document
    pages = [result.export_to_markdown(page_no=n) for n in sorted(result.pages)]
    text = "\f".join(pages) if pages else result.export_to_markdown()
    return Document(id=path.stem, name=path.name, text=text)
