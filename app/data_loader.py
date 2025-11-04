import pandas as pd
from fastembed import TextEmbedding
from qdrant_client import models
from .qdrant_init import init_client, ensure_collection

def _row_text(r):
    return f"{r['name']} | {r['area']} | {r['tags']} | {r['desc']} | hours {r['hours']} | price {r['price_band']}"

def load_providers(csv_path="data/providers.csv", collection="providers"):
    df = pd.read_csv(csv_path)
    texts = [_row_text(r) for _, r in df.iterrows()]

    emb = TextEmbedding()
    client = init_client()
    ensure_collection(client, collection)

    # Batch embed (generator -> list)
    vectors = list(emb.embed(texts))

    payloads = []
    for i, (_, r) in enumerate(df.iterrows()):
        payloads.append(r.to_dict() | {"text": texts[i]})

    client.upsert(
        collection,
        points=[models.PointStruct(id=i, vector=vectors[i], payload=payloads[i]) for i in range(len(vectors))]
    )
    return client, collection, df
