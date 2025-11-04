from qdrant_client import QdrantClient, models
from .config import EMBED_DIM, USE_QDRANT_CLOUD, QDRANT_URL, QDRANT_API_KEY

def init_client():
    if USE_QDRANT_CLOUD and QDRANT_URL and QDRANT_API_KEY:
        return QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
    return QdrantClient(":memory:")

def ensure_collection(client, name="providers"):
    client.recreate_collection(
        collection_name=name,
        vectors_config=models.VectorParams(size=EMBED_DIM, distance=models.Distance.COSINE)
    )
