"""RAG-style knowledge base: JSON docs, TF-IDF-ish keyword retrieval (no external service needed).
Swap retrieve() with ChromaDB/FAISS embeddings in production - interface stays same."""
import json,math,re,pathlib,collections
DATA=pathlib.Path(__file__).parent.parent/"data"/"knowledge.json"
def load(): return json.loads(DATA.read_text())
def _tok(s): return re.findall(r"[a-z0-9]+",s.lower())
class KnowledgeBase:
    def __init__(self,docs=None): self.docs=docs or load()
    def retrieve(self,query,k=3):
        q=set(_tok(query)); scored=[]
        for d in self.docs:
            text=(d["title"]+" "+d["content"]+" "+" ".join(d.get("tags",[])))
            toks=_tok(text); tf=collections.Counter(toks)
            score=sum(tf[t] for t in q)
            if score: scored.append((score,d))
        return [d for _,d in sorted(scored,key=lambda x:-x[0])[:k]]
