import os, json
try:
    from sentence_transformers import SentenceTransformer
    import faiss
except Exception:
    SentenceTransformer = None
    faiss = None

EMB_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "vec")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

class VectorMemory:
    def __init__(self):
        os.makedirs(EMB_DIR, exist_ok=True)
        self.meta_path = os.path.join(EMB_DIR, "meta.json")
        self.index_path = os.path.join(EMB_DIR, "index.faiss")
        self.model = None
        self.index = None
        self.meta = {"ids": [], "texts": []}

    def _load_model(self):
        if SentenceTransformer is None:
            raise RuntimeError("sentence-transformers not available")
        if self.model is None:
            self.model = SentenceTransformer(MODEL_NAME)

    def _new_index(self, dim: int):
        if faiss is None:
            raise RuntimeError("faiss not available")
        self.index = faiss.IndexFlatIP(dim)

    def _save_meta(self):
        with open(self.meta_path, "w") as f:
            json.dump(self.meta, f)

    def _load_meta(self):
        if os.path.exists(self.meta_path):
            with open(self.meta_path, "r") as f:
                self.meta = json.load(f)

    def init(self):
        self._load_meta()

    def add_texts(self, items):
        self._load_model()
        embs = self.model.encode(items, normalize_embeddings=True)
        if self.index is None:
            self._new_index(embs.shape[1])
        self.index.add(embs.astype("float32"))
        start_id = len(self.meta["ids"])
        self.meta["texts"].extend(items)
        self.meta["ids"].extend(list(range(start_id, start_id+len(items))))
        self._save_meta()
        if faiss is not None:
            faiss.write_index(self.index, self.index_path)

    def search(self, q, k=5):
        self._load_model()
        if self.index is None:
            return []
        qemb = self.model.encode([q], normalize_embeddings=True).astype("float32")
        D, I = self.index.search(qemb, k)
        res = []
        for score, idx in zip(D[0], I[0]):
            if idx == -1: continue
            if idx < len(self.meta["texts"]):
                res.append({"text": self.meta["texts"][idx], "score": float(score)})
        return res

vec = VectorMemory()
