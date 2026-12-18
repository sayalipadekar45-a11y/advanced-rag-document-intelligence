
import pymupdf
from pathlib import Path
from docx import Document


def extract_pdf_text(file_path):
    pages = []

    try:
        with pymupdf.open(file_path) as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()

                if text:
                    pages.append({
                        "page": page_number,
                        "text": text
                    })

    except Exception as error:
        raise ValueError(
            f"Unable to read PDF file: {error}"
        ) from error

    if not pages:
        raise ValueError(
            "The PDF contains no extractable text. "
            "Scanned PDFs may require OCR."
        )

    return pages


def extract_docx_text(file_path):
    try:
        document = Document(file_path)

        content = []

        # Extract paragraphs
        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if text:
                content.append(text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                    if cell.text.strip()
                )

                if row_text:
                    content.append(row_text)

        full_text = "\n".join(content)

    except Exception as error:
        raise ValueError(
            f"Unable to read DOCX file: {error}"
        ) from error

    if not full_text.strip():
        raise ValueError(
            "The DOCX file contains no extractable text."
        )

    return [{
        "page": 1,
        "text": full_text
    }]


def extract_txt_text(file_path):
    try:
        text = Path(file_path).read_text(
            encoding="utf-8",
            errors="ignore"
        ).strip()

    except Exception as error:
        raise ValueError(
            f"Unable to read TXT file: {error}"
        ) from error

    if not text:
        raise ValueError(
            "The TXT file is empty."
        )

    return [{
        "page": 1,
        "text": text
    }]


def extract_text(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError("The provided path is not a file.")

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    elif extension == ".docx":
        return extract_docx_text(file_path)

    elif extension == ".txt":
        return extract_txt_text(file_path)

    else:
        raise ValueError(
            "Unsupported file type. Supported: PDF, DOCX and TXT."
        )
