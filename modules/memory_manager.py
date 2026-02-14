import os, json, uuid
from typing import Optional

# Try to use ChromaDB; if unavailable, fallback to local JSON persistence & sentence-transformers similarity
try:
    import chromadb
    from chromadb.utils import embedding_functions
    from sentence_transformers import SentenceTransformer
    CHROMADB_AVAILABLE = True
except Exception:
    CHROMADB_AVAILABLE = False

class MemoryManager:
    def __init__(self, db_path: str = "./memory_db"):
        self.db_path = db_path
        os.makedirs(self.db_path, exist_ok=True)
        self.collection = None
        self.fallback_file = os.path.join(self.db_path, "memory.json")
        if CHROMADB_AVAILABLE:
            self.client = chromadb.PersistentClient(path=self.db_path)
            self.ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
            self.collection = self.client.get_or_create_collection(name="outreach_profiles", embedding_function=self.ef)
        else:
            # initialize fallback memory file
            if not os.path.exists(self.fallback_file):
                with open(self.fallback_file, "w") as f:
                    json.dump({}, f)

    def add_profile(self, profile_id: str, text: str, meta: dict):
        if CHROMADB_AVAILABLE and self.collection is not None:
            clean_meta = {k: (", ".join(v) if isinstance(v, list) else str(v)) for k,v in meta.items()}
            self.collection.add(documents=[text], metadatas=[clean_meta], ids=[profile_id])
            return
        # fallback to local JSON
        with open(self.fallback_file, "r+") as f:
            data = json.load(f)
            data[profile_id] = {"text": text, "meta": meta}
            f.seek(0)
            json.dump(data, f, indent=2)
            f.truncate()

    def find_similar(self, text: str, n_results: int = 3):
        if CHROMADB_AVAILABLE and self.collection is not None:
            results = self.collection.query(query_texts=[text], n_results=n_results)
            return results
        # fallback simple similarity using sentence-transformers (if available)
        try:
            from sentence_transformers import SentenceTransformer, util
            model = SentenceTransformer('all-MiniLM-L6-v2')
            with open(self.fallback_file, "r") as f:
                data = json.load(f)
            if not data:
                return {"ids":[[]], "distances":[[]], "documents":[[]], "metadatas":[[]]}
            texts = [v['text'] for v in data.values()]
            ids = list(data.keys())
            embeddings = model.encode([text] + texts, convert_to_tensor=True)
            q_emb = embeddings[0]
            docs_emb = embeddings[1:]
            sims = util.cos_sim(q_emb, docs_emb)[0].cpu().tolist()
            ranked = sorted(list(zip(ids, texts, sims)), key=lambda x: x[2], reverse=True)[:n_results]
            res_ids = [r[0] for r in ranked]
            res_texts = [r[1] for r in ranked]
            res_scores = [r[2] for r in ranked]
            return {"ids":[res_ids], "documents":[res_texts], "distances":[res_scores], "metadatas":[[]]}
        except Exception:
            return {"ids":[[]], "documents":[[]], "distances":[[]], "metadatas":[[]]}