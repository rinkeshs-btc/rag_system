from pdf_loader import load_pdf
from chunker import chunk_text
from embedder import get_embedding
from faiss_db import insert_chunk

PDF_PATH = "data/sample_loan.pdf"

print("📥 Ingesting PDF...")
text = load_pdf(PDF_PATH)
chunks = chunk_text(text)

for chunk in chunks:
    emb = get_embedding(chunk)
    insert_chunk(chunk, emb)

print("✅ Ingestion complete.")
