from functools import lru_cache
from threading import Lock

from rag.embeddings import encode
from rag.vector_store import COLLECTION_NAME, QDRANT_PATH, ensure_index

# Guidance runs in parallel, but local Qdrant is not built for shared use.
# The lock also makes sure the model and index are only loaded once.
_search_lock = Lock()


@lru_cache(maxsize=1)
def get_client():
    """Open the index on first use, building it only if it is missing."""
    from qdrant_client import QdrantClient

    client = QdrantClient(path=QDRANT_PATH)
    try:
        ensure_index(client, encode)
    except Exception:
        # Release the index files so the next request can try again
        client.close()
        raise
    return client


def search_knowledge(query, top_k=3):

    with _search_lock:
        client = get_client()

        return client.query_points(
            collection_name=COLLECTION_NAME,
            query=encode([query])[0].tolist(),
            limit=top_k
        ).points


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
