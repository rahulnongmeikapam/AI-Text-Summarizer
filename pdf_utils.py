
from io import BytesIO

from pypdf import PdfReader


# --------------------------------
# 1. PDF TEXT EXTRACTION
# --------------------------------

def extract_text_from_pdf(pdf_file):

    if pdf_file is None:
        raise ValueError("Please upload a PDF file.")

    try:

        # Read the uploaded PDF
        pdf_bytes = pdf_file.read()

        if not pdf_bytes:
            raise ValueError("The uploaded PDF is empty.")

        pdf_stream = BytesIO(pdf_bytes)

        reader = PdfReader(pdf_stream)

        # Check whether PDF is encrypted
        if reader.is_encrypted:

            try:
                result = reader.decrypt("")

                if result == 0:
                    raise ValueError(
                        "This PDF is password-protected. "
                        "Please upload an unlocked PDF."
                    )

            except Exception as error:
                raise ValueError(
                    "Unable to open the encrypted PDF. "
                    "Please upload an unlocked PDF."
                ) from error

        page_texts = []
        empty_pages = []

        # Extract text page by page
        for page_number, page in enumerate(reader.pages, start=1):

            extracted_text = page.extract_text() or ""

            extracted_text = extracted_text.strip()

            if extracted_text:

                page_texts.append(
                    f"[Page {page_number}]\n{extracted_text}"
                )

            else:

                empty_pages.append(page_number)

        # Check if the entire PDF contains extractable text
        if not page_texts:

            raise ValueError(
                "No readable text was found in this PDF. "
                "It may be a scanned document. "
                "OCR support is not available yet."
            )

        # Combine text from all pages
        full_text = "\n\n".join(page_texts)

        return {
            "text": full_text,
            "total_pages": len(reader.pages),
            "pages_with_text": len(page_texts),
            "empty_pages": empty_pages
        }

    except ValueError:
        raise

    except Exception as error:

        raise ValueError(
            f"Unable to process this PDF: {error}"
        ) from error
