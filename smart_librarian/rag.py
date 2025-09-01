# rag.py
import os, uuid, json
import chromadb
from chromadb.config import Settings
from openai import OpenAI

PERSIST_DIR = os.environ.get("CHROMA_DIR", "chroma")

def _client():
    return chromadb.PersistentClient(path=PERSIST_DIR, settings=Settings(anonymized_telemetry=False))

def _oai():
    return OpenAI()  # relies on OPENAI_API_KEY env var

def _embed(texts, model="text-embedding-3-small"):
    resp = _oai().embeddings.create(model=model, input=texts)
    return [d.embedding for d in resp.data]

def ensure_loaded(collection_name="books", json_path="data/book_summaries.json"):
    db = _client()
    colls = {c.name for c in db.list_collections()}
    col = db.get_collection(collection_name) if collection_name in colls else db.create_collection(collection_name)
    if col.count() > 0:
        return col
    books = json.load(open(json_path, encoding="utf-8"))
    ids, docs, metas = [], [], []
    for b in books:
        ids.append(str(uuid.uuid4()))
        docs.append(b["short_summary"] + " Themes: " + ", ".join(b["themes"]))
        themes_str = ", ".join(b["themes"])     
        metas.append({"title": b["title"], "themes": themes_str})

    emb = _embed(docs)
    col.add(ids=ids, embeddings=emb, documents=docs, metadatas=metas)
    return col

def retrieve(query, k=5):
    col = ensure_loaded()
    q_emb = _embed([query])[0]
    res = col.query(query_embeddings=[q_emb], n_results=k)
    # normalize into a list of dicts
    out = []
    for i in range(len(res["ids"][0])):
        out.append({
            "document": res["documents"][0][i],
            "metadata": res["metadatas"][0][i]
        })
    return out
