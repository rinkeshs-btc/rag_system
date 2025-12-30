# from flask import Flask, render_template, request, jsonify
# from rag import ask_rag
#
# app = Flask(__name__)
#
# @app.route("/")
# def home():
#     return render_template("index.html")
#
# @app.route("/chat", methods=["POST"])
# def chat():
#     data = request.get_json()
#     user_message = data.get("message", "")
#     response = ask_rag(user_message)
#     return jsonify({"response": response})
#
# if __name__ == "__main__":
#     app.run(debug=True)

import os
from flask import Flask, render_template, request, jsonify
from rag import ask_rag
from pdf_loader import load_pdf
from chunker import chunk_text
from embedder import get_embedding
from faiss_db import insert_chunk

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")
    response = ask_rag(user_message)
    return jsonify({"response": response})

@app.route("/upload", methods=["POST"])
def upload_pdf():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]

    if not file.filename.endswith(".pdf"):
        return jsonify({"error": "Only PDF files allowed"}), 400

    save_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(save_path)

    # Ingest PDF
    text = load_pdf(save_path)
    chunks = chunk_text(text)

    for chunk in chunks:
        emb = get_embedding(chunk)
        insert_chunk(chunk, emb)

    return jsonify({"message": f"{file.filename} uploaded and indexed successfully."})

# if __name__ == "__main__":
#     app.run(debug=True)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
