import pymupdf
import os
import re

# Import the new ML recommendation engine
from ml_recommendation_engine import recommend_foods_ml


# ==========================================
# 1. Find the PDF automatically
# ==========================================

folder = os.path.dirname(os.path.abspath(__file__))

pdf_files = [
    file
    for file in os.listdir(folder)
    if file.lower().endswith(".pdf")
]

if len(pdf_files) == 0:
    print("No PDF blood report found in the project folder.")
    exit()


if len(pdf_files) > 1:

    print("Multiple PDF files found:")

    for i, file in enumerate(pdf_files, start=1):
        print(f"{i}. {file}")

    choice = int(input("\nEnter the PDF number to analyze: "))

    pdf_path = os.path.join(
        folder,
        pdf_files[choice - 1]
    )

else:

    pdf_path = os.path.join(
        folder,
        pdf_files[0]
    )


# ==========================================
# 2. Open PDF
# ==========================================

document = pymupdf.open(pdf_path)

print("\nPDF opened successfully!")
print("File:", os.path.basename(pdf_path))
print("Number of pages:", len(document))


# ==========================================
# 3. Extract text from PDF
# ==========================================

full_text = ""

for page in document:

    full_text += page.get_text() + "\n"


# ==========================================
# 4. Extract Hemoglobin
# ==========================================

hemoglobin_patterns = [

    r"Hemoglobin\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*g/dL",

    r"Hemoglobin\s+([0-9]+(?:\.[0-9]+)?)\s+g/dl",

    r"Hb\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*g/dL"

]

hemoglobin = None

for pattern in hemoglobin_patterns:

    match = re.search(
        pattern,
        full_text,
        re.IGNORECASE
    )

    if match:

        hemoglobin = float(match.group(1))

        break


# ==========================================
# 5. Extract HbA1c
# ==========================================

hba1c_patterns = [

    r"HbA1c\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*%",

    r"HbA1C\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*%",

    r"Glycosylated Hb\s*\(HbA1C\)\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*%"

]

hba1c = None

for pattern in hba1c_patterns:

    match = re.search(
        pattern,
        full_text,
        re.IGNORECASE
    )

    if match:

        hba1c = float(match.group(1))

        break


# ==========================================
# 6. Extract Total Cholesterol
# ==========================================

cholesterol_patterns = [

    r"Total Cholesterol\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*mg/dL",

    r"Cholesterol-Total\s*[:\-]?\s*([0-9]+(?:\.[0-9]+)?)\s*mg/dL",

    r"Total Cholesterol\s+([0-9]+(?:\.[0-9]+)?)\s+mg/dL"

]

cholesterol = None

for pattern in cholesterol_patterns:

    match = re.search(
        pattern,
        full_text,
        re.IGNORECASE
    )

    if match:

        cholesterol = float(match.group(1))

        break


# ==========================================
# 7. Display extracted values
# ==========================================

print("\n==============================")
print("EXTRACTED BLOOD REPORT VALUES")
print("==============================")

print("Hemoglobin        :", hemoglobin)
print("HbA1c             :", hba1c)
print("Total Cholesterol :", cholesterol)


# ==========================================
# 8. Check extraction
# ==========================================

if (
    hemoglobin is None
    or hba1c is None
    or cholesterol is None
):

    print("\nSome required blood values could not be extracted.")

    if hemoglobin is None:
        print("- Hemoglobin not found")

    if hba1c is None:
        print("- HbA1c not found")

    if cholesterol is None:
        print("- Total Cholesterol not found")

    print("\nPlease check the PDF format.")


# ==========================================
# 9. Send values to ML recommendation engine
# ==========================================

else:

    print("\nExtraction completed successfully!")

    recommend_foods_ml(
        hemoglobin,
        hba1c,
        cholesterol
    )