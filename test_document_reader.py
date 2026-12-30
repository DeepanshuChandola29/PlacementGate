
from modules.jd_extraction.document_reader import extract_text

file_path = input("Enter document path: ")

try:
    extracted_text = extract_text(file_path)

    print("\nDocument extracted successfully!")
    print("\nExtracted Content:\n")
    print(extracted_text)

except Exception as error:
    print("\nExtraction Failed:", error)
