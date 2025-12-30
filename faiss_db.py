import faiss
import os
import json
import numpy as np

INDEX_PATH = "data/faiss.index"
META_PATH = "data/metadata.json"
DIM = 384

os.makedirs("data", exist_ok=True)

# Load or create index
if os.path.exists(INDEX_PATH):
    index = faiss.read_index(INDEX_PATH)
else:
    index = faiss.IndexFlatL2(DIM)

# Load metadata
if os.path.exists(META_PATH):
    with open(META_PATH, "r") as f:
        metadata = json.load(f)
else:
    metadata = []


def save():
    faiss.write_index(index, INDEX_PATH)
    with open(META_PATH, "w") as f :
        json.dump(metadata, f, indent=2)


# def insert_chunk(content: str, embedding: list[float]):
#     vec = np.array([embedding]).astype("float32")
#     index.add(vec)
#     metadata.append({"type": "doc", "content": content})
#     save()


def insert_chunk(content: str, embedding: list[float]):
    vec = np.array([embedding]).astype("float32")
    index.add(vec)
    metadata.append({
        "type": "pdf",
        "content": content
    })
    save()


def insert_user_fact(user_id: str, key: str, value: str):
    text = f"{key}: {value}"
    metadata.append({
        "type": "user_fact",
        "user_id": user_id,
        "key": key,
        "value": value,
        "content": text
    })
    save()


# def similarity_search(query_embedding, k=5):
#     vec = np.array([query_embedding]).astype("float32")
#     distances, indices = index.search(vec, k)
#
#     results = []
#     for idx in indices[0]:
#         if idx < len(metadata):
#             results.append(metadata[idx]["content"])
#     return results


def similarity_search(query_embedding, k=5, memory_type="pdf"):
    vec = np.array([query_embedding]).astype("float32")
    distances, indices = index.search(vec, k)

    results = []
    for idx in indices[0]:
        if idx < len(metadata):
            item = metadata[idx]
            if item.get("type") == memory_type:
                results.append(item["content"])

    return results


def get_user_facts(user_id: str):
    return {
        item["key"]: item["value"]
        for item in metadata
        if item.get("type") == "user_fact" and item.get("user_id") == user_id
    }


def insert_conversation(user_id: str, role: str, content: str, embedding: list[float]):
    vec = np.array([embedding]).astype("float32")
    index.add(vec)

    metadata.append({
        "type": "conversation",
        "user_id": user_id,
        "role": role,
        "content": content
    })
    save()


def search_conversation(user_id: str, query_embedding, k=5):
    vec = np.array([query_embedding]).astype("float32")
    distances, indices = index.search(vec, k)

    results = []
    for idx in indices[0]:
        if idx < len(metadata):
            item = metadata[idx]
            if item.get("type") == "conversation" and item.get("user_id") == user_id:
                results.append(f"{item['role'].capitalize()}: {item['content']}")

    return results
