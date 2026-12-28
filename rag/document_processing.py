import fitz
import os

DOCUMENT_FOLDER = "documents"

documents = []

for filename in os.listdir(DOCUMENT_FOLDER):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(DOCUMENT_FOLDER, filename)
        pdf = fitz.open(pdf_path)
        for page_number, page in enumerate(pdf):
            text = page.get_text("text")
            # Basic text cleaning
            text = " ".join(text.split())
            if text.strip():
                documents.append({
                    "text": text,
                    "source": filename,
                    "page": page_number + 1
                })
        pdf.close()

print("Total extracted pages:", len(documents))

for doc in documents[:3]:
    print("\nSource:", doc["source"])
    print("Page:", doc["page"])
    print("Text:", doc["text"][:300])


from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    chunk_overlap=300
)

chunks = []

for doc in documents:
    text_chunks = splitter.split_text(doc["text"])
    for chunk in text_chunks:
        chunks.append({
            "text": chunk,
            "source": doc["source"],
            "page": doc["page"]
        })

print("Total chunks:", len(chunks))

for chunk in chunks[:3]:
    print("\nSource:", chunk["source"])
    print("Page:", chunk["page"])
    print("Chunk:", chunk["text"][:300])