from sentence_transformers import SentenceTransformer
from flask.cli import load_dotenv
import os
load_dotenv()

# model = SentenceTransformer("model")
model = SentenceTransformer(os.getenv("EMBEDDING_MODEL"))
def get_embedding(text: str) -> list[float]:
    return model.encode(text).tolist()
