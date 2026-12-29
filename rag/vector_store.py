"""Builds the local Qdrant index from the career knowledge file.

Run this when deploying, and after editing the knowledge file (with the
backend stopped). It also downloads the embedding model if needed:
    python -m rag.vector_store
"""
import os

from rag.chunking import load_document, create_chunks, get_topic


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QDRANT_PATH = os.path.join(BASE_DIR, "qdrant_data")
DOCUMENT_PATH = os.path.join(BASE_DIR, "documents", "career_skills.txt")

COLLECTION_NAME = "career_knowledge"


def build_index(client, encode):
    """Replace the index. Embeds first, so a failure there keeps the old one."""
    from qdrant_client.models import Distance, VectorParams, PointStruct

    chunks = create_chunks(load_document(DOCUMENT_PATH))
    embeddings = encode(chunks)

    points = [
        PointStruct(
            id=index,
            vector=embedding.tolist(),
            payload={
                "topic": get_topic(chunk),
                "text": chunk
            }
        )
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings))
    ]

    if client.collection_exists(COLLECTION_NAME):
        client.delete_collection(COLLECTION_NAME)

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=len(embeddings[0]),
            distance=Distance.COSINE
        )
    )
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    return len(points)


def ensure_index(client, encode):
    """Build the index only if it is missing or empty."""
    if (
        client.collection_exists(COLLECTION_NAME)
        and client.count(COLLECTION_NAME).count > 0
    ):
        return False

    print("[RAG] Knowledge index not found. Building it...")
    print(f"[RAG] Indexed {build_index(client, encode)} topics.")
    return True


if __name__ == "__main__":

    from qdrant_client import QdrantClient
    from rag.embeddings import encode

    client = QdrantClient(path=QDRANT_PATH)
    print(f"Indexed {build_index(client, encode)} topics.")
    client.close()
