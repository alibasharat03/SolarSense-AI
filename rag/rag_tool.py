"""No external calls at import. Build the small vector index on first use."""

from functools import lru_cache
from pathlib import Path

from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from config import EMBEDDING_MODEL
from llm.client import get_client

CHUNKS = [
    s.strip()
    for s in Path(__file__)
    .with_name("knowledge.txt")
    .read_text(encoding="utf-8")
    .split("\n\n")
    if s.strip()
]


class SolarEmbeddings(Embeddings):
    """Use task instructions for Gemini Embedding 2, one vector per passage."""

    def _embed(self, text):
        result = get_client().models.embed_content(model=EMBEDDING_MODEL, contents=text)
        return list(result.embeddings[0].values)

    def embed_documents(self, texts):
        return [self._embed(f"title: Solar plant | text: {text}") for text in texts]

    def embed_query(self, text):
        return self._embed(f"task: search result | query: {text}")


@lru_cache(maxsize=1)
def vector_store():
    return InMemoryVectorStore.from_texts(CHUNKS, embedding=SolarEmbeddings())


def search_knowledge_base(query: str) -> str:
    """Search solar plant technical knowledge and troubleshooting information."""
    documents = vector_store().similarity_search(query, k=2)
    return "\n\n".join(doc.page_content for doc in documents)


def local_search(query: str) -> str:
    """Offline search, explicitly distinct from Gemini vector retrieval."""
    from sklearn.feature_extraction.text import TfidfVectorizer

    vectors = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)).fit_transform(
        [*CHUNKS, query]
    )
    scores = (vectors[:-1] @ vectors[-1].T).toarray().ravel()
    hits = [CHUNKS[i] for i in scores.argsort()[::-1][:2] if scores[i] > 0.04]
    return "\n\n".join(hits) or "No matching notes. Try shading, dust or temperature."
