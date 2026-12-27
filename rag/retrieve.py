from threading import Lock

from qdrant_client import QdrantClient

from rag.embeddings import model
from rag.vector_store import COLLECTION_NAME, QDRANT_PATH, ensure_index


client = QdrantClient(
    path=QDRANT_PATH
)

ensure_index(client, model.encode)

# Guidance runs in parallel, but local Qdrant is not built for shared use
_search_lock = Lock()


def search_knowledge(query, top_k=3):

    with _search_lock:
        query_embedding = model.encode(query).tolist()

        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_embedding,
            limit=top_k
        ).points

    return results


if __name__ == "__main__":

    query = "How can I process very large datasets?"

    results = search_knowledge(query)

    print("\nQuery:")
    print(query)

    print("\nRetrieved knowledge:")

    for result in results:

        print("\n---")
        print("Score:", result.score)
        print("Text:")
        print(result.payload["text"])