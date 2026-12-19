
import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

load_dotenv()

# 1. Load knowledge base
file_path = Path(__file__).parent / "knowledge.txt"

text = file_path.read_text(encoding="utf-8")

# 2. Divide text into chunks
chunks = text.split("\n\n")

# 3. Initialize embedding model
embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=os.getenv("GEMINI_API_KEY")
)

# 4. Generate and store embeddings
vector_store = InMemoryVectorStore.from_texts(
    chunks,
    embedding=embeddings
)

# 5. Search knowledge base
def search_knowledge_base(query: str) -> str:
    """Search solar plant technical knowledge and troubleshooting information."""

    documents = vector_store.similarity_search(
        query,
        k=2
    )

    return "\n\n".join(
        doc.page_content for doc in documents
    )
