import math
import hashlib
import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from typing import List, Dict, Any, Optional
from app.config import settings

class FastLocalEmbeddingFunction(EmbeddingFunction):
    """
    Fast, zero-network, deterministic 384-dimensional embedding function.
    Eliminates reliance on downloading external 80MB ONNX models from S3/HuggingFace,
    ensuring ultra-fast, offline-compatible semantic memory retrieval.
    """
    def __init__(self):
        super().__init__()

    def name(self) -> str:
        return "fast_local"

    def __call__(self, input: Documents) -> Embeddings:
        embeddings = []
        for text in input:
            vec = [0.0] * 384
            words = text.lower().replace("\n", " ").split()
            for idx, word in enumerate(words):
                clean_w = "".join([c for c in word if c.isalnum() or c in ("_", "-")])
                if not clean_w:
                    continue
                h = int(hashlib.sha256(clean_w.encode("utf-8")).hexdigest(), 16)
                slot = h % 384
                vec[slot] += 1.0 / (math.log(idx + 2))
                
                # Also hash bi-grams
                if idx > 0:
                    bigram = f"{words[idx-1]}_{clean_w}"
                    bh = int(hashlib.md5(bigram.encode("utf-8")).hexdigest(), 16)
                    bslot = bh % 384
                    vec[bslot] += 1.5 / (math.log(idx + 2))

            norm = math.sqrt(sum(x * x for x in vec))
            if norm > 0:
                vec = [round(x / norm, 6) for x in vec]
            else:
                vec[0] = 1.0
            embeddings.append(vec)
        return embeddings

class ChromaMemoryClient:
    _client = None
    _embedding_fn = FastLocalEmbeddingFunction()

    @classmethod
    def get_client(cls):
        if cls._client is None:
            settings.CHROMA_PERSIST_DIR.mkdir(parents=True, exist_ok=True)
            cls._client = chromadb.PersistentClient(path=str(settings.CHROMA_PERSIST_DIR))
        return cls._client

    @classmethod
    def reset_collection(cls, name: str):
        client = cls.get_client()
        try:
            client.delete_collection(name=name)
        except Exception:
            pass
        return client.get_or_create_collection(
            name=name,
            embedding_function=cls._embedding_fn
        )

    @classmethod
    def get_or_create_collection(cls, name: str):
        client = cls.get_client()
        try:
            return client.get_or_create_collection(
                name=name,
                embedding_function=cls._embedding_fn
            )
        except Exception:
            try:
                client.delete_collection(name=name)
            except Exception:
                pass
            return client.get_or_create_collection(
                name=name,
                embedding_function=cls._embedding_fn
            )

    @classmethod
    def add_document(
        cls,
        collection_name: str,
        doc_id: str,
        document_text: str,
        metadata: Dict[str, Any]
    ) -> None:
        """Adds or updates a semantic vector document in ChromaDB."""
        coll = cls.get_or_create_collection(collection_name)
        clean_meta = {}
        for k, v in metadata.items():
            if isinstance(v, (str, int, float, bool)):
                clean_meta[k] = v
            else:
                clean_meta[k] = str(v)
                
        coll.upsert(
            ids=[doc_id],
            documents=[document_text],
            metadatas=[clean_meta]
        )

    @classmethod
    def query_similar(
        cls,
        collection_name: str,
        query_text: str,
        n_results: int = 3,
        where_filter: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Queries ChromaDB for semantically similar items."""
        coll = cls.get_or_create_collection(collection_name)
        if coll.count() == 0:
            return []
            
        kwargs: Dict[str, Any] = {
            "query_texts": [query_text],
            "n_results": min(n_results, coll.count())
        }
        if where_filter:
            kwargs["where"] = where_filter
            
        results = coll.query(**kwargs)
        
        matches = []
        if results and results.get("ids") and results["ids"][0]:
            ids = results["ids"][0]
            docs = results.get("documents", [[]])[0]
            metas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0] if results.get("distances") else [0.0] * len(ids)
            
            for doc_id, doc, meta, dist in zip(ids, docs, metas, distances):
                matches.append({
                    "id": doc_id,
                    "document": doc,
                    "metadata": meta,
                    "distance": dist,
                    "similarity_score": round(max(0.0, 1.0 - (dist / 2.0)), 3) if dist is not None else 1.0
                })
        return matches

    @classmethod
    def delete_document(cls, collection_name: str, doc_id: str) -> None:
        coll = cls.get_or_create_collection(collection_name)
        coll.delete(ids=[doc_id])
