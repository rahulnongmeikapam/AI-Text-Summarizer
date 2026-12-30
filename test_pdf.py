
from pdf_utils import extract_text_from_pdf


# Replace this with the name of your sample PDF.
PDF_PATH = "sample.pdf"


print("Starting PDF extraction...")

try:

    with open(PDF_PATH, "rb") as pdf_file:

        result = extract_text_from_pdf(pdf_file)

    print("\nPDF extraction successful!")

    print("\n========== PDF INFORMATION ==========")

    print("Total Pages:", result["total_pages"])

    print(
        "Pages with Text:",
        result["pages_with_text"]
    )

    print(
        "Empty Pages:",
        result["empty_pages"]
    )

    print("\n========== EXTRACTED TEXT ==========")

    print(result["text"][:2000])

    print("\nPDF extraction test completed!")

except Exception as error:

    print("\nPDF extraction failed!")
    print(error)
